from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.device import Device
from app.models.hardware import HardwareSnapshot, HardwareChange
from app.models.user import User
from app.schemas.hardware import HardwareSnapshotResponse, HardwareChangeResponse
from app.api.deps import get_current_user, require_permission, apply_device_scope
from app.services.hardware_service import accept_as_baseline

router = APIRouter(prefix="/hardware", tags=["Hardware Inventory"])

def map_snapshot(s: HardwareSnapshot) -> HardwareSnapshotResponse:
    return HardwareSnapshotResponse(
        id=s.id,
        device_id=s.device_id,
        is_baseline=s.is_baseline,
        cpu_summary=s.cpu_summary,
        ram_total_gb=s.ram_total_gb,
        gpu_summary=s.gpu_summary,
        storage_summary=s.storage_summary,
        motherboard_summary=s.motherboard_summary,
        bios_version=s.bios_version,
        raw_components=s.raw_components or {},
        collected_at=s.collected_at.isoformat() if s.collected_at else ""
    )

def map_change(c: HardwareChange) -> HardwareChangeResponse:
    return HardwareChangeResponse(
        id=c.id,
        device_id=c.device_id,
        component_type=c.component_type,
        change_type=c.change_type,
        old_value=c.old_value,
        new_value=c.new_value,
        severity=c.severity,
        detected_at=c.detected_at.isoformat() if c.detected_at else "",
        status=c.status,
        accepted_by=c.accepted_by,
        accepted_at=c.accepted_at.isoformat() if c.accepted_at else None,
        details=c.details or {}
    )

@router.get("/{device_id}/snapshots", response_model=List[HardwareSnapshotResponse])
async def get_hardware_snapshots(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(HardwareSnapshot).where(HardwareSnapshot.device_id == device_id).order_by(HardwareSnapshot.collected_at.desc())
    result = await db.execute(stmt)
    snapshots = result.scalars().all()
    return [map_snapshot(s) for s in snapshots]

@router.get("/{device_id}/baseline", response_model=HardwareSnapshotResponse)
async def get_hardware_baseline(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(HardwareSnapshot).where(
        HardwareSnapshot.device_id == device_id,
        HardwareSnapshot.is_baseline == True
    ).order_by(HardwareSnapshot.collected_at.desc())
    result = await db.execute(stmt)
    baseline = result.scalars().first()
    if not baseline:
        # Fallback to latest snapshot
        latest_stmt = select(HardwareSnapshot).where(HardwareSnapshot.device_id == device_id).order_by(HardwareSnapshot.collected_at.desc())
        latest_res = await db.execute(latest_stmt)
        baseline = latest_res.scalars().first()
        
    if not baseline:
        raise HTTPException(status_code=404, detail="No hardware baseline found for this workstation")
    return map_snapshot(baseline)

@router.get("/{device_id}/history", response_model=List[HardwareChangeResponse])
async def get_hardware_changes(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(HardwareChange).where(HardwareChange.device_id == device_id).order_by(HardwareChange.detected_at.desc())
    result = await db.execute(stmt)
    changes = result.scalars().all()
    return [map_change(c) for c in changes]

@router.post("/{device_id}/accept-baseline")
async def accept_current_baseline(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.edit"))
):
    success = await accept_as_baseline(db, device_id, accepted_by=current_user.display_name or current_user.username)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to accept baseline. No snapshot available.")
    return {"status": "success", "message": "Current hardware configuration accepted as baseline."}
