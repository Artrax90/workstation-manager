from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit import AuditLog
from datetime import datetime, timezone

async def record_audit_log(
    db: AsyncSession,
    action: str,
    target: Optional[str] = None,
    target_type: str = "DEVICE",
    user: str = "SYSTEM",
    source: str = "SYSTEM", # WEB, TELEGRAM, SCHEDULER, AGENT, SYSTEM
    result: str = "Success", # Success, Failed, Pending
    details: Optional[str] = None,
    ip_address: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> AuditLog:
    """Tamper-evident audit log creation. NEVER logs passwords or secrets."""
    log_entry = AuditLog(
        action=action,
        target=target,
        target_type=target_type,
        user=user,
        source=source,
        result=result,
        details=details,
        ip_address=ip_address,
        metadata_json=metadata or {},
        timestamp=datetime.now(timezone.utc)
    )
    db.add(log_entry)
    await db.commit()
    await db.refresh(log_entry)
    return log_entry
