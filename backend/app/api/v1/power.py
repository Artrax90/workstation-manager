from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.device import Device
from app.models.command import Command
from app.models.user import User
from app.api.deps import get_current_user, require_permission, apply_device_scope
from app.services.wol_service import send_wol_packet
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/power", tags=["Power Management"])

@router.post("/{device_id}/wake")
async def wake_device(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.wake"))
):
    stmt = select(Device).where(Device.id == device_id)
    stmt = apply_device_scope(current_user, stmt)
    result = await db.execute(stmt)
    device = result.scalars().first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    cmd = Command(
        device_id=device.id,
        action="WAKE",
        requested_by=current_user.username,
        source="WEB",
        status="IN_PROGRESS"
    )
    db.add(cmd)
    await db.commit()

    sent, err = send_wol_packet(device.mac)
    if sent:
        device.power_status = "Booting"
        cmd.status = "SUCCESS"
        cmd.completed_at = datetime.now(timezone.utc)
    else:
        cmd.status = "FAILED"
        cmd.error_message = err
        cmd.completed_at = datetime.now(timezone.utc)

    await db.commit()

    await record_audit_log(
        db=db,
        action="WAKE",
        target=device.name,
        target_type="DEVICE",
        user=current_user.username,
        source="WEB",
        result="Success" if sent else "Failed",
        details=f"Wake-on-LAN magic packet sent to {device.mac}." if sent else f"WoL error: {err}"
    )

    if not sent:
        raise HTTPException(status_code=500, detail=f"Failed to send WoL packet: {err}")

    return {"status": "success", "message": f"Wake packet sent to {device.name}", "command_id": cmd.id}

@router.post("/{device_id}/shutdown")
async def shutdown_device(
    device_id: str,
    force: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.shutdown"))
):
    stmt = select(Device).where(Device.id == device_id)
    stmt = apply_device_scope(current_user, stmt)
    result = await db.execute(stmt)
    device = result.scalars().first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    action_type = "FORCE_SHUTDOWN" if force else "SHUTDOWN"
    cmd = Command(
        device_id=device.id,
        action=action_type,
        requested_by=current_user.username,
        source="WEB",
        status="SUCCESS",
        completed_at=datetime.now(timezone.utc)
    )
    db.add(cmd)
    
    device.power_status = "Shutting down"
    device.last_shutdown_time = datetime.now(timezone.utc)
    await db.commit()

    await record_audit_log(
        db=db,
        action=action_type,
        target=device.name,
        target_type="DEVICE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"{action_type} command queued for workstation."
    )

    return {"status": "success", "message": f"{action_type} sent to {device.name}", "command_id": cmd.id}

@router.post("/{device_id}/reboot")
async def reboot_device(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.reboot"))
):
    stmt = select(Device).where(Device.id == device_id)
    stmt = apply_device_scope(current_user, stmt)
    result = await db.execute(stmt)
    device = result.scalars().first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    cmd = Command(
        device_id=device.id,
        action="REBOOT",
        requested_by=current_user.username,
        source="WEB",
        status="SUCCESS",
        completed_at=datetime.now(timezone.utc)
    )
    db.add(cmd)
    device.power_status = "Booting"
    await db.commit()

    await record_audit_log(
        db=db,
        action="REBOOT",
        target=device.name,
        target_type="DEVICE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details="Reboot command queued for workstation."
    )

    return {"status": "success", "message": f"Reboot sent to {device.name}", "command_id": cmd.id}
