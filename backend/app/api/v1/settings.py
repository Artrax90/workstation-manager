from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.config import settings
from app.models.settings import SystemSetting
from app.models.user import User
from app.schemas.settings import SystemSettingsResponse, SystemSettingsUpdate
from app.api.deps import get_current_user, require_permission
from app.services.telegram_service import telegram_service
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/settings", tags=["System Settings"])

@router.get("", response_model=SystemSettingsResponse)
async def get_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings.view"))
):
    stmt = select(SystemSetting)
    result = await db.execute(stmt)
    db_settings = {s.key: s.value for s in result.scalars().all()}

    return SystemSettingsResponse(
        workspace_name=db_settings.get("workspace_name", "Northstar Ops"),
        default_timezone=db_settings.get("default_timezone", "Europe/Berlin"),
        maintenance_mode_suppress_alerts=db_settings.get("maintenance_mode_suppress_alerts", "true").lower() == "true",
        maintenance_mode_suppress_schedules=db_settings.get("maintenance_mode_suppress_schedules", "true").lower() == "true",
        realtime_updates_enabled=db_settings.get("realtime_updates_enabled", "true").lower() == "true",
        metrics_retention_days=int(db_settings.get("metrics_retention_days", "30")),
        audit_retention_days=int(db_settings.get("audit_retention_days", "365")),
        telegram_bot_token=db_settings.get("telegram_bot_token", settings.TELEGRAM_BOT_TOKEN),
        telegram_bot_enabled=db_settings.get("telegram_bot_enabled", "false").lower() == "true",
        telegram_bot_username=db_settings.get("telegram_bot_username", "@WorkstationManagerBot")
    )

@router.put("", response_model=SystemSettingsResponse)
async def update_settings(
    s_in: SystemSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("settings.manage"))
):
    async def set_key(k: str, v: str):
        q = select(SystemSetting).where(SystemSetting.key == k)
        res = await db.execute(q)
        item = res.scalars().first()
        if item:
            item.value = v
        else:
            db.add(SystemSetting(key=k, value=v))

    if s_in.workspace_name is not None: await set_key("workspace_name", s_in.workspace_name)
    if s_in.default_timezone is not None: await set_key("default_timezone", s_in.default_timezone)
    if s_in.maintenance_mode_suppress_alerts is not None: await set_key("maintenance_mode_suppress_alerts", str(s_in.maintenance_mode_suppress_alerts).lower())
    if s_in.maintenance_mode_suppress_schedules is not None: await set_key("maintenance_mode_suppress_schedules", str(s_in.maintenance_mode_suppress_schedules).lower())
    if s_in.realtime_updates_enabled is not None: await set_key("realtime_updates_enabled", str(s_in.realtime_updates_enabled).lower())
    if s_in.metrics_retention_days is not None: await set_key("metrics_retention_days", str(s_in.metrics_retention_days))
    if s_in.audit_retention_days is not None: await set_key("audit_retention_days", str(s_in.audit_retention_days))
    if s_in.telegram_bot_token is not None: await set_key("telegram_bot_token", s_in.telegram_bot_token)
    if s_in.telegram_bot_enabled is not None: await set_key("telegram_bot_enabled", str(s_in.telegram_bot_enabled).lower())

    await db.commit()

    await record_audit_log(
        db=db,
        action="SETTINGS_UPDATED",
        target="SYSTEM",
        target_type="SYSTEM",
        user=current_user.username,
        source="WEB",
        result="Success",
        details="System settings updated."
    )

    return await get_settings(db=db, current_user=current_user)

@router.post("/telegram/test")
async def test_telegram_integration(
    chat_id: str,
    current_user: User = Depends(require_permission("settings.manage"))
):
    sent = await telegram_service.send_message(
        chat_id=chat_id,
        text="🤖 <b>Workstation Manager</b>: Telegram integration test message received successfully!"
    )
    if not sent:
        raise HTTPException(status_code=400, detail="Failed to send test message. Check bot token and chat ID.")
    return {"status": "success", "message": "Test message dispatched to Telegram."}
