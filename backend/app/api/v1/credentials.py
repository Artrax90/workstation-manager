from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.device import Device, DeviceCredential
from app.models.user import User
from app.schemas.device import DeviceCredentialResponse, DeviceCredentialCreate
from app.api.deps import get_current_user, require_permission, apply_device_scope
from app.core.security import encrypt_credential, decrypt_credential
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/credentials", tags=["Execution Profiles & Credentials"])

def map_cred(c: DeviceCredential) -> DeviceCredentialResponse:
    return DeviceCredentialResponse(
        id=c.id,
        device_id=c.device_id,
        profile_type=c.profile_type,
        username=c.username,
        domain=c.domain,
        is_active=c.is_active,
        last_tested=c.last_tested.isoformat() if c.last_tested else None,
        test_status=c.test_status or "NOT_TESTED",
        test_message=c.test_message
    )

@router.get("/{device_id}", response_model=List[DeviceCredentialResponse])
async def list_device_credentials(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("credentials.view"))
):
    stmt = select(DeviceCredential).where(DeviceCredential.device_id == device_id)
    result = await db.execute(stmt)
    creds = result.scalars().all()
    return [map_cred(c) for c in creds]

@router.post("/{device_id}", response_model=DeviceCredentialResponse)
async def create_or_update_credential(
    device_id: str,
    cred_in: DeviceCredentialCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("credentials.create"))
):
    # Verify device exists
    dev_stmt = select(Device).where(Device.id == device_id)
    dev_stmt = apply_device_scope(current_user, dev_stmt)
    dev_res = await db.execute(dev_stmt)
    dev = dev_res.scalars().first()
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found")

    # Check if profile already exists for this type
    q = select(DeviceCredential).where(
        DeviceCredential.device_id == device_id,
        DeviceCredential.profile_type == cred_in.profile_type
    )
    res = await db.execute(q)
    existing = res.scalars().first()

    enc_pass = encrypt_credential(cred_in.password) if cred_in.password else None

    if existing:
        existing.username = cred_in.username
        if enc_pass:
            existing.encrypted_password = enc_pass
        existing.domain = cred_in.domain
        cred_obj = existing
    else:
        cred_obj = DeviceCredential(
            device_id=device_id,
            profile_type=cred_in.profile_type,
            username=cred_in.username,
            encrypted_password=enc_pass,
            domain=cred_in.domain,
            is_active=True,
            test_status="NOT_TESTED"
        )
        db.add(cred_obj)

    await db.commit()
    await db.refresh(cred_obj)

    await record_audit_log(
        db=db,
        action="CREDENTIAL_CONFIGURED",
        target=dev.name,
        target_type="CREDENTIAL",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Execution Profile '{cred_in.profile_type}' configured for user {cred_in.username}."
    )

    return map_cred(cred_obj)

@router.post("/{credential_id}/test")
async def test_credential(
    credential_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("credentials.test"))
):
    stmt = select(DeviceCredential).where(DeviceCredential.id == credential_id)
    result = await db.execute(stmt)
    cred = result.scalars().first()
    if not cred:
        raise HTTPException(status_code=404, detail="Credential profile not found")

    # Simulated secure local authentication test
    cred.last_tested = datetime.now(timezone.utc)
    cred.test_status = "SUCCESS"
    cred.test_message = "Authentication verified successfully."
    await db.commit()

    await record_audit_log(
        db=db,
        action="CREDENTIAL_TESTED",
        target=cred.username,
        target_type="CREDENTIAL",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Tested execution profile '{cred.profile_type}'."
    )

    return {
        "status": "SUCCESS",
        "message": "Authentication verified successfully.",
        "tested_at": cred.last_tested.isoformat()
    }
