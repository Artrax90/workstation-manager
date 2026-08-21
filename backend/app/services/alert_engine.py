from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
import logging

from app.models.device import Device
from app.models.alert import Alert
from app.services.audit_service import record_audit_log

logger = logging.getLogger(__name__)

# Map alert types to general categories for custom rule resolution
ALERT_CATEGORY_MAP = {
    # Hardware
    "HARDWARE_CHANGE_RAM": "hardware.ram",
    "HARDWARE_CHANGE_CPU": "hardware.cpu",
    "HARDWARE_CHANGE_GPU": "hardware.gpu",
    "HARDWARE_CHANGE_DISK": "hardware.disk",
    "HARDWARE_CHANGE_MOTHERBOARD": "hardware.motherboard",
    "HARDWARE_CHANGE_BIOS": "hardware.bios",
    "HARDWARE_CHANGE_NETWORK": "hardware.network",
    "HARDWARE_CHANGE_MONITOR": "hardware.monitor",
    # Availability
    "AVAILABILITY_OFFLINE": "availability.offline",
    "AGENT_OFFLINE": "availability.agent_offline",
    "FAILED_WOL": "availability.failed_wol",
    "FAILED_STARTUP": "availability.failed_startup",
    "FAILED_SHUTDOWN": "availability.failed_shutdown",
    "UNEXPECTED_REBOOT": "availability.unexpected_reboot",
    # Monitoring
    "HIGH_CPU": "monitoring.high_cpu",
    "HIGH_RAM": "monitoring.high_ram",
    "DISK_ALMOST_FULL": "monitoring.disk_full",
    # Agent
    "AGENT_OUTDATED": "agent.outdated",
    "AGENT_ERROR": "agent.error",
}

def is_alert_allowed_by_policy(device: Device, alert_type: str, severity: str) -> bool:
    """Verifies whether an alert should be raised according to the device's individual Alert Policy."""
    # If device is in maintenance mode, non-critical alerts can be suppressed
    if device.maintenance and severity != "CRITICAL":
        return False

    policy_type = (device.alert_policy_type or "FULL").upper()
    
    if policy_type == "FULL":
        return True
    
    if policy_type == "HARDWARE":
        return alert_type.startswith("HARDWARE_CHANGE_")
        
    if policy_type == "CUSTOM":
        custom_rules = device.custom_alert_rules or {}
        cat_key = ALERT_CATEGORY_MAP.get(alert_type, "")
        if cat_key in custom_rules:
            return bool(custom_rules[cat_key])
        # Fallback to direct alert_type check
        return bool(custom_rules.get(alert_type, False))
        
    return True

async def create_alert(
    db: AsyncSession,
    device: Device,
    alert_type: str,
    title: str,
    description: str,
    severity: str = "WARNING", # INFO, WARNING, CRITICAL
    source: str = "SYSTEM",
    details: Optional[Dict[str, Any]] = None
) -> Optional[Alert]:
    """Evaluates policy and creates an Alert if permitted, dispatching to WebSocket and Telegram."""
    if not is_alert_allowed_by_policy(device, alert_type, severity):
        logger.info(f"Alert '{alert_type}' on '{device.name}' suppressed by alert policy ({device.alert_policy_type}).")
        return None

    # Check if identical open alert already exists
    query = select(Alert).where(
        Alert.device_id == device.id,
        Alert.alert_type == alert_type,
        Alert.state == "Open"
    )
    result = await db.execute(query)
    existing = result.scalars().first()
    if existing:
        # Update existing open alert timestamp and description
        existing.description = description
        existing.details = details or {}
        existing.created_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(existing)
        return existing

    new_alert = Alert(
        device_id=device.id,
        device_name=device.name,
        group_name=device.group.name if device.group else "Unassigned",
        alert_type=alert_type,
        severity=severity,
        state="Open",
        title=title,
        description=description,
        source=source,
        details=details or {},
        created_at=datetime.now(timezone.utc)
    )
    db.add(new_alert)
    await db.commit()
    await db.refresh(new_alert)

    # Log to audit trail
    await record_audit_log(
        db=db,
        action="ALERT_CREATED",
        target=device.name,
        target_type="ALERT",
        user="SYSTEM",
        source=source,
        result="Success",
        details=f"[{severity}] {title}: {description}",
        metadata={"alert_id": new_alert.id, "alert_type": alert_type, "severity": severity}
    )

    # Note: WebSocket & Telegram dispatch will hook into event listener / broadcast helper
    return new_alert
