from typing import Optional, List
from pydantic import BaseModel

class UserResponse(BaseModel):
    id: str
    username: str
    display_name: str
    email: str
    enabled: bool
    is_superadmin: bool
    roles: List[str] = []
    permissions: List[str] = []
    scope_type: str = "all"
    scope_targets: List[str] = []
    last_login: Optional[str] = None
    created_at: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None

class LoginRequest(BaseModel):
    username: str
    password: str
