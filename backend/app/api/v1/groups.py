from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.models.device import Group, Device
from app.models.user import User
from app.schemas.device import GroupResponse, GroupCreate, GroupUpdate
from app.api.deps import get_current_user, require_permission
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/groups", tags=["Workstation Groups"])

@router.get("", response_model=List[GroupResponse])
async def list_groups(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("groups.view"))
):
    stmt = select(Group).order_by(Group.name.asc())
    result = await db.execute(stmt)
    groups = result.scalars().all()

    response = []
    for g in groups:
        # count active devices
        count_stmt = select(func.count(Device.id)).where(Device.group_id == g.id, Device.lifecycle_state != "DECOMMISSIONED")
        c_res = await db.execute(count_stmt)
        dev_count = c_res.scalar() or 0

        response.append(
            GroupResponse(
                id=g.id,
                name=g.name,
                description=g.description,
                color=g.color or "blue",
                default_schedule_id=g.default_schedule_id,
                device_count=dev_count,
                created_at=g.created_at.isoformat() if g.created_at else ""
            )
        )
    return response

@router.post("", response_model=GroupResponse)
async def create_group(
    group_in: GroupCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("groups.create"))
):
    group = Group(
        name=group_in.name,
        description=group_in.description,
        color=group_in.color or "blue",
        default_schedule_id=group_in.default_schedule_id
    )
    db.add(group)
    await db.commit()
    await db.refresh(group)

    await record_audit_log(
        db=db,
        action="GROUP_CREATED",
        target=group.name,
        target_type="GROUP",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Created group '{group.name}'."
    )

    return GroupResponse(
        id=group.id,
        name=group.name,
        description=group.description,
        color=group.color,
        default_schedule_id=group.default_schedule_id,
        device_count=0,
        created_at=group.created_at.isoformat()
    )

@router.delete("/{group_id}")
async def delete_group(
    group_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("groups.delete"))
):
    stmt = select(Group).where(Group.id == group_id)
    result = await db.execute(stmt)
    group = result.scalars().first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    name = group.name
    await db.delete(group)
    await db.commit()

    await record_audit_log(
        db=db,
        action="GROUP_DELETED",
        target=name,
        target_type="GROUP",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Deleted group '{name}'."
    )
    return {"status": "success", "message": f"Group {name} deleted"}
