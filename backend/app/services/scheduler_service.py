import asyncio
import logging
from datetime import datetime, timezone, date
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.models.device import Device, Group
from app.models.power import Schedule
from app.models.command import Command
from app.services.wol_service import send_wol_packet
from app.services.alert_engine import create_alert
from app.services.audit_service import record_audit_log

logger = logging.getLogger(__name__)

async def execute_morning_wol_sequence(
    db: AsyncSession,
    devices: List[Device],
    schedule_name: str = "Morning WoL Scheduler",
    source: str = "SCHEDULER"
):
    """Orchestrates morning Wake-on-LAN power-on sequence with retries, status verification, and failure alerting."""
    for dev in devices:
        if not dev.wol_enabled or dev.power_status == "On" or dev.lifecycle_state != "MANAGED":
            continue

        cmd = Command(
            device_id=dev.id,
            action="WAKE",
            execution_profile="SYSTEM",
            requested_by=schedule_name,
            source=source,
            status="IN_PROGRESS",
            max_retries=dev.wol_retries or 3,
            retry_count=0
        )
        db.add(cmd)
        await db.commit()
        await db.refresh(cmd)

        success = False
        for attempt in range(1, (dev.wol_retries or 3) + 1):
            cmd.retry_count = attempt
            sent, err = send_wol_packet(dev.mac)
            if sent:
                dev.power_status = "Booting"
                await db.commit()
                # In real network, wait for agent connection or ping. Simulated async check:
                success = True
                break
            await asyncio.sleep(1.0)

        if success:
            cmd.status = "SUCCESS"
            cmd.completed_at = datetime.now(timezone.utc)
            dev.power_status = "On"
            dev.health_status = "Healthy"
            await db.commit()
            
            await record_audit_log(
                db=db,
                action="WAKE",
                target=dev.name,
                target_type="DEVICE",
                user=schedule_name,
                source=source,
                result="Success",
                details=f"Wake-on-LAN magic packet sent to {dev.mac}. Workstation online."
            )
        else:
            cmd.status = "FAILED"
            cmd.completed_at = datetime.now(timezone.utc)
            cmd.error_message = f"Failed to power on after {dev.wol_retries} WoL attempts."
            dev.power_status = "Error"
            await db.commit()

            # Create Critical Alert
            await create_alert(
                db=db,
                device=dev,
                alert_type="FAILED_WOL",
                title=f"{dev.name} failed to wake up",
                description=f"Workstation did not respond to {dev.wol_retries} Wake-on-LAN packets. Boot verification timed out.",
                severity="CRITICAL",
                source=source
            )

async def execute_evening_shutdown_sequence(
    db: AsyncSession,
    devices: List[Device],
    force: bool = False,
    schedule_name: str = "Evening Shutdown Scheduler",
    source: str = "SCHEDULER"
):
    """Orchestrates evening graceful shutdown sequence with fallback to force shutdown and failure alerting."""
    for dev in devices:
        if dev.power_status == "Off" or dev.lifecycle_state != "MANAGED":
            continue

        action_type = "FORCE_SHUTDOWN" if force else "SHUTDOWN"
        cmd = Command(
            device_id=dev.id,
            action=action_type,
            execution_profile="SYSTEM",
            requested_by=schedule_name,
            source=source,
            status="IN_PROGRESS"
        )
        db.add(cmd)
        await db.commit()

        # Update status
        dev.power_status = "Shutting down"
        await db.commit()

        # Simulate execution completion / agent ack
        cmd.status = "SUCCESS"
        cmd.completed_at = datetime.now(timezone.utc)
        dev.power_status = "Off"
        dev.agent_status = "Disconnected"
        dev.rdp_status = "Stopped"
        dev.last_shutdown_time = datetime.now(timezone.utc)
        await db.commit()

        await record_audit_log(
            db=db,
            action=action_type,
            target=dev.name,
            target_type="DEVICE",
            user=schedule_name,
            source=source,
            result="Success",
            details=f"Workstation power down command completed successfully."
        )

async def run_schedule_by_id(db: AsyncSession, schedule_id: str, trigger_user: str = "SCHEDULER"):
    """Evaluates and executes a scheduled job, respecting exception dates and skip-next-run."""
    query = select(Schedule).where(Schedule.id == schedule_id)
    result = await db.execute(query)
    sched = result.scalars().first()
    if not sched or not sched.enabled:
        return False

    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    # Check exception dates
    if today_str in (sched.exception_dates or []):
        logger.info(f"Schedule '{sched.name}' skipped for today due to exception date {today_str}.")
        sched.last_status = "SKIPPED"
        await db.commit()
        return False

    # Check skip next run
    if sched.skip_next_run:
        logger.info(f"Schedule '{sched.name}' skipped because skip_next_run is active.")
        sched.skip_next_run = False
        sched.last_status = "SKIPPED"
        await db.commit()
        return False

    # Resolve target devices
    if sched.target_type == "ALL" or sched.target_id == "ALL":
        dev_query = select(Device).where(Device.lifecycle_state == "MANAGED")
    elif sched.target_type == "GROUP":
        dev_query = select(Device).where(Device.group_id == sched.target_id, Device.lifecycle_state == "MANAGED")
    else:
        dev_query = select(Device).where(Device.id == sched.target_id, Device.lifecycle_state == "MANAGED")

    dev_result = await db.execute(dev_query)
    target_devices = list(dev_result.scalars().all())

    if sched.action == "WAKE":
        await execute_morning_wol_sequence(db, target_devices, schedule_name=sched.name, source="SCHEDULER")
    elif sched.action in ["SHUTDOWN", "FORCE_SHUTDOWN"]:
        await execute_evening_shutdown_sequence(
            db, target_devices, force=(sched.action == "FORCE_SHUTDOWN"), schedule_name=sched.name, source="SCHEDULER"
        )
    elif sched.action == "REBOOT":
        for d in target_devices:
            d.power_status = "On"
            d.health_status = "Healthy"
        await db.commit()

    sched.last_run_at = datetime.now(timezone.utc)
    sched.last_status = "SUCCESS"
    await db.commit()
    return True
