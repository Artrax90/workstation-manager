from typing import List, Optional
from pydantic import BaseModel

class PermissionResponse(BaseModel):
    id: str
    name: str
    category: str
    description: Optional[str] = None

    class Config:
        from_attributes = True

class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None
    scope_type: str = "all" # all, groups, devices
    scope_target: Optional[str] = ""
    permission_ids: List[str] = []

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    scope_type: Optional[str] = None
    scope_target: Optional[str] = None
    permission_ids: Optional[List[str]] = None

class RoleResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    is_system: bool
    scope_type: str
    scope_target: Optional[str] = None
    permission_ids: List[str] = []
    user_count: int = 0
    created_at: str

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    display_name: str
    email: str
    password: str
    role_ids: List[str] = []
    enabled: bool = True
    telegram_user_id: Optional[str] = None
    telegram_username: Optional[str] = None

class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    role_ids: Optional[List[str]] = None
    enabled: Optional[bool] = None
    telegram_user_id: Optional[str] = None
    telegram_username: Optional[str] = None

class UserDetailResponse(BaseModel):
    id: str
    username: str
    display_name: str
    email: str
    enabled: bool
    is_superadmin: bool
    roles: List[RoleResponse] = []
    telegram_user_id: Optional[str] = None
    telegram_username: Optional[str] = None
    last_login: Optional[str] = None
    created_at: str

    class Config:
        from_attributes = True
