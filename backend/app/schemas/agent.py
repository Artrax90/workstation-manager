from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class AgentBuildResponse(BaseModel):
    id: str
    version: str
    platform: str
    architecture: str
    package_type: str
    filename: str
    file_size_bytes: int
    sha256: str
    download_url: str
    build_date: str

    class Config:
        from_attributes = True

class EnrollmentTokenCreate(BaseModel):
    group_id: Optional[str] = None
    device_id: Optional[str] = None
    expires_in_hours: int = 24

class EnrollmentTokenResponse(BaseModel):
    id: str
    token: str
    group_id: Optional[str] = None
    group_name: Optional[str] = None
    device_id: Optional[str] = None
    created_by: str
    expires_at: str
    is_used: bool
    created_at: str

    class Config:
        from_attributes = True

class AgentEnrollmentRequest(BaseModel):
    token: str
    hostname: str
    mac: str
    ip: str
    os_name: str
    os_version: str
    os_build: Optional[str] = None
    agent_version: str
    hardware_snapshot: Dict[str, Any]

class AgentEnrollmentResponse(BaseModel):
    device_id: str
    device_name: str
    server_ws_url: str
    auth_token: str
    status: str

class AgentHeartbeatRequest(BaseModel):
    device_id: str
    auth_token: str
    agent_version: str
    current_user: Optional[str] = None
    cpu_usage: float
    ram_usage: float
    disk_usage: float
    network_rx_mb: float = 0.0
    network_tx_mb: float = 0.0
    uptime: str
    hardware_snapshot: Optional[Dict[str, Any]] = None
