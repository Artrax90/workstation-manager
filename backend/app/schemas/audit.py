from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class AuditLogResponse(BaseModel):
    id: str
    timestamp: str
    user: str
    source: str
    action: str
    target: Optional[str] = None
    target_type: str
    result: str
    ip_address: Optional[str] = None
    details: Optional[str] = None
    metadata_json: Dict[str, Any] = {}

    class Config:
        from_attributes = True

class SystemSettingsResponse(BaseModel):
    workspace_name: str = "Northstar Ops"
    default_timezone: str = "Europe/Berlin"
    maintenance_mode_suppress_alerts: bool = True
    maintenance_mode_suppress_schedules: bool = True
    realtime_updates_enabled: bool = True
    metrics_retention_days: int = 30
    audit_retention_days: int = 365
    telegram_bot_token: Optional[str] = None
    telegram_bot_enabled: bool = False
    telegram_bot_username: Optional[str] = None

class SystemSettingsUpdate(BaseModel):
    workspace_name: Optional[str] = None
    default_timezone: Optional[str] = None
    maintenance_mode_suppress_alerts: Optional[bool] = None
    maintenance_mode_suppress_schedules: Optional[bool] = None
    realtime_updates_enabled: Optional[bool] = None
    metrics_retention_days: Optional[int] = None
    audit_retention_days: Optional[int] = None
    telegram_bot_token: Optional[str] = None
    telegram_bot_enabled: Optional[bool] = None
