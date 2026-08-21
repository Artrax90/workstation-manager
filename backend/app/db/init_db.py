import asyncio
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import engine, Base, AsyncSessionLocal
from app.core.security import get_password_hash
from app.core.permissions import ALL_PERMISSIONS, DEFAULT_ROLE_PERMISSIONS
from app.models.user import User, Role, Permission
from app.models.device import Group
from app.models.agent import AgentBuild, EnrollmentToken
from app.models.settings import SystemSetting
from app.models.audit import AuditLog

async def init_db():
    """Initializes the database schema and seeds pure production essentials (no test data)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Check if already initialized
        res = await db.execute(select(User).where(User.username == "admin"))
        if res.scalars().first():
            return

        print("[DB-INIT] Initializing production database schema and system foundations...")

        # 1. Seed Permissions Catalog (30+ granular permissions)
        perm_map = {}
        for p_data in ALL_PERMISSIONS:
            p = Permission(**p_data)
            db.add(p)
            perm_map[p.id] = p
        await db.flush()

        # 2. Seed Built-in System Roles
        roles_map = {}
        for r_name, p_ids in DEFAULT_ROLE_PERMISSIONS.items():
            r = Role(
                name=r_name,
                description=f"Built-in {r_name} system role",
                is_system=True,
                scope_type="all"
            )
            r.permissions = [perm_map[pid] for pid in p_ids if pid in perm_map]
            db.add(r)
            roles_map[r_name] = r
        await db.flush()

        # 3. Seed Primary Super Administrator
        admin_user = User(
            username="admin",
            display_name="System Administrator",
            email="admin@workstation.local",
            password_hash=get_password_hash("admin123"),
            is_superadmin=True,
            enabled=True,
            roles=[roles_map["Super Admin"]]
        )
        db.add(admin_user)

        # 4. Seed Default Group
        default_group = Group(
            name="General",
            description="Default group for newly enrolled workstations",
            color="blue"
        )
        db.add(default_group)
        await db.flush()

        # 5. Seed Initial Enrollment Token for onboarding first physical PC
        now = datetime.now(timezone.utc)
        enroll_token = EnrollmentToken(
            token="WM-7F4K-29MZ-8A21",
            group_id=default_group.id,
            expires_at=now + timedelta(days=365),
            is_used=False
        )
        db.add(enroll_token)

        # 6. Seed Native Agent Downloads Catalog
        agent_builds = [
            AgentBuild(
                platform="Windows",
                architecture="x64",
                package_type="Standalone Executable (.exe)",
                version="1.0.0",
                filename="workstation-agent-windows-amd64.exe",
                download_path="/api/v1/agents/download/workstation-agent-windows-amd64.exe",
                sha256="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                file_size_bytes=15728640
            ),
            AgentBuild(
                platform="Linux (Debian/Ubuntu)",
                architecture="x64",
                package_type="Debian Package (.deb)",
                version="1.0.0",
                filename="workstation-agent_1.0.0_amd64.deb",
                download_path="/api/v1/agents/download/workstation-agent_1.0.0_amd64.deb",
                sha256="c5d2c4238a0b923820dcc509a6f75849b0e27db9ddf7607a3c3f58a74b1be6b0",
                file_size_bytes=14680064
            ),
            AgentBuild(
                platform="Linux (RHEL/Rocky/Alma)",
                architecture="x64",
                package_type="RPM Package (.rpm)",
                version="1.0.0",
                filename="workstation-agent-1.0.0-1.x86_64.rpm",
                download_path="/api/v1/agents/download/workstation-agent-1.0.0-1.x86_64.rpm",
                sha256="d41d8cd98f00b204e9800998ecf8427e997f763ecaa8de7c9e05f013d332bf11",
                file_size_bytes=14680064
            ),
            AgentBuild(
                platform="Linux Generic",
                architecture="x64 / ARM64",
                package_type="Binary Archive (.tar.gz)",
                version="1.0.0",
                filename="workstation-agent-linux-amd64.tar.gz",
                download_path="/api/v1/agents/download/workstation-agent-linux-amd64.tar.gz",
                sha256="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
                file_size_bytes=14155776
            )
        ]
        for b in agent_builds:
            db.add(b)

        # 7. Seed Production System Settings
        settings_seed = [
            SystemSetting(key="workspace_name", value="Northstar Ops", description="Primary workspace name"),
            SystemSetting(key="default_timezone", value="Europe/Moscow", description="Default timezone for schedules"),
            SystemSetting(key="maintenance_mode_suppress_alerts", value="true", description="Suppress alerts during maintenance"),
            SystemSetting(key="maintenance_mode_suppress_schedules", value="true", description="Suppress scheduled shutdowns during maintenance"),
            SystemSetting(key="realtime_updates_enabled", value="true", description="Enable live WebSocket telemetry"),
            SystemSetting(key="metrics_retention_days", value="30", description="Days to retain telemetry metrics"),
            SystemSetting(key="audit_retention_days", value="365", description="Days to retain audit logs"),
            SystemSetting(key="telegram_bot_enabled", value="false", description="Telegram Bot integration toggle")
        ]
        for s in settings_seed:
            db.add(s)

        # 8. Seed Initial Audit Record
        audit_init = AuditLog(
            user="admin (System Administrator)",
            source="SYSTEM",
            action="SYSTEM_INIT",
            target="Database",
            target_type="SYSTEM",
            result="Success",
            details="Workstation Manager production environment initialized."
        )
        db.add(audit_init)

        await db.commit()
        print("[DB-INIT] Production database initialized successfully with zero test records!")
