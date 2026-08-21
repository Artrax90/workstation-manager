from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.power import Schedule
from app.models.user import User
from app.schemas.power import ScheduleResponse, ScheduleCreate, ScheduleUpdate
from app.api.deps import get_current_user, require_permission
from app.services.scheduler_service import run_schedule_by_id
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/schedules", tags=["Automation Schedules"])

def map_schedule(s: Schedule) -> ScheduleResponse:
    return ScheduleResponse(
        id=s.id,
        name=s.name,
        description=s.description,
        enabled=s.enabled,
        timezone=s.timezone or "Europe/Berlin",
        action=s.action,
        time_of_day=s.time_of_day,
        days=s.days or "Mon,Tue,Wed,Thu,Fri",
        target_type=s.target_type or "GROUP",
        target_id=s.target_id or "ALL",
        target_name=s.target_name or "All Devices",
        skip_next_run=s.skip_next_run,
        holidays_enabled=s.holidays_enabled,
        exception_dates=s.exception_dates or [],
        last_run_at=s.last_run_at.isoformat() if s.last_run_at else None,
        next_run_at=s.next_run_at.isoformat() if s.next_run_at else None,
        last_status=s.last_status,
        created_at=s.created_at.isoformat() if s.created_at else ""
    )

@router.get("", response_model=List[ScheduleResponse])
async def list_schedules(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("schedules.view"))
):
    stmt = select(Schedule).order_by(Schedule.time_of_day.asc())
    result = await db.execute(stmt)
    schedules = result.scalars().all()
    return [map_schedule(s) for s in schedules]

@router.post("", response_model=ScheduleResponse)
async def create_schedule(
    s_in: ScheduleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("schedules.create"))
):
    schedule = Schedule(
        name=s_in.name,
        description=s_in.description,
        enabled=s_in.enabled,
        timezone=s_in.timezone,
        action=s_in.action,
        time_of_day=s_in.time_of_day,
        days=s_in.days,
        target_type=s_in.target_type,
        target_id=s_in.target_id,
        target_name=s_in.target_name,
        skip_next_run=s_in.skip_next_run,
        holidays_enabled=s_in.holidays_enabled,
        exception_dates=s_in.exception_dates
    )
    db.add(schedule)
    await db.commit()
    await db.refresh(schedule)

    await record_audit_log(
        db=db,
        action="SCHEDULE_CREATED",
        target=schedule.name,
        target_type="SCHEDULE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Created automation schedule '{schedule.name}' for {schedule.time_of_day}."
    )
    return map_schedule(schedule)

@router.put("/{schedule_id}", response_model=ScheduleResponse)
async def update_schedule(
    schedule_id: str,
    s_in: ScheduleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("schedules.edit"))
):
    stmt = select(Schedule).where(Schedule.id == schedule_id)
    result = await db.execute(stmt)
    schedule = result.scalars().first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    if s_in.name is not None: schedule.name = s_in.name
    if s_in.description is not None: schedule.description = s_in.description
    if s_in.enabled is not None: schedule.enabled = s_in.enabled
    if s_in.timezone is not None: schedule.timezone = s_in.timezone
    if s_in.action is not None: schedule.action = s_in.action
    if s_in.time_of_day is not None: schedule.time_of_day = s_in.time_of_day
    if s_in.days is not None: schedule.days = s_in.days
    if s_in.target_type is not None: schedule.target_type = s_in.target_type
    if s_in.target_id is not None: schedule.target_id = s_in.target_id
    if s_in.target_name is not None: schedule.target_name = s_in.target_name
    if s_in.skip_next_run is not None: schedule.skip_next_run = s_in.skip_next_run
    if s_in.holidays_enabled is not None: schedule.holidays_enabled = s_in.holidays_enabled
    if s_in.exception_dates is not None: schedule.exception_dates = s_in.exception_dates

    await db.commit()
    await db.refresh(schedule)

    await record_audit_log(
        db=db,
        action="SCHEDULE_UPDATED",
        target=schedule.name,
        target_type="SCHEDULE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Updated automation schedule '{schedule.name}'."
    )
    return map_schedule(schedule)

@router.post("/{schedule_id}/run-now")
async def run_schedule_now(
    schedule_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("schedules.edit"))
):
    success = await run_schedule_by_id(db, schedule_id, trigger_user=current_user.username)
    if not success:
        raise HTTPException(status_code=400, detail="Schedule execution skipped or disabled.")
    return {"status": "success", "message": "Schedule executed successfully."}

@router.post("/{schedule_id}/skip-next")
async def toggle_skip_next(
    schedule_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("schedules.edit"))
):
    stmt = select(Schedule).where(Schedule.id == schedule_id)
    result = await db.execute(stmt)
    schedule = result.scalars().first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    schedule.skip_next_run = not schedule.skip_next_run
    await db.commit()
    return {"status": "success", "skip_next_run": schedule.skip_next_run}

@router.delete("/{schedule_id}")
async def delete_schedule(
    schedule_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("schedules.delete"))
):
    stmt = select(Schedule).where(Schedule.id == schedule_id)
    result = await db.execute(stmt)
    schedule = result.scalars().first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    name = schedule.name
    await db.delete(schedule)
    await db.commit()

    await record_audit_log(
        db=db,
        action="SCHEDULE_DELETED",
        target=name,
        target_type="SCHEDULE",
        user=current_user.username,
        source="WEB",
        result="Success",
        details=f"Deleted automation schedule '{name}'."
    )
    return {"status": "success", "message": f"Schedule {name} deleted"}
