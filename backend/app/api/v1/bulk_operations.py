from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.command import BulkOperation, BulkOperationItem, Command
from app.models.device import Device
from app.models.user import User
from app.schemas.command import BulkOperationResponse, BulkOperationCreate, BulkOperationItemResponse
from app.api.deps import get_current_user, require_permission, apply_device_scope
from app.services.wol_service import send_wol_packet
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/bulk-operations", tags=["Bulk Operations"])

def map_bulk_operation(b: BulkOperation) -> BulkOperationResponse:
    items_resp = [
        BulkOperationItemResponse(
            id=item.id,
            device_id=item.device_id,
            device_name=item.device_name,
            command_id=item.command_id,
            status=item.status,
            error_message=item.error_message,
            completed_at=item.completed_at.isoformat() if item.completed_at else None
        )
        for item in b.items
    ]
    return BulkOperationResponse(
        id=b.id,
        action=b.action,
        created_by=b.created_by,
        source=b.source,
        total_targets=b.total_targets,
        pending_count=b.pending_count,
        success_count=b.success_count,
        failed_count=b.failed_count,
        status=b.status,
        items=items_resp,
        created_at=b.created_at.isoformat() if b.created_at else "",
        completed_at=b.completed_at.isoformat() if b.completed_at else None
    )

@router.get("", response_model=List[BulkOperationResponse])
async def list_bulk_operations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(BulkOperation).order_by(BulkOperation.created_at.desc()).limit(20)
    result = await db.execute(stmt)
    bulks = result.scalars().all()
    return [map_bulk_operation(b) for b in bulks]

@router.post("", response_model=BulkOperationResponse)
async def create_bulk_operation(
    bulk_in: BulkOperationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.edit"))
):
    # Check specific action permission
    action = bulk_in.action.upper()
    if action == "WAKE":
        # Requires devices.wake
        if not current_user.is_superadmin and "devices.wake" not in [p.id for r in current_user.roles for p in r.permissions]:
            raise HTTPException(status_code=403, detail="Permission denied for devices.wake")
    elif action in ["SHUTDOWN", "FORCE_SHUTDOWN"]:
        if not current_user.is_superadmin and "devices.shutdown" not in [p.id for r in current_user.roles for p in r.permissions]:
            raise HTTPException(status_code=403, detail="Permission denied for devices.shutdown")
    elif action == "REBOOT":
        if not current_user.is_superadmin and "devices.reboot" not in [p.id for r in current_user.roles for p in r.permissions]:
            raise HTTPException(status_code=403, detail="Permission denied for devices.reboot")

    # Fetch devices within user scope
    dev_stmt = select(Device).where(Device.id.in_(bulk_in.device_ids))
    dev_stmt = apply_device_scope(current_user, dev_stmt)
    dev_res = await db.execute(dev_stmt)
    devices = dev_res.scalars().all()

    if not devices:
        raise HTTPException(status_code=400, detail="No eligible workstations in scope for bulk action.")

    bulk = BulkOperation(
        action=action,
        created_by=current_user.username,
        source="WEB",
        total_targets=len(devices),
        pending_count=0,
        success_count=0,
        failed_count=0,
        status="RUNNING",
        parameters=bulk_in.parameters
    )
    db.add(bulk)
    await db.flush()

    for dev in devices:
        item = BulkOperationItem(
            bulk_id=bulk.id,
            device_id=dev.id,
            device_name=dev.name,
            status="SUCCESS",
            completed_at=datetime.now(timezone.utc)
        )
        
        # Execute action
        if action == "WAKE":
            sent, err = send_wol_packet(dev.mac)
            if sent:
                dev.power_status = "Booting"
                bulk.success_count += 1
            else:
                item.status = "FAILED"
                item.error_message = err
                bulk.failed_count += 1
        elif action in ["SHUTDOWN", "FORCE_SHUTDOWN"]:
            dev.power_status = "Shutting down"
            dev.last_shutdown_time = datetime.now(timezone.utc)
            bulk.success_count += 1
        elif action == "REBOOT":
            dev.power_status = "Booting"
            bulk.success_count += 1
        elif action == "ASSIGN_GROUP":
            new_group_id = bulk_in.parameters.get("group_id")
            if new_group_id:
                dev.group_id = new_group_id
            bulk.success_count += 1

        db.add(item)

    bulk.status = "COMPLETED" if bulk.failed_count == 0 else ("FAILED" if bulk.success_count == 0 else "PARTIALLY_FAILED")
    bulk.completed_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(bulk)

    await record_audit_log(
        db=db,
        action=f"BULK_{action}",
        target=f"{len(devices)} devices",
        target_type="DEVICE",
        user=current_user.username,
        source="WEB",
        result="Success" if bulk.failed_count == 0 else "Partial",
        details=f"Bulk {action} completed: {bulk.success_count} success, {bulk.failed_count} failed."
    )

    return map_bulk_operation(bulk)

@router.post("/{bulk_id}/retry-failed", response_model=BulkOperationResponse)
async def retry_failed_bulk_items(
    bulk_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.edit"))
):
    stmt = select(BulkOperation).where(BulkOperation.id == bulk_id)
    result = await db.execute(stmt)
    bulk = result.scalars().first()
    if not bulk:
        raise HTTPException(status_code=404, detail="Bulk operation not found")

    failed_items = [item for item in bulk.items if item.status == "FAILED"]
    for item in failed_items:
        dev_stmt = select(Device).where(Device.id == item.device_id)
        dev_res = await db.execute(dev_stmt)
        dev = dev_res.scalars().first()
        if dev and bulk.action == "WAKE":
            sent, err = send_wol_packet(dev.mac)
            if sent:
                item.status = "SUCCESS"
                item.error_message = None
                item.completed_at = datetime.now(timezone.utc)
                dev.power_status = "Booting"
                bulk.failed_count = max(0, bulk.failed_count - 1)
                bulk.success_count += 1

    bulk.status = "COMPLETED" if bulk.failed_count == 0 else "PARTIALLY_FAILED"
    await db.commit()
    await db.refresh(bulk)

    return map_bulk_operation(bulk)
