from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.device import Device, Group
from app.models.alert import Alert
from app.models.user import User
from app.schemas.device import DeviceResponse, DeviceUpdateAdmin, DashboardStatsResponse
from app.api.deps import get_current_user, require_permission, apply_device_scope
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/devices", tags=["Devices"])

def map_device_to_response(d: Device) -> DeviceResponse:
    return DeviceResponse(
        id=d.id,
        name=d.name,
        inventory_number=d.inventory_number,
        description=d.description,
        group_id=d.group_id,
        group_name=d.group.name if d.group else "Unassigned",
        location=d.location,
        responsible=d.responsible,
        tags=d.tags or [],
        notes=d.notes,
        custom_fields=d.custom_fields or {},
        maintenance=d.maintenance,
        lifecycle_state=d.lifecycle_state,
        wol_enabled=d.wol_enabled,
        wol_retries=d.wol_retries,
        wol_interval_seconds=d.wol_interval_seconds,
        wol_startup_timeout_seconds=d.wol_startup_timeout_seconds,
        alert_policy_type=d.alert_policy_type or "FULL",
        custom_alert_rules=d.custom_alert_rules or {},
        hostname=d.hostname,
        ip=d.ip,
        mac=d.mac,
        os_name=d.os_name,
        os_version=d.os_version,
        os_build=d.os_build,
        agent_version=d.agent_version,
        power_status=d.power_status,
        agent_status=d.agent_status,
        health_status=d.health_status,
        rdp_status=d.rdp_status,
        current_user=d.current_user or "None",
        cpu_usage=d.cpu_usage or 0.0,
        ram_usage=d.ram_usage or 0.0,
        disk_usage=d.disk_usage or 0.0,
        network_rx_mb=d.network_rx_mb or 0.0,
        network_tx_mb=d.network_tx_mb or 0.0,
        uptime=d.uptime or "0d 0h 0m",
        last_seen=d.last_seen.isoformat() if d.last_seen else datetime.now(timezone.utc).isoformat(),
        created_at=d.created_at.isoformat() if d.created_at else datetime.now(timezone.utc).isoformat()
    )

@router.get("", response_model=List[DeviceResponse])
async def list_devices(
    query: Optional[str] = None,
    group: Optional[str] = None,
    power_status: Optional[str] = None,
    health_status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(Device).where(Device.lifecycle_state != "DECOMMISSIONED")
    stmt = apply_device_scope(current_user, stmt)

    if query:
        search = f"%{query}%"
        stmt = stmt.where(
            or_(
                Device.name.ilike(search),
                Device.hostname.ilike(search),
                Device.ip.ilike(search),
                Device.inventory_number.ilike(search),
                Device.responsible.ilike(search)
            )
        )
    if group:
        stmt = stmt.join(Device.group).where(Group.name == group)
    if power_status:
        stmt = stmt.where(Device.power_status == power_status)
    if health_status:
        stmt = stmt.where(Device.health_status == health_status)

    stmt = stmt.order_by(Device.name.asc())
    result = await db.execute(stmt)
    devices = result.scalars().all()
    return [map_device_to_response(d) for d in devices]

@router.get("/stats/dashboard", response_model=DashboardStatsResponse)
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(Device).where(Device.lifecycle_state != "DECOMMISSIONED")
    stmt = apply_device_scope(current_user, stmt)
    result = await db.execute(stmt)
    devices = result.scalars().all()

    total = len(devices)
    online = sum(1 for d in devices if d.power_status == "On")
    offline = sum(1 for d in devices if d.power_status == "Off")
    problems = sum(1 for d in devices if d.health_status in ["Warning", "Critical"] or d.power_status == "Error")
    active_rdp = sum(1 for d in devices if d.rdp_status == "Running")
    disconnected_rdp = sum(1 for d in devices if d.rdp_status == "Stopped")
    outdated_agents = sum(1 for d in devices if d.agent_status == "Outdated")
    maintenance_count = sum(1 for d in devices if d.maintenance)

    return DashboardStatsResponse(
        total=total,
        online=online,
        offline=offline,
        problems=problems,
        active_rdp=active_rdp,
        disconnected_rdp=disconnected_rdp,
        outdated_agents=outdated_agents,
        maintenance_count=maintenance_count
    )

@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(Device).where(Device.id == device_id)
    stmt = apply_device_scope(current_user, stmt)
    result = await db.execute(stmt)
    device = result.scalars().first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found or not in scope")
    return map_device_to_response(device)

@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device_admin_data(
    device_id: str,
    update_data: DeviceUpdateAdmin,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.edit"))
):
    stmt = select(Device).where(Device.id == device_id)
    stmt = apply_device_scope(current_user, stmt)
    result = await db.execute(stmt)
    device = result.scalars().first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    # Update only permitted administrative fields
    if update_data.name is not None:
        device.name = update_data.name
    if update_data.inventory_number is not None:
        device.inventory_number = update_data.inventory_number
    if update_data.description is not None:
        device.description = update_data.description
    if update_data.group_id is not None:
        device.group_id = update_data.group_id
    if update_data.location is not None:
        device.location = update_data.location
    if update_data.responsible is not None:
        device.responsible = update_data.responsible
    if update_data.tags is not None:
        device.tags = update_data.tags
    if update_data.notes is not None:
        device.notes = update_data.notes
    if update_data.custom_fields is not None:
        device.custom_fields = update_data.custom_fields
    if update_data.maintenance is not None:
        device.maintenance = update_data.maintenance
    if update_data.wol_enabled is not None:
        device.wol_enabled = update_data.wol_enabled
    if update_data.wol_retries is not None:
        device.wol_retries = update_data.wol_retries
    if update_data.wol_interval_seconds is not None:
        device.wol_interval_seconds = update_data.wol_interval_seconds
    if update_data.wol_startup_timeout_seconds is not None:
        device.wol_startup_timeout_seconds = update_data.wol_startup_timeout_seconds
    if update_data.alert_policy_type is not None:
        device.alert_policy_type = update_data.alert_policy_type
    if update_data.custom_alert_rules is not None:
        device.custom_alert_rules = update_data.custom_alert_rules

    device.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(device)

    # Log to audit trail
    await record_audit_log(
        db=db,
        action="DEVICE_EDITED",
        target=device.name,
        target_type="DEVICE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details="Administrative fields updated."
    )

    return map_device_to_response(device)

@router.delete("/{device_id}")
async def delete_device(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.delete"))
):
    stmt = select(Device).where(Device.id == device_id)
    stmt = apply_device_scope(current_user, stmt)
    result = await db.execute(stmt)
    device = result.scalars().first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    device.lifecycle_state = "DECOMMISSIONED"
    await db.commit()

    await record_audit_log(
        db=db,
        action="DEVICE_DECOMMISSIONED",
        target=device.name,
        target_type="DEVICE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details="Workstation decommissioned from active fleet."
    )

    return {"status": "success", "message": f"Device {device.name} decommissioned"}
