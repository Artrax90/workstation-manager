from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class AlertResponse(BaseModel):
    id: str
    device_id: Optional[str] = None
    device_name: Optional[str] = None
    group_name: Optional[str] = None
    alert_type: str
    severity: str # INFO, WARNING, CRITICAL
    state: str # Open, Acknowledged, Resolved
    title: str
    description: str
    source: str
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[str] = None
    resolved_by: Optional[str] = None
    resolved_at: Optional[str] = None
    resolution_note: Optional[str] = None
    details: Dict[str, Any] = {}
    created_at: str

    class Config:
        from_attributes = True

class AlertAcknowledgeRequest(BaseModel):
    note: Optional[str] = None

class AlertResolveRequest(BaseModel):
    resolution_note: str

class AlertPolicyUpdate(BaseModel):
    policy_type: str # FULL, HARDWARE, CUSTOM
    custom_rules: Dict[str, bool] = {}
