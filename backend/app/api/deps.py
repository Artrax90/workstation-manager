from typing import Generator, Optional, List, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.device import Device, Group

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    query = select(User).where(User.username == username)
    result = await db.execute(query)
    user = result.scalars().first()
    if user is None or not user.enabled:
        raise credentials_exception
    return user

def require_permission(permission_id: str):
    """Dependency that enforces a specific RBAC permission."""
    async def permission_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.is_superadmin:
            return current_user
            
        user_permissions = set()
        for role in current_user.roles:
            for perm in role.permissions:
                user_permissions.add(perm.id)
                
        if permission_id not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied. Required: '{permission_id}'"
            )
        return current_user
    return permission_checker

def apply_device_scope(user: User, query):
    """Applies scope filtering to a SQLAlchemy Device query."""
    if user.is_superadmin:
        return query

    # Collect all scopes from assigned roles
    has_all_scope = any(r.scope_type == "all" for r in user.roles)
    if has_all_scope:
        return query

    group_names = []
    device_names = []
    for r in user.roles:
        if r.scope_type == "groups" and r.scope_target:
            group_names.extend([g.strip() for g in r.scope_target.split(",") if g.strip()])
        elif r.scope_type == "devices" and r.scope_target:
            device_names.extend([d.strip() for d in r.scope_target.split(",") if d.strip()])

    if group_names:
        query = query.join(Device.group, isouter=True).where(Group.name.in_(group_names))
    elif device_names:
        query = query.where(Device.name.in_(device_names))
    else:
        # User has no valid scope targets assigned -> return empty
        query = query.where(Device.id == "none")

    return query
