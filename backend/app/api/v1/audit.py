import csv
import io
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.audit import AuditLog
from app.models.user import User
from app.schemas.audit import AuditLogResponse
from app.api.deps import get_current_user, require_permission

router = APIRouter(prefix="/audit", tags=["Audit Log"])

def map_audit(a: AuditLog) -> AuditLogResponse:
    return AuditLogResponse(
        id=a.id,
        timestamp=a.timestamp.isoformat() if a.timestamp else "",
        user=a.user or "SYSTEM",
        source=a.source or "SYSTEM",
        action=a.action,
        target=a.target,
        target_type=a.target_type or "DEVICE",
        result=a.result or "Success",
        ip_address=a.ip_address,
        details=a.details,
        metadata_json=a.metadata_json or {}
    )

@router.get("", response_model=List[AuditLogResponse])
async def list_audit_logs(
    user: Optional[str] = None,
    action: Optional[str] = None,
    target: Optional[str] = None,
    source: Optional[str] = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("audit.view"))
):
    stmt = select(AuditLog)
    if user:
        stmt = stmt.where(AuditLog.user.ilike(f"%{user}%"))
    if action:
        stmt = stmt.where(AuditLog.action.ilike(f"%{action}%"))
    if target:
        stmt = stmt.where(AuditLog.target.ilike(f"%{target}%"))
    if source:
        stmt = stmt.where(AuditLog.source == source)

    stmt = stmt.order_by(AuditLog.timestamp.desc()).limit(limit)
    result = await db.execute(stmt)
    logs = result.scalars().all()
    return [map_audit(a) for a in logs]

@router.get("/export")
async def export_audit_logs_csv(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("audit.view"))
):
    stmt = select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(1000)
    result = await db.execute(stmt)
    logs = result.scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Timestamp", "User", "Source", "Action", "Target", "Target Type", "Result", "IP Address", "Details"])

    for l in logs:
        writer.writerow([
            l.timestamp.isoformat() if l.timestamp else "",
            l.user,
            l.source,
            l.action,
            l.target or "",
            l.target_type,
            l.result,
            l.ip_address or "",
            l.details or ""
        ])

    csv_data = output.getvalue()
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=workstation_manager_audit_log.csv"}
    )
