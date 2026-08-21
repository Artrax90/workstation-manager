from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class GroupBase(BaseModel):
    name: str
    description: Optional[str] = None
    color: str = "blue"
    default_schedule_id: Optional[str] = None

class GroupCreate(GroupBase):
    pass

class GroupUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    color: Optional[str] = None
    default_schedule_id: Optional[str] = None

class GroupResponse(GroupBase):
    id: str
    device_count: int = 0
    created_at: str

    class Config:
        from_attributes = True

class DeviceCredentialCreate(BaseModel):
    profile_type: str = "LOCAL_USER" # SYSTEM, LOCAL_USER, LOCAL_ADMIN, SPECIAL_USER
    username: str
    password: Optional[str] = None
    domain: Optional[str] = None

class DeviceCredentialResponse(BaseModel):
    id: str
    device_id: str
    profile_type: str
    username: str
    domain: Optional[str] = None
    is_active: bool
    last_tested: Optional[str] = None
    test_status: str
    test_message: Optional[str] = None

    class Config:
        from_attributes = True

class DeviceUpdateAdmin(BaseModel):
    name: Optional[str] = None
    inventory_number: Optional[str] = None
    description: Optional[str] = None
    group_id: Optional[str] = None
    location: Optional[str] = None
    responsible: Optional[str] = None
    tags: Optional[List[str]] = None
    notes: Optional[str] = None
    custom_fields: Optional[Dict[str, Any]] = None
    maintenance: Optional[bool] = None
    wol_enabled: Optional[bool] = None
    wol_retries: Optional[int] = None
    wol_interval_seconds: Optional[int] = None
    wol_startup_timeout_seconds: Optional[int] = None
    alert_policy_type: Optional[str] = None # FULL, HARDWARE, CUSTOM
    custom_alert_rules: Optional[Dict[str, bool]] = None

class DeviceResponse(BaseModel):
    id: str
    # Administrative data
    name: str
    inventory_number: Optional[str] = None
    description: Optional[str] = None
    group_id: Optional[str] = None
    group_name: Optional[str] = None
    location: Optional[str] = None
    responsible: Optional[str] = None
    tags: List[str] = []
    notes: Optional[str] = None
    custom_fields: Dict[str, Any] = {}
    maintenance: bool
    lifecycle_state: str
    wol_enabled: bool
    wol_retries: int
    wol_interval_seconds: int
    wol_startup_timeout_seconds: int
    alert_policy_type: str
    custom_alert_rules: Dict[str, bool] = {}

    # Auto-collected data (Agent-controlled)
    hostname: str
    ip: str
    mac: str
    os_name: str
    os_version: str
    os_build: Optional[str] = None
    agent_version: str
    power_status: str
    agent_status: str
    health_status: str
    rdp_status: str
    current_user: str
    cpu_usage: float
    ram_usage: float
    disk_usage: float
    network_rx_mb: float
    network_tx_mb: float
    uptime: str
    last_seen: str
    created_at: str

    class Config:
        from_attributes = True

class DashboardStatsResponse(BaseModel):
    total: int
    online: int
    offline: int
    problems: int
    active_rdp: int
    disconnected_rdp: int
    outdated_agents: int
    maintenance_count: int
