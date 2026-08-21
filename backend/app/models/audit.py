from sqlalchemy import Column, String, DateTime, Text, JSON
from datetime import datetime, timezone
import uuid
from app.core.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    user = Column(String(128), default="SYSTEM", index=True)
    source = Column(String(32), default="SYSTEM", index=True) # WEB, TELEGRAM, SCHEDULER, AGENT, SYSTEM
    action = Column(String(64), nullable=False, index=True)
    target = Column(String(128), nullable=True, index=True)
    target_type = Column(String(32), default="DEVICE") # DEVICE, GROUP, USER, ROLE, SCHEDULE, CREDENTIAL, ALERT, SYSTEM
    result = Column(String(32), default="Success") # Success, Failed, Pending
    ip_address = Column(String(64), nullable=True)
    details = Column(Text, nullable=True)
    metadata_json = Column(JSON, default=dict)
