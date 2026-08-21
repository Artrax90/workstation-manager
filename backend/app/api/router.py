from fastapi import APIRouter
from app.api.v1 import (
    auth, devices, groups, power, hardware,
    monitoring, schedules, commands, bulk_operations,
    alerts, users, roles, credentials, agents, audit, settings, websocket
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(devices.router)
api_router.include_router(groups.router)
api_router.include_router(power.router)
api_router.include_router(hardware.router)
api_router.include_router(monitoring.router)
api_router.include_router(schedules.router)
api_router.include_router(commands.router)
api_router.include_router(bulk_operations.router)
api_router.include_router(alerts.router)
api_router.include_router(users.router)
api_router.include_router(roles.router)
api_router.include_router(credentials.router)
api_router.include_router(agents.router)
api_router.include_router(audit.router)
api_router.include_router(settings.router)
