from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class CommandResponse(BaseModel):
    id: str
    device_id: str
    action: str
    execution_profile: str
    requested_by: str
    source: str
    status: str
    retry_count: int
    max_retries: int
    parameters: Dict[str, Any] = {}
    result_data: Dict[str, Any] = {}
    error_message: Optional[str] = None
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    class Config:
        from_attributes = True

class BulkOperationItemResponse(BaseModel):
    id: str
    device_id: str
    device_name: Optional[str] = None
    command_id: Optional[str] = None
    status: str
    error_message: Optional[str] = None
    completed_at: Optional[str] = None

    class Config:
        from_attributes = True

class BulkOperationCreate(BaseModel):
    action: str # WAKE, SHUTDOWN, FORCE_SHUTDOWN, REBOOT, ASSIGN_GROUP, ASSIGN_SCHEDULE
    device_ids: List[str]
    parameters: Dict[str, Any] = {}

class BulkOperationResponse(BaseModel):
    id: str
    action: str
    created_by: str
    source: str
    total_targets: int
    pending_count: int
    success_count: int
    failed_count: int
    status: str
    items: List[BulkOperationItemResponse] = []
    created_at: str
    completed_at: Optional[str] = None

    class Config:
        from_attributes = True
