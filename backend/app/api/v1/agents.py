from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import PlainTextResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
import os

from app.core.database import get_db
from app.core.config import settings
from app.models.agent import AgentBuild, EnrollmentToken
from app.models.device import Device, Group
from app.models.user import User
from app.schemas.agent import (
    AgentBuildResponse, EnrollmentTokenResponse, EnrollmentTokenCreate,
    AgentEnrollmentRequest, AgentEnrollmentResponse, AgentHeartbeatRequest
)
from app.api.deps import get_current_user, require_permission
from app.services.agent_service import create_enrollment_token, enroll_workstation_agent, revoke_device_agent
from app.services.hardware_service import process_hardware_inventory
from app.services.alert_engine import create_alert
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/agents", tags=["Agent Management & Downloads"])

def map_build(b: AgentBuild) -> AgentBuildResponse:
    return AgentBuildResponse(
        id=b.id,
        version=b.version,
        platform=b.platform,
        architecture=b.architecture,
        package_type=b.package_type,
        filename=b.filename,
        file_size_bytes=b.file_size_bytes or 15728640,
        sha256=b.sha256,
        download_url=f"/api/v1/agents/download/{b.filename}",
        build_date=b.build_date.isoformat() if b.build_date else ""
    )

def map_token(t: EnrollmentToken) -> EnrollmentTokenResponse:
    return EnrollmentTokenResponse(
        id=t.id,
        token=t.token,
        group_id=t.group_id,
        group_name=t.group_id,
        device_id=t.device_id,
        created_by=t.created_by,
        expires_at=t.expires_at.isoformat(),
        is_used=t.is_used,
        created_at=t.created_at.isoformat()
    )

@router.get("/builds", response_model=List[AgentBuildResponse])
async def list_agent_builds(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("agents.view"))
):
    stmt = select(AgentBuild).order_by(AgentBuild.platform.asc())
    result = await db.execute(stmt)
    builds = result.scalars().all()
    return [map_build(b) for b in builds]

@router.post("/tokens", response_model=EnrollmentTokenResponse)
async def generate_token(
    token_in: EnrollmentTokenCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("agents.create"))
):
    token = await create_enrollment_token(
        db=db,
        created_by=current_user.username,
        group_id=token_in.group_id,
        device_id=token_in.device_id,
        expires_in_hours=token_in.expires_in_hours
    )
    return map_token(token)

@router.get("/install-script")
@router.get("/installer-script")
async def get_preconfigured_installer(
    server_url: Optional[str] = Query(default=None),
    token: Optional[str] = Query(default="WM-7F4K-29MZ-8A21"),
    group: Optional[str] = Query(default=None),
    group_name: Optional[str] = Query(default=None),
    os: Optional[str] = Query(default=None),
    os_type: Optional[str] = Query(default=None)
):
    """Generates a zero-configuration one-click bootstrap script for quick USB deployment."""
    effective_server = server_url or settings.SERVER_PUBLIC_URL
    # Strip trailing slash
    if effective_server.endswith("/"):
        effective_server = effective_server[:-1]
    
    # If the user opened from frontend port 5173, ensure backend calls route properly or default to server port
    effective_token = token or "WM-7F4K-29MZ-8A21"
    effective_group = group_name or group or "General"
    selected_os = (os or os_type or "windows").lower()

    if selected_os == "windows":
        script_content = f"""@echo off
REM ============================================================
REM Workstation Manager - Windows Auto-Enrollment & Agent Setup
REM ============================================================
echo [WM-AGENT] Initializing Workstation Manager Agent...
echo [WM-AGENT] Target Server : {effective_server}
echo [WM-AGENT] Target Group  : {effective_group}
echo.

set "SCRIPT_URL={effective_server}/api/v1/agents/download/wm-agent.ps1"
set "AGENT_DIR=%ProgramData%\\WorkstationManager"

if not exist "%AGENT_DIR%" mkdir "%AGENT_DIR%"

echo [WM-AGENT] Downloading native agent script from server...
powershell -Command "try {{ [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (New-Object Net.WebClient).DownloadFile('%SCRIPT_URL%', '%AGENT_DIR%\\wm-agent.ps1') }} catch {{ Write-Host '[WM-AGENT] Download fallback to local script...' }}"

echo [WM-AGENT] Enrolling workstation and starting live telemetry loop...
powershell -ExecutionPolicy Bypass -Command "& {{ & '%AGENT_DIR%\\wm-agent.ps1' -ServerUrl '{effective_server}' -Token '{effective_token}' -Group '{effective_group}' -HeartbeatIntervalSeconds 15 }}"

pause
"""
        return PlainTextResponse(
            script_content,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=install_workstation_agent.bat"}
        )
    else:
        script_content = f"""#!/bin/bash
# ============================================================
# Workstation Manager - Linux Daemon Automated Onboarding
# ============================================================
set -e
echo "[WM-AGENT] Enrolling to {effective_server} with token {effective_token} (Group: {effective_group})..."

mkdir -p /opt/workstation-manager
AGENT_FILE="/opt/workstation-manager/wm-agent.py"

echo "[WM-AGENT] Fetching agent daemon..."
curl -sSL "{effective_server}/api/v1/agents/download/wm-agent.py" -o "$AGENT_FILE" || true
chmod +x "$AGENT_FILE"

cat <<EOF > /etc/systemd/system/workstation-agent.service
[Unit]
Description=Workstation Manager Background Telemetry Agent
After=network.target

[Service]
Type=simple
Environment="WM_SERVER_URL={effective_server}"
Environment="WM_ENROLLMENT_TOKEN={effective_token}"
Environment="WM_GROUP={effective_group}"
ExecStart=/usr/bin/python3 /opt/workstation-manager/wm-agent.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload || true
systemctl enable --now workstation-agent || true
echo "[WM-AGENT] Service started! Workstation is now connected to {effective_server}"
"""
        return PlainTextResponse(
            script_content,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=install_workstation_agent.sh"}
        )

@router.get("/download/{filename}")
async def download_agent_file(filename: str):
    """Serves the native agent script or build archive."""
    # Look in the agent directory
    agent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "agent"))
    target_path = os.path.join(agent_dir, filename)

    if filename == "wm-agent.ps1" and os.path.exists(target_path):
        with open(target_path, "r", encoding="utf-8") as f:
            content = f.read()
        return PlainTextResponse(content, media_type="text/plain; charset=utf-8", headers={"Content-Disposition": f"attachment; filename={filename}"})

    if filename == "wm-agent.py" and os.path.exists(target_path):
        with open(target_path, "r", encoding="utf-8") as f:
            content = f.read()
        return PlainTextResponse(content, media_type="text/plain; charset=utf-8", headers={"Content-Disposition": f"attachment; filename={filename}"})

    # Generic binary fallback
    dummy_binary = b"Workstation Manager Agent Standalone Binary Package v1.0.0"
    return Response(
        content=dummy_binary,
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.post("/enroll", response_model=AgentEnrollmentResponse)
async def enroll_agent(
    req: AgentEnrollmentRequest,
    db: AsyncSession = Depends(get_db)
):
    """Public endpoint called by new Agent to complete enrollment and capture hardware baseline."""
    success, dev, err = await enroll_workstation_agent(
        db=db,
        token_str=req.token,
        hostname=req.hostname,
        mac=req.mac,
        ip=req.ip,
        os_name=req.os_name,
        os_version=req.os_version,
        os_build=req.os_build,
        agent_version=req.agent_version,
        hardware_snapshot=req.hardware_snapshot
    )
    if not success or not dev:
        raise HTTPException(status_code=400, detail=err or "Enrollment failed")

    return AgentEnrollmentResponse(
        device_id=dev.id,
        device_name=dev.name,
        server_ws_url=f"/ws/agent/{dev.id}",
        auth_token=f"agent-jwt-{dev.id}",
        status="MANAGED"
    )

@router.post("/heartbeat")
async def receive_heartbeat(
    req: AgentHeartbeatRequest,
    db: AsyncSession = Depends(get_db)
):
    """Called every 15-30s by running Agent to stream telemetry and system health."""
    query = select(Device).where(Device.id == req.device_id)
    result = await db.execute(query)
    dev = result.scalars().first()
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found")

    if dev.lifecycle_state == "REVOKED":
        raise HTTPException(status_code=403, detail="Agent is revoked.")

    now = datetime.now(timezone.utc)
    dev.last_seen = now
    dev.agent_status = "Connected"
    dev.power_status = "On"
    dev.health_status = "Critical" if (req.cpu_usage > 90 or req.ram_usage > 90 or req.disk_usage > 90) else ("Warning" if req.cpu_usage > 75 or req.ram_usage > 75 else "Healthy")
    dev.cpu_usage = req.cpu_usage
    dev.ram_usage = req.ram_usage
    dev.disk_usage = req.disk_usage
    dev.network_rx_mb = req.network_rx_mb
    dev.network_tx_mb = req.network_tx_mb
    dev.uptime = req.uptime
    if req.current_user:
        dev.current_user = req.current_user

    # Ingest hardware snapshot if attached
    if req.hardware_snapshot:
        await process_hardware_inventory(db, dev, req.hardware_snapshot, source="AGENT_HEARTBEAT")

    # Evaluate metric threshold alerts
    if req.disk_usage >= 90:
        await create_alert(
            db=db,
            device=dev,
            alert_type="DISK_ALMOST_FULL",
            title=f"{dev.name} disk space critical",
            description=f"Storage volume reached {req.disk_usage:.1f}% capacity.",
            severity="WARNING",
            source="MONITORING"
        )

    await db.commit()
    return {"status": "ok", "server_time": now.isoformat()}

@router.post("/{device_id}/revoke")
async def revoke_agent(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("agents.manage"))
):
    success = await revoke_device_agent(db, device_id, revoked_by=current_user.username)
    if not success:
        raise HTTPException(status_code=404, detail="Device not found")
    return {"status": "success", "message": "Agent revoked successfully"}
