from typing import List, Optional
from pydantic import BaseModel

class ScheduleBase(BaseModel):
    name: str
    description: Optional[str] = None
    enabled: bool = True
    timezone: str = "Europe/Berlin"
    action: str # WAKE, SHUTDOWN, FORCE_SHUTDOWN, REBOOT, CHECK_ONLINE, CLEANUP_SESSIONS
    time_of_day: str # "07:50"
    days: str = "Mon,Tue,Wed,Thu,Fri"
    target_type: str = "GROUP" # ALL, GROUP, DEVICE
    target_id: str = "ALL"
    target_name: str = "All Devices"
    skip_next_run: bool = False
    holidays_enabled: bool = True
    exception_dates: List[str] = []

class ScheduleCreate(ScheduleBase):
    pass

class ScheduleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None
    timezone: Optional[str] = None
    action: Optional[str] = None
    time_of_day: Optional[str] = None
    days: Optional[str] = None
    target_type: Optional[str] = None
    target_id: Optional[str] = None
    target_name: Optional[str] = None
    skip_next_run: Optional[bool] = None
    holidays_enabled: Optional[bool] = None
    exception_dates: Optional[List[str]] = None

class ScheduleResponse(ScheduleBase):
    id: str
    last_run_at: Optional[str] = None
    next_run_at: Optional[str] = None
    last_status: Optional[str] = None
    created_at: str

    class Config:
        from_attributes = True

class PowerActionRequest(BaseModel):
    action: str # WAKE, SHUTDOWN, FORCE_SHUTDOWN, REBOOT
    execution_profile: str = "SYSTEM"
    reason: Optional[str] = None
