from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import verify_password, create_access_token
from app.models.user import User
from app.schemas.auth import Token, UserResponse, LoginRequest
from app.api.deps import get_current_user
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    query = select(User).where(User.username == form_data.username)
    result = await db.execute(query)
    user = result.scalars().first()

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.enabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )

    user.last_login = datetime.now(timezone.utc)
    await db.commit()

    # Log to audit trail
    await record_audit_log(
        db=db,
        action="USER_LOGIN",
        target=user.username,
        target_type="USER",
        user=user.username,
        source="WEB",
        result="Success",
        details="User logged in successfully."
    )

    access_token = create_access_token(data={"sub": user.username})
    
    # Collect user permissions
    permissions = []
    if user.is_superadmin:
        from app.core.permissions import ALL_PERMISSIONS
        permissions = [p["id"] for p in ALL_PERMISSIONS]
    else:
        for role in user.roles:
            for perm in role.permissions:
                permissions.append(perm.id)

    scope_type = "all"
    scope_targets = []
    if not user.is_superadmin and user.roles:
        for r in user.roles:
            if r.scope_type == "all":
                scope_type = "all"
                break
            elif r.scope_type in ["groups", "devices"]:
                scope_type = r.scope_type
                if r.scope_target:
                    scope_targets.extend([t.strip() for t in r.scope_target.split(",") if t.strip()])

    user_resp = UserResponse(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        email=user.email,
        enabled=user.enabled,
        is_superadmin=user.is_superadmin,
        roles=[r.name for r in user.roles],
        permissions=list(set(permissions)),
        scope_type=scope_type,
        scope_targets=list(set(scope_targets)),
        last_login=user.last_login.isoformat() if user.last_login else None,
        created_at=user.created_at.isoformat()
    )

    return Token(access_token=access_token, token_type="bearer", user=user_resp)

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    permissions = []
    if current_user.is_superadmin:
        from app.core.permissions import ALL_PERMISSIONS
        permissions = [p["id"] for p in ALL_PERMISSIONS]
    else:
        for role in current_user.roles:
            for perm in role.permissions:
                permissions.append(perm.id)

    scope_type = "all"
    scope_targets = []
    if not current_user.is_superadmin and current_user.roles:
        for r in current_user.roles:
            if r.scope_type == "all":
                scope_type = "all"
                break
            elif r.scope_type in ["groups", "devices"]:
                scope_type = r.scope_type
                if r.scope_target:
                    scope_targets.extend([t.strip() for t in r.scope_target.split(",") if t.strip()])

    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        display_name=current_user.display_name,
        email=current_user.email,
        enabled=current_user.enabled,
        is_superadmin=current_user.is_superadmin,
        roles=[r.name for r in current_user.roles],
        permissions=list(set(permissions)),
        scope_type=scope_type,
        scope_targets=list(set(scope_targets)),
        last_login=current_user.last_login.isoformat() if current_user.last_login else None,
        created_at=current_user.created_at.isoformat()
    )
