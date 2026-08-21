import random
import string
import secrets
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.models.agent import EnrollmentToken, AgentBuild
from app.models.device import Device, Group
from app.services.hardware_service import process_hardware_inventory
from app.services.audit_service import record_audit_log

def generate_enrollment_token_code() -> str:
    """Generates human-readable enrollment token format: WM-XXXX-XXXX-XXXX"""
    def chunk(n=4):
        chars = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
        return "".join(secrets.choice(chars) for _ in range(n))
    return f"WM-{chunk()}-{chunk()}-{chunk()}"

async def create_enrollment_token(
    db: AsyncSession,
    created_by: str = "Admin",
    group_id: Optional[str] = None,
    device_id: Optional[str] = None,
    expires_in_hours: int = 24
) -> EnrollmentToken:
    """Generates a temporary, single-use onboarding token bound to a group or specific device."""
    token_str = generate_enrollment_token_code()
    expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_in_hours)
    
    token = EnrollmentToken(
        token=token_str,
        group_id=group_id,
        device_id=device_id,
        created_by=created_by,
        expires_at=expires_at,
        is_used=False
    )
    db.add(token)
    await db.commit()
    await db.refresh(token)

    await record_audit_log(
        db=db,
        action="ENROLLMENT_TOKEN_CREATED",
        target=token_str,
        target_type="AGENT",
        user=created_by,
        source="WEB",
        result="Success",
        details=f"Temporary enrollment token created. Expires at {expires_at.isoformat()}."
    )
    return token

async def enroll_workstation_agent(
    db: AsyncSession,
    token_str: str,
    hostname: str,
    mac: str,
    ip: str,
    os_name: str,
    os_version: str,
    os_build: Optional[str],
    agent_version: str,
    hardware_snapshot: Dict[str, Any]
) -> Tuple[bool, Optional[Device], Optional[str]]:
    """Validates enrollment token, registers new managed workstation, and captures initial hardware baseline."""
    # 1. Verify token
    query = select(EnrollmentToken).where(EnrollmentToken.token == token_str)
    result = await db.execute(query)
    token = result.scalars().first()

    if not token:
        return False, None, "Invalid enrollment token."
        
    # Check if this token was already used by the same device MAC
    dev_query = select(Device).where(Device.mac == mac)
    dev_result = await db.execute(dev_query)
    device = dev_result.scalars().first()

    if token.is_used and (not device or device.enrollment_token_used != token_str):
        return False, None, "Enrollment token has already been used."

    now = datetime.now(timezone.utc)
    exp = token.expires_at.replace(tzinfo=timezone.utc) if (token.expires_at and token.expires_at.tzinfo is None) else token.expires_at
    if exp and exp < now:
        return False, None, "Enrollment token has expired."

    # 2. Check if device with this MAC or ID already exists
    dev_query = select(Device).where(Device.mac == mac)
    dev_result = await db.execute(dev_query)
    device = dev_result.scalars().first()

    if not device:
        # Create new device
        device = Device(
            name=f"PC-{hostname.upper()}",
            hostname=hostname,
            ip=ip,
            mac=mac,
            os_name=os_name,
            os_version=os_version,
            os_build=os_build,
            agent_version=agent_version,
            group_id=token.group_id,
            lifecycle_state="MANAGED",
            power_status="On",
            agent_status="Connected",
            health_status="Healthy",
            rdp_status="Running",
            enrollment_token_used=token_str,
            last_seen=now,
            last_boot_time=now
        )
        db.add(device)
        await db.flush()
    else:
        # Re-enroll / update existing device
        device.hostname = hostname
        device.ip = ip
        device.os_name = os_name
        device.os_version = os_version
        device.os_build = os_build
        device.agent_version = agent_version
        if token.group_id:
            device.group_id = token.group_id
        device.lifecycle_state = "MANAGED"
        device.agent_status = "Connected"
        device.power_status = "On"
        device.last_seen = now
        await db.flush()

    # 3. Process Hardware Inventory Baseline
    await process_hardware_inventory(db, device, hardware_snapshot, source="AGENT_ENROLLMENT")

    # 4. Mark token as consumed
    token.is_used = True
    token.used_at = now
    token.used_by_hostname = hostname
    
    await db.commit()
    await db.refresh(device)

    # 5. Log audit
    await record_audit_log(
        db=db,
        action="DEVICE_ENROLLED",
        target=device.name,
        target_type="DEVICE",
        user="AGENT",
        source="AGENT",
        result="Success",
        details=f"New workstation successfully enrolled via token {token_str}. Workstation is now MANAGED."
    )

    return True, device, None

async def revoke_device_agent(db: AsyncSession, device_id: str, revoked_by: str) -> bool:
    """Revokes device credentials and marks it REVOKED. The Agent will be blocked from commands."""
    query = select(Device).where(Device.id == device_id)
    result = await db.execute(query)
    device = result.scalars().first()
    if not device:
        return False

    device.lifecycle_state = "REVOKED"
    device.agent_status = "Disconnected"
    await db.commit()

    await record_audit_log(
        db=db,
        action="AGENT_REVOKED",
        target=device.name,
        target_type="DEVICE",
        user=revoked_by,
        source="WEB",
        result="Success",
        details="Agent credentials revoked. Device transitioned to REVOKED status."
    )
    return True
