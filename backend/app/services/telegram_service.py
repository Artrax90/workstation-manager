import httpx
import logging
from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.models.user import User
from app.models.device import Device, Group
from app.models.alert import Alert
from app.services.audit_service import record_audit_log
from app.services.wol_service import send_wol_packet

logger = logging.getLogger(__name__)

class TelegramBotService:
    def __init__(self, token: Optional[str] = None):
        self.token = token or settings.TELEGRAM_BOT_TOKEN
        self.base_url = f"https://api.telegram.org/bot{self.token}" if self.token else ""

    @property
    def is_enabled(self) -> bool:
        return bool(self.token)

    async def send_message(self, chat_id: str, text: str, reply_markup: Optional[Dict[str, Any]] = None) -> bool:
        """Sends a markdown-formatted message to a Telegram chat."""
        if not self.is_enabled:
            return False
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                payload = {
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": "HTML"
                }
                if reply_markup:
                    payload["reply_markup"] = reply_markup
                resp = await client.post(f"{self.base_url}/sendMessage", json=payload)
                return resp.status_code == 200
        except Exception as e:
            logger.error(f"Failed to send Telegram message to {chat_id}: {str(e)}")
            return False

    async def broadcast_alert(self, db: AsyncSession, alert: Alert):
        """Broadcasts critical alert to all linked administrative Telegram users."""
        if not self.is_enabled:
            return

        icon = "🔴" if alert.severity == "CRITICAL" else ("🟠" if alert.severity == "WARNING" else "🔵")
        text = (
            f"{icon} <b>{alert.severity} ALERT: {alert.title}</b>\n\n"
            f"<b>Device:</b> {alert.device_name or 'System'}\n"
            f"<b>Group:</b> {alert.group_name or 'Unassigned'}\n"
            f"<b>Details:</b> {alert.description}\n"
            f"<b>Time:</b> {alert.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')}"
        )

        # Query all users with Telegram ID and alert view permission
        query = select(User).where(User.telegram_user_id.isnot(None), User.enabled == True)
        result = await db.execute(query)
        users = result.scalars().all()

        for u in users:
            # Check user permissions & scope
            has_perm = u.is_superadmin or any(
                "alerts.view" in [p.id for p in r.permissions] for r in u.roles
            )
            if has_perm and u.telegram_user_id:
                await self.send_message(u.telegram_user_id, text)

    async def handle_user_command(
        self,
        db: AsyncSession,
        telegram_user_id: str,
        command_text: str,
        callback_data: Optional[str] = None
    ) -> Dict[str, Any]:
        """Validates user identity, checks RBAC permissions and scope, executes action, and logs to Audit."""
        # 1. Look up user by Telegram ID
        query = select(User).where(User.telegram_user_id == str(telegram_user_id))
        result = await db.execute(query)
        user = result.scalars().first()

        if not user or not user.enabled:
            return {
                "text": "⛔ <b>Access Denied</b>\nYour Telegram account is not linked to an active Workstation Manager user.\nPlease contact your administrator.",
                "reply_markup": None
            }

        # 2. Extract allowed permissions and scope
        permissions = set()
        if user.is_superadmin:
            permissions = {"*"}
        else:
            for r in user.roles:
                for p in r.permissions:
                    permissions.add(p.id)

        scope_type = "all"
        scope_targets = []
        if not user.is_superadmin and user.roles:
            # Aggregate strictest or widest scope from roles
            for r in user.roles:
                if r.scope_type == "all":
                    scope_type = "all"
                    break
                elif r.scope_type in ["groups", "devices"]:
                    scope_type = r.scope_type
                    if r.scope_target:
                        scope_targets.extend([t.strip() for t in r.scope_target.split(",")])

        # 3. Handle commands
        cmd = command_text.strip().lower()
        
        if cmd.startswith("/start") or cmd == "menu":
            keyboard = {
                "inline_keyboard": [
                    [{"text": "🖥️ Workstation Fleet", "callback_data": "list_devices"}],
                    [{"text": "🔔 Active Alerts", "callback_data": "list_alerts"}],
                    [{"text": "⚡ Wake All (Scope)", "callback_data": "confirm_wake_all"},
                     {"text": "⏻ Shutdown All", "callback_data": "confirm_shutdown_all"}]
                ]
            }
            return {
                "text": f"👋 <b>Welcome, {user.display_name}!</b>\nRole: <i>{user.roles[0].name if user.roles else 'Custom'}</i>\nScope: <code>{scope_type.upper()}</code>\nSelect an action below:",
                "reply_markup": keyboard
            }

        if cmd.startswith("/devices") or callback_data == "list_devices":
            dev_query = select(Device).where(Device.lifecycle_state == "MANAGED")
            if scope_type == "groups" and scope_targets:
                dev_query = dev_query.join(Device.group).where(Group.name.in_(scope_targets))
            elif scope_type == "devices" and scope_targets:
                dev_query = dev_query.where(Device.name.in_(scope_targets))

            dev_res = await db.execute(dev_query)
            devices = list(dev_res.scalars().all())

            if not devices:
                return {"text": "No workstations found in your assigned scope.", "reply_markup": None}

            buttons = []
            for d in devices[:10]: # Up to 10 inline buttons
                icon = "🟢" if d.power_status == "On" else "🔴"
                buttons.append([{"text": f"{icon} {d.name} ({d.power_status})", "callback_data": f"dev_{d.id}"}])

            return {
                "text": f"🖥️ <b>Workstations in Scope ({len(devices)} total):</b>",
                "reply_markup": {"inline_keyboard": buttons}
            }

        # Device action trigger via callback data: dev_<id>
        if callback_data and callback_data.startswith("dev_"):
            dev_id = callback_data.replace("dev_", "")
            d_query = select(Device).where(Device.id == dev_id)
            d_res = await db.execute(d_query)
            dev = d_res.scalars().first()

            if not dev:
                return {"text": "Device not found.", "reply_markup": None}

            status_icon = "🟢" if dev.power_status == "On" else "🔴"
            text = (
                f"{status_icon} <b>{dev.name}</b>\n"
                f"<b>Hostname:</b> <code>{dev.hostname}</code>\n"
                f"<b>IP:</b> <code>{dev.ip}</code>\n"
                f"<b>Status:</b> {dev.power_status} | Agent: {dev.agent_status}\n"
                f"<b>CPU:</b> {dev.cpu_usage}% | <b>RAM:</b> {dev.ram_usage}%\n"
                f"<b>User:</b> {dev.current_user}"
            )
            keyboard = {
                "inline_keyboard": [
                    [
                        {"text": "⚡ Wake", "callback_data": f"act_wake_{dev.id}"},
                        {"text": "🔄 Reboot", "callback_data": f"act_reboot_{dev.id}"},
                        {"text": "⏻ Shutdown", "callback_data": f"act_shutdown_{dev.id}"}
                    ],
                    [{"text": "« Back to List", "callback_data": "list_devices"}]
                ]
            }
            return {"text": text, "reply_markup": keyboard}

        # Action execution
        if callback_data and callback_data.startswith("act_"):
            parts = callback_data.split("_")
            action = parts[1].upper()
            dev_id = parts[2]

            # Check permission
            required_perm = f"devices.{action.lower()}"
            if not user.is_superadmin and required_perm not in permissions:
                return {
                    "text": f"⛔ <b>Permission Denied</b>\nYou lack the <code>{required_perm}</code> permission.",
                    "reply_markup": None
                }

            d_query = select(Device).where(Device.id == dev_id)
            d_res = await db.execute(d_query)
            dev = d_res.scalars().first()

            if not dev:
                return {"text": "Device not found.", "reply_markup": None}

            if action == "WAKE":
                send_wol_packet(dev.mac)
                dev.power_status = "Booting"
            elif action == "SHUTDOWN":
                dev.power_status = "Shutting down"
            elif action == "REBOOT":
                dev.power_status = "On"

            await db.commit()

            # Record audit
            await record_audit_log(
                db=db,
                action=action,
                target=dev.name,
                target_type="DEVICE",
                user=user.username,
                source="TELEGRAM",
                result="Success",
                details=f"Command '{action}' initiated via Telegram Bot."
            )

            return {
                "text": f"✅ <b>Command {action} sent to {dev.name}!</b>",
                "reply_markup": {"inline_keyboard": [[{"text": "« Back to Device", "callback_data": f"dev_{dev.id}"}]]}
            }

        return {
            "text": "Unknown command. Type /start for the control menu.",
            "reply_markup": None
        }

telegram_service = TelegramBotService()
