from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class HardwareSnapshotResponse(BaseModel):
    id: str
    device_id: str
    is_baseline: bool
    cpu_summary: Optional[str] = None
    ram_total_gb: float
    gpu_summary: Optional[str] = None
    storage_summary: Optional[str] = None
    motherboard_summary: Optional[str] = None
    bios_version: Optional[str] = None
    raw_components: Dict[str, Any] = {}
    collected_at: str

    class Config:
        from_attributes = True

class HardwareChangeResponse(BaseModel):
    id: str
    device_id: str
    component_type: str
    change_type: str
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    severity: str
    detected_at: str
    status: str
    accepted_by: Optional[str] = None
    accepted_at: Optional[str] = None
    details: Dict[str, Any] = {}

    class Config:
        from_attributes = True
