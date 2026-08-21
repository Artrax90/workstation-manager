from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Text, JSON
from datetime import datetime, timezone
import uuid
from app.core.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    device_id = Column(String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=True, index=True)
    device_name = Column(String(128), nullable=True)
    group_name = Column(String(128), nullable=True)
    
    alert_type = Column(String(64), nullable=False, index=True) 
    # Types: HARDWARE_CHANGE_RAM, HARDWARE_CHANGE_CPU, HARDWARE_CHANGE_GPU, HARDWARE_CHANGE_DISK, 
    # HARDWARE_CHANGE_MOTHERBOARD, HARDWARE_CHANGE_BIOS, HARDWARE_CHANGE_NETWORK,
    # AVAILABILITY_OFFLINE, AGENT_OFFLINE, FAILED_WOL, FAILED_STARTUP, FAILED_SHUTDOWN, UNEXPECTED_REBOOT,
    # HIGH_CPU, HIGH_RAM, DISK_ALMOST_FULL, AGENT_OUTDATED, AGENT_ERROR
    
    severity = Column(String(32), default="WARNING", index=True) # INFO, WARNING, CRITICAL
    state = Column(String(32), default="Open", index=True) # Open, Acknowledged, Resolved
    
    title = Column(String(256), nullable=False)
    description = Column(Text, nullable=False)
    source = Column(String(32), default="SYSTEM") # AGENT, MONITORING, SCHEDULER, SYSTEM
    
    acknowledged_by = Column(String(128), nullable=True)
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    resolved_by = Column(String(128), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    resolution_note = Column(Text, nullable=True)
    
    details = Column(JSON, default=dict)
    telegram_notified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
