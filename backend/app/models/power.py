from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text, JSON
from datetime import datetime, timezone
import uuid
from app.core.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(128), nullable=False)
    description = Column(String(256), nullable=True)
    enabled = Column(Boolean, default=True)
    timezone = Column(String(64), default="Europe/Berlin")
    
    action = Column(String(32), nullable=False) # WAKE, SHUTDOWN, FORCE_SHUTDOWN, REBOOT, CHECK_ONLINE, CLEANUP_SESSIONS
    time_of_day = Column(String(8), nullable=False) # "07:50", "22:00"
    days = Column(String(64), default="Mon,Tue,Wed,Thu,Fri") # "Mon,Tue,Wed,Thu,Fri" or "Every day"
    
    target_type = Column(String(32), default="GROUP") # ALL, GROUP, DEVICE
    target_id = Column(String(64), default="ALL") # group id, device id, or "ALL"
    target_name = Column(String(128), default="All Devices")
    
    skip_next_run = Column(Boolean, default=False)
    holidays_enabled = Column(Boolean, default=True)
    exception_dates = Column(JSON, default=list) # ["2026-12-25", "2026-01-01"]
    
    last_run_at = Column(DateTime(timezone=True), nullable=True)
    next_run_at = Column(DateTime(timezone=True), nullable=True)
    last_status = Column(String(32), nullable=True) # SUCCESS, FAILED, SKIPPED
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
