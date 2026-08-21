from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.command import Command
from app.models.device import Device
from app.models.user import User
from app.schemas.command import CommandResponse
from app.api.deps import get_current_user, require_permission, apply_device_scope

router = APIRouter(prefix="/commands", tags=["Command System"])

def map_command(c: Command) -> CommandResponse:
    return CommandResponse(
        id=c.id,
        device_id=c.device_id,
        action=c.action,
        execution_profile=c.execution_profile or "SYSTEM",
        requested_by=c.requested_by,
        source=c.source,
        status=c.status,
        retry_count=c.retry_count or 0,
        max_retries=c.max_retries or 3,
        parameters=c.parameters or {},
        result_data=c.result_data or {},
        error_message=c.error_message,
        created_at=c.created_at.isoformat() if c.created_at else "",
        started_at=c.started_at.isoformat() if c.started_at else None,
        completed_at=c.completed_at.isoformat() if c.completed_at else None
    )

@router.get("", response_model=List[CommandResponse])
async def list_commands(
    device_id: Optional[str] = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(Command)
    if device_id:
        stmt = stmt.where(Command.device_id == device_id)
    stmt = stmt.order_by(Command.created_at.desc()).limit(limit)
    result = await db.execute(stmt)
    commands = result.scalars().all()
    return [map_command(c) for c in commands]

@router.get("/{command_id}", response_model=CommandResponse)
async def get_command(
    command_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("devices.view"))
):
    stmt = select(Command).where(Command.id == command_id)
    result = await db.execute(stmt)
    command = result.scalars().first()
    if not command:
        raise HTTPException(status_code=404, detail="Command not found")
    return map_command(command)
