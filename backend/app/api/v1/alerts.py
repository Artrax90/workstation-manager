from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.alert import Alert
from app.models.device import Device
from app.models.user import User
from app.schemas.alert import AlertResponse, AlertAcknowledgeRequest, AlertResolveRequest, AlertPolicyUpdate
from app.api.deps import get_current_user, require_permission
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/alerts", tags=["Alert Engine"])

def map_alert(a: Alert) -> AlertResponse:
    return AlertResponse(
        id=a.id,
        device_id=a.device_id,
        device_name=a.device_name or "System",
        group_name=a.group_name or "Unassigned",
        alert_type=a.alert_type,
        severity=a.severity,
        state=a.state,
        title=a.title,
        description=a.description,
        source=a.source,
        acknowledged_by=a.acknowledged_by,
        acknowledged_at=a.acknowledged_at.isoformat() if a.acknowledged_at else None,
        resolved_by=a.resolved_by,
        resolved_at=a.resolved_at.isoformat() if a.resolved_at else None,
        resolution_note=a.resolution_note,
        details=a.details or {},
        created_at=a.created_at.isoformat() if a.created_at else ""
    )

@router.get("", response_model=List[AlertResponse])
async def list_alerts(
    state: Optional[str] = None,
    severity: Optional[str] = None,
    device_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("alerts.view"))
):
    stmt = select(Alert)
    if state:
        stmt = stmt.where(Alert.state == state)
    if severity:
        stmt = stmt.where(Alert.severity == severity)
    if device_id:
        stmt = stmt.where(Alert.device_id == device_id)
        
    stmt = stmt.order_by(
        # Critical first, then Open first
        Alert.created_at.desc()
    )
    result = await db.execute(stmt)
    alerts = result.scalars().all()
    return [map_alert(a) for a in alerts]

@router.post("/{alert_id}/acknowledge", response_model=AlertResponse)
async def acknowledge_alert(
    alert_id: str,
    ack_data: Optional[AlertAcknowledgeRequest] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("alerts.manage"))
):
    stmt = select(Alert).where(Alert.id == alert_id)
    result = await db.execute(stmt)
    alert = result.scalars().first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.state = "Acknowledged"
    alert.acknowledged_by = current_user.display_name or current_user.username
    alert.acknowledged_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(alert)

    await record_audit_log(
        db=db,
        action="ALERT_ACKNOWLEDGED",
        target=alert.title,
        target_type="ALERT",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Alert #{alert.id} acknowledged."
    )

    return map_alert(alert)

@router.post("/{alert_id}/resolve", response_model=AlertResponse)
async def resolve_alert(
    alert_id: str,
    resolve_data: AlertResolveRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("alerts.manage"))
):
    stmt = select(Alert).where(Alert.id == alert_id)
    result = await db.execute(stmt)
    alert = result.scalars().first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.state = "Resolved"
    alert.resolved_by = current_user.display_name or current_user.username
    alert.resolved_at = datetime.now(timezone.utc)
    alert.resolution_note = resolve_data.resolution_note
    await db.commit()
    await db.refresh(alert)

    await record_audit_log(
        db=db,
        action="ALERT_RESOLVED",
        target=alert.title,
        target_type="ALERT",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Alert #{alert.id} resolved with note: {resolve_data.resolution_note}"
    )

    return map_alert(alert)

@router.post("/acknowledge-all")
async def acknowledge_all_alerts(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("alerts.manage"))
):
    now = datetime.now(timezone.utc)
    user_name = current_user.display_name or current_user.username
    await db.execute(
        update(Alert)
        .where(Alert.state == "Open")
        .values(
            state="Acknowledged",
            acknowledged_by=user_name,
            acknowledged_at=now
        )
    )
    await db.commit()
    return {"status": "success", "message": "All open alerts acknowledged."}

@router.put("/policy/{device_id}")
async def update_device_alert_policy(
    device_id: str,
    policy_in: AlertPolicyUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.edit"))
):
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    device = result.scalars().first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    device.alert_policy_type = policy_in.policy_type
    device.custom_alert_rules = policy_in.custom_rules
    await db.commit()

    await record_audit_log(
        db=db,
        action="ALERT_POLICY_UPDATED",
        target=device.name,
        target_type="DEVICE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Alert Policy changed to '{policy_in.policy_type}'."
    )
    return {"status": "success", "policy_type": device.alert_policy_type, "custom_rules": device.custom_alert_rules}
