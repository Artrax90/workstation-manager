from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Table, Integer, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import uuid
from app.core.database import Base

def generate_uuid():
    return str(uuid.uuid4())

# Many-to-Many association for Role <-> Permission
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", String(36), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", String(64), ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True)
)

# Many-to-Many association for User <-> Role
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", String(36), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
)

class Permission(Base):
    __tablename__ = "permissions"

    id = Column(String(64), primary_key=True)  # e.g. "devices.view"
    name = Column(String(128), nullable=False)
    category = Column(String(64), nullable=False)
    description = Column(String(256), nullable=True)

class Role(Base):
    __tablename__ = "roles"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(64), unique=True, nullable=False)
    description = Column(String(256), nullable=True)
    is_system = Column(Boolean, default=False)
    scope_type = Column(String(32), default="all")  # "all", "groups", "devices"
    scope_target = Column(Text, nullable=True)     # comma-separated IDs or names if scope_type != "all"
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    permissions = relationship("Permission", secondary=role_permissions, lazy="selectin")
    users = relationship("User", secondary=user_roles, back_populates="roles", lazy="selectin")

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    username = Column(String(64), unique=True, nullable=False, index=True)
    display_name = Column(String(128), nullable=False)
    email = Column(String(128), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    enabled = Column(Boolean, default=True)
    is_superadmin = Column(Boolean, default=False)
    telegram_user_id = Column(String(64), unique=True, nullable=True, index=True)
    telegram_username = Column(String(64), nullable=True)
    last_login = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    roles = relationship("Role", secondary=user_roles, back_populates="users", lazy="selectin")
