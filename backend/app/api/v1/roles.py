from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.models.user import Role, Permission, User, user_roles
from app.schemas.user import RoleResponse, RoleCreate, RoleUpdate, PermissionResponse
from app.api.deps import get_current_user, require_permission
from app.core.permissions import ALL_PERMISSIONS
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/roles", tags=["RBAC & Roles"])

def map_role(r: Role, count: int = 0) -> RoleResponse:
    return RoleResponse(
        id=r.id,
        name=r.name,
        description=r.description,
        is_system=r.is_system,
        scope_type=r.scope_type or "all",
        scope_target=r.scope_target or "",
        permission_ids=[p.id for p in r.permissions],
        user_count=count,
        created_at=r.created_at.isoformat() if r.created_at else ""
    )

@router.get("/permissions", response_model=List[PermissionResponse])
async def list_permissions(
    current_user: User = Depends(require_permission("permissions.view"))
):
    return [PermissionResponse(**p) for p in ALL_PERMISSIONS]

@router.get("", response_model=List[RoleResponse])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("roles.view"))
):
    stmt = select(Role).order_by(Role.created_at.asc())
    result = await db.execute(stmt)
    roles = result.scalars().all()

    response = []
    for r in roles:
        # Get count of assigned users
        count_stmt = select(func.count(user_roles.c.user_id)).where(user_roles.c.role_id == r.id)
        c_res = await db.execute(count_stmt)
        user_count = c_res.scalar() or 0
        response.append(map_role(r, user_count))
    return response

@router.post("", response_model=RoleResponse)
async def create_role(
    role_in: RoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("roles.create"))
):
    # Check name uniqueness
    check = await db.execute(select(Role).where(Role.name == role_in.name))
    if check.scalars().first():
        raise HTTPException(status_code=400, detail="Role name already exists")

    new_role = Role(
        name=role_in.name,
        description=role_in.description,
        is_system=False, # Custom role
        scope_type=role_in.scope_type or "all",
        scope_target=role_in.scope_target or ""
    )

    if role_in.permission_ids:
        perm_stmt = select(Permission).where(Permission.id.in_(role_in.permission_ids))
        perm_res = await db.execute(perm_stmt)
        new_role.permissions = list(perm_res.scalars().all())

    db.add(new_role)
    await db.commit()
    await db.refresh(new_role)

    await record_audit_log(
        db=db,
        action="ROLE_CREATED",
        target=new_role.name,
        target_type="ROLE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Created custom role '{new_role.name}' with {len(new_role.permissions)} permissions."
    )

    return map_role(new_role, 0)

@router.put("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: str,
    role_in: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("roles.edit"))
):
    stmt = select(Role).where(Role.id == role_id)
    result = await db.execute(stmt)
    role = result.scalars().first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    if role.is_system and role_in.name and role_in.name != role.name:
        raise HTTPException(status_code=400, detail="Cannot rename system role")

    if role_in.name is not None: role.name = role_in.name
    if role_in.description is not None: role.description = role_in.description
    if role_in.scope_type is not None: role.scope_type = role_in.scope_type
    if role_in.scope_target is not None: role.scope_target = role_in.scope_target

    if role_in.permission_ids is not None and not (role.is_system and role.name == "Super Admin"):
        perm_stmt = select(Permission).where(Permission.id.in_(role_in.permission_ids))
        perm_res = await db.execute(perm_stmt)
        role.permissions = list(perm_res.scalars().all())

    await db.commit()
    await db.refresh(role)

    await record_audit_log(
        db=db,
        action="ROLE_UPDATED",
        target=role.name,
        target_type="ROLE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Updated role '{role.name}'."
    )

    return map_role(role, len(role.users))

@router.delete("/{role_id}")
async def delete_role(
    role_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("roles.delete"))
):
    stmt = select(Role).where(Role.id == role_id)
    result = await db.execute(stmt)
    role = result.scalars().first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    if role.is_system:
        raise HTTPException(status_code=400, detail="Cannot delete built-in system role.")

    name = role.name
    await db.delete(role)
    await db.commit()

    await record_audit_log(
        db=db,
        action="ROLE_DELETED",
        target=name,
        target_type="ROLE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Deleted custom role '{name}'."
    )
    return {"status": "success", "message": f"Role {name} deleted"}
