from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Float, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid
from app.core.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class Group(Base):
    __tablename__ = "groups"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(64), unique=True, nullable=False, index=True)
    description = Column(String(256), nullable=True)
    color = Column(String(32), default="blue")
    default_schedule_id = Column(String(36), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    devices = relationship("Device", back_populates="group", lazy="selectin")

class Device(Base):
    __tablename__ = "devices"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    
    # -------------------------------------------------------------
    # Administrative data (Editable by Admin)
    # -------------------------------------------------------------
    name = Column(String(128), nullable=False, index=True)
    inventory_number = Column(String(64), unique=True, nullable=True, index=True)
    description = Column(Text, nullable=True)
    group_id = Column(String(36), ForeignKey("groups.id", ondelete="SET NULL"), nullable=True)
    location = Column(String(128), nullable=True)
    responsible = Column(String(128), nullable=True)
    tags = Column(JSON, default=list)  # List[str]
    notes = Column(Text, nullable=True)
    custom_fields = Column(JSON, default=dict)
    maintenance = Column(Boolean, default=False)
    lifecycle_state = Column(String(32), default="MANAGED") # NEW, PENDING_ENROLLMENT, MANAGED, MAINTENANCE, DECOMMISSIONED, REVOKED
    
    # WoL configuration
    wol_enabled = Column(Boolean, default=True)
    wol_retries = Column(Integer, default=3)
    wol_interval_seconds = Column(Integer, default=60)
    wol_startup_timeout_seconds = Column(Integer, default=300)
    
    # Alert Policy: FULL, HARDWARE, CUSTOM
    alert_policy_type = Column(String(32), default="FULL")
    custom_alert_rules = Column(JSON, default=dict) # {"availability.offline": True, "hardware.ram": True, ...}

    # -------------------------------------------------------------
    # Auto-collected data (Agent-controlled, Read-Only for Admin)
    # -------------------------------------------------------------
    hostname = Column(String(128), nullable=False, index=True)
    ip = Column(String(64), nullable=False)
    mac = Column(String(32), nullable=False, index=True)
    os_name = Column(String(64), default="Windows")
    os_version = Column(String(128), default="Windows 11 Pro")
    os_build = Column(String(64), nullable=True)
    agent_version = Column(String(32), default="1.0.0")
    
    power_status = Column(String(32), default="On") # On, Off, Booting, Shutting down, Unknown, Error
    agent_status = Column(String(32), default="Connected") # Connected, Disconnected, Outdated
    health_status = Column(String(32), default="Healthy") # Healthy, Warning, Critical
    rdp_status = Column(String(32), default="Running") # Running, Stopped, Error
    
    current_user = Column(String(128), default="None")
    cpu_usage = Column(Float, default=0.0)
    ram_usage = Column(Float, default=0.0)
    disk_usage = Column(Float, default=0.0)
    network_rx_mb = Column(Float, default=0.0)
    network_tx_mb = Column(Float, default=0.0)
    uptime = Column(String(64), default="0d 0h 0m")
    
    last_seen = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    last_boot_time = Column(DateTime(timezone=True), nullable=True)
    last_shutdown_time = Column(DateTime(timezone=True), nullable=True)
    enrollment_token_used = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    group = relationship("Group", back_populates="devices", lazy="selectin")
    credentials = relationship("DeviceCredential", back_populates="device", cascade="all, delete-orphan", lazy="selectin")
    hardware_snapshots = relationship("HardwareSnapshot", back_populates="device", cascade="all, delete-orphan", lazy="selectin")
    hardware_changes = relationship("HardwareChange", back_populates="device", cascade="all, delete-orphan", lazy="selectin")
    metrics = relationship("DeviceMetric", back_populates="device", cascade="all, delete-orphan", lazy="selectin")

class DeviceCredential(Base):
    __tablename__ = "device_credentials"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    device_id = Column(String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    profile_type = Column(String(32), default="LOCAL_USER") # SYSTEM, LOCAL_USER, LOCAL_ADMIN, SPECIAL_USER
    username = Column(String(128), nullable=False)
    encrypted_password = Column(Text, nullable=True)
    domain = Column(String(64), nullable=True)
    is_active = Column(Boolean, default=True)
    last_tested = Column(DateTime(timezone=True), nullable=True)
    test_status = Column(String(32), default="NOT_TESTED") # NOT_TESTED, SUCCESS, FAILED
    test_message = Column(String(256), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    device = relationship("Device", back_populates="credentials")
