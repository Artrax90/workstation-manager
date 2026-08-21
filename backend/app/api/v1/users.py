from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.user import User, Role
from app.schemas.user import UserDetailResponse, UserCreate, UserUpdate, RoleResponse
from app.api.deps import get_current_user, require_permission
from app.core.security import get_password_hash
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/users", tags=["User Management"])

def map_user_detail(u: User) -> UserDetailResponse:
    roles_resp = [
        RoleResponse(
            id=r.id,
            name=r.name,
            description=r.description,
            is_system=r.is_system,
            scope_type=r.scope_type,
            scope_target=r.scope_target,
            permission_ids=[p.id for p in r.permissions],
            created_at=r.created_at.isoformat() if r.created_at else ""
        )
        for r in u.roles
    ]
    return UserDetailResponse(
        id=u.id,
        username=u.username,
        display_name=u.display_name,
        email=u.email,
        enabled=u.enabled,
        is_superadmin=u.is_superadmin,
        roles=roles_resp,
        telegram_user_id=u.telegram_user_id,
        telegram_username=u.telegram_username,
        last_login=u.last_login.isoformat() if u.last_login else None,
        created_at=u.created_at.isoformat() if u.created_at else ""
    )

@router.get("", response_model=List[UserDetailResponse])
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("users.view"))
):
    stmt = select(User).order_by(User.created_at.asc())
    result = await db.execute(stmt)
    users = result.scalars().all()
    return [map_user_detail(u) for u in users]

@router.post("", response_model=UserDetailResponse)
async def create_user(
    u_in: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("users.create"))
):
    # Check username/email uniqueness
    check = await db.execute(select(User).where((User.username == u_in.username) | (User.email == u_in.email)))
    if check.scalars().first():
        raise HTTPException(status_code=400, detail="Username or email already exists")

    new_user = User(
        username=u_in.username,
        display_name=u_in.display_name,
        email=u_in.email,
        password_hash=get_password_hash(u_in.password),
        enabled=u_in.enabled,
        telegram_user_id=u_in.telegram_user_id,
        telegram_username=u_in.telegram_username
    )
    
    if u_in.role_ids:
        roles_stmt = select(Role).where(Role.id.in_(u_in.role_ids))
        roles_res = await db.execute(roles_stmt)
        new_user.roles = list(roles_res.scalars().all())

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    await record_audit_log(
        db=db,
        action="USER_CREATED",
        target=new_user.username,
        target_type="USER",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Created user account @{new_user.username} ({new_user.display_name})."
    )

    return map_user_detail(new_user)

@router.put("/{user_id}", response_model=UserDetailResponse)
async def update_user(
    user_id: str,
    u_in: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("users.edit"))
):
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if u_in.display_name is not None: user.display_name = u_in.display_name
    if u_in.email is not None: user.email = u_in.email
    if u_in.password: user.password_hash = get_password_hash(u_in.password)
    if u_in.enabled is not None: user.enabled = u_in.enabled
    if u_in.telegram_user_id is not None: user.telegram_user_id = u_in.telegram_user_id
    if u_in.telegram_username is not None: user.telegram_username = u_in.telegram_username

    if u_in.role_ids is not None:
        roles_stmt = select(Role).where(Role.id.in_(u_in.role_ids))
        roles_res = await db.execute(roles_stmt)
        user.roles = list(roles_res.scalars().all())

    await db.commit()
    await db.refresh(user)

    await record_audit_log(
        db=db,
        action="USER_UPDATED",
        target=user.username,
        target_type="USER",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Updated profile for user @{user.username}."
    )

    return map_user_detail(user)

@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("users.delete"))
):
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.is_superadmin:
        raise HTTPException(status_code=400, detail="Cannot delete default Super Admin.")

    username = user.username
    await db.delete(user)
    await db.commit()

    await record_audit_log(
        db=db,
        action="USER_DELETED",
        target=username,
        target_type="USER",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Deleted user account @{username}."
    )
    return {"status": "success", "message": f"User @{username} deleted"}
