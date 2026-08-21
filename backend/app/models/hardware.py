from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Float, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid
from app.core.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class HardwareSnapshot(Base):
    __tablename__ = "hardware_snapshots"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    device_id = Column(String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    is_baseline = Column(Boolean, default=False, index=True)
    
    # Summary specs
    cpu_summary = Column(String(256), nullable=True) # e.g. "Intel Core i5-12400 (6C/12T @ 2.50GHz)"
    ram_total_gb = Column(Float, default=0.0)        # e.g. 16.0
    gpu_summary = Column(String(256), nullable=True) # e.g. "Intel UHD Graphics 730"
    storage_summary = Column(String(256), nullable=True) # e.g. "512 GB NVMe SSD"
    motherboard_summary = Column(String(256), nullable=True) # e.g. "ASUSTeK PRIME B660M-A D4"
    bios_version = Column(String(128), nullable=True) # e.g. "1.24"
    
    # Detailed JSON components tree
    # Includes: cpu, ram_modules: [...], disks: [...], gpus: [...], motherboard, bios, network_adapters: [...], monitors: [...]
    raw_components = Column(JSON, default=dict)
    
    collected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    device = relationship("Device", back_populates="hardware_snapshots")

class HardwareChange(Base):
    __tablename__ = "hardware_changes"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    device_id = Column(String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    component_type = Column(String(64), nullable=False) # RAM, CPU, GPU, Storage, Motherboard, BIOS, Network, Monitor
    change_type = Column(String(32), default="MODIFIED") # ADDED, REMOVED, MODIFIED, CAPACITY_DECREASE, CAPACITY_INCREASE
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    severity = Column(String(32), default="CRITICAL") # INFO, WARNING, CRITICAL
    detected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    status = Column(String(32), default="OPEN") # OPEN, ACCEPTED_BASELINE, ACKNOWLEDGED
    accepted_by = Column(String(128), nullable=True)
    accepted_at = Column(DateTime(timezone=True), nullable=True)
    details = Column(JSON, default=dict)

    device = relationship("Device", back_populates="hardware_changes")
