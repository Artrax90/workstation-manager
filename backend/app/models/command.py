from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid
from app.core.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class Command(Base):
    __tablename__ = "commands"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    device_id = Column(String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(String(64), nullable=False) # WAKE, SHUTDOWN, FORCE_SHUTDOWN, REBOOT, TEST_CREDENTIALS, RUN_TASK, LOGOFF_SESSION
    execution_profile = Column(String(32), default="SYSTEM")
    
    requested_by = Column(String(128), default="SYSTEM")
    source = Column(String(32), default="WEB") # WEB, TELEGRAM, SCHEDULER, SYSTEM, AGENT
    
    status = Column(String(32), default="PENDING", index=True) # PENDING, IN_PROGRESS, SUCCESS, FAILED, TIMED_OUT
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    idempotency_key = Column(String(128), nullable=True, index=True)
    
    parameters = Column(JSON, default=dict)
    result_data = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

class BulkOperation(Base):
    __tablename__ = "bulk_operations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    action = Column(String(64), nullable=False)
    created_by = Column(String(128), default="SYSTEM")
    source = Column(String(32), default="WEB")
    
    total_targets = Column(Integer, default=0)
    pending_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)
    status = Column(String(32), default="RUNNING") # RUNNING, COMPLETED, PARTIALLY_FAILED, FAILED
    
    parameters = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime(timezone=True), nullable=True)

    items = relationship("BulkOperationItem", back_populates="bulk_operation", cascade="all, delete-orphan", lazy="selectin")

class BulkOperationItem(Base):
    __tablename__ = "bulk_operation_items"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    bulk_id = Column(String(36), ForeignKey("bulk_operations.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id = Column(String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    device_name = Column(String(128), nullable=True)
    command_id = Column(String(36), ForeignKey("commands.id", ondelete="SET NULL"), nullable=True)
    
    status = Column(String(32), default="PENDING") # PENDING, IN_PROGRESS, SUCCESS, FAILED
    error_message = Column(Text, nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    bulk_operation = relationship("BulkOperation", back_populates="items")
