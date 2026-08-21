from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, BigInteger
from datetime import datetime, timezone
import uuid
from app.core.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class AgentBuild(Base):
    __tablename__ = "agent_builds"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    version = Column(String(32), default="1.0.0")
    platform = Column(String(64), nullable=False) # Windows, Debian/Ubuntu, RPM Linux, Generic Linux
    architecture = Column(String(32), default="x64") # x64, arm64
    package_type = Column(String(32), default=".exe") # .exe, .deb, .rpm, binary
    filename = Column(String(128), nullable=False)
    file_size_bytes = Column(BigInteger, default=15728640) # ~15MB
    sha256 = Column(String(64), nullable=False)
    download_path = Column(String(256), nullable=False)
    build_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class EnrollmentToken(Base):
    __tablename__ = "enrollment_tokens"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    token = Column(String(64), unique=True, nullable=False, index=True) # e.g. WM-7F4K-29MZ-8A21
    group_id = Column(String(36), ForeignKey("groups.id", ondelete="SET NULL"), nullable=True)
    device_id = Column(String(36), nullable=True)
    created_by = Column(String(128), default="Admin")
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_used = Column(Boolean, default=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    used_by_hostname = Column(String(128), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
