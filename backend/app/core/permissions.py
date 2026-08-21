from typing import List, Dict, Any, Optional

ALL_PERMISSIONS: List[Dict[str, str]] = [
    # Devices
    {"id": "devices.view", "name": "View Devices", "category": "Devices", "description": "View device list and device details"},
    {"id": "devices.create", "name": "Create Devices", "category": "Devices", "description": "Manually register new devices"},
    {"id": "devices.edit", "name": "Edit Devices", "category": "Devices", "description": "Edit device administrative metadata"},
    {"id": "devices.delete", "name": "Delete Devices", "category": "Devices", "description": "Decommission or delete devices"},
    {"id": "devices.wake", "name": "Wake Devices", "category": "Devices", "description": "Send Wake-on-LAN packets to devices"},
    {"id": "devices.reboot", "name": "Reboot Devices", "category": "Devices", "description": "Send reboot commands to devices"},
    {"id": "devices.shutdown", "name": "Shutdown Devices", "category": "Devices", "description": "Send graceful shutdown commands"},
    {"id": "devices.force_shutdown", "name": "Force Shutdown", "category": "Devices", "description": "Send forced immediate shutdown commands"},

    # Monitoring
    {"id": "monitoring.view", "name": "View Monitoring", "category": "Monitoring", "description": "View telemetry charts and metrics"},
    {"id": "monitoring.manage", "name": "Manage Monitoring", "category": "Monitoring", "description": "Configure thresholds and collection intervals"},

    # Groups
    {"id": "groups.view", "name": "View Groups", "category": "Groups", "description": "View workstation groups"},
    {"id": "groups.create", "name": "Create Groups", "category": "Groups", "description": "Create new workstation groups"},
    {"id": "groups.edit", "name": "Edit Groups", "category": "Groups", "description": "Modify groups and assignments"},
    {"id": "groups.delete", "name": "Delete Groups", "category": "Groups", "description": "Remove workstation groups"},

    # Schedules
    {"id": "schedules.view", "name": "View Schedules", "category": "Schedules", "description": "View automation schedules"},
    {"id": "schedules.create", "name": "Create Schedules", "category": "Schedules", "description": "Create new automation schedules"},
    {"id": "schedules.edit", "name": "Edit Schedules", "category": "Schedules", "description": "Edit schedule rules and targets"},
    {"id": "schedules.delete", "name": "Delete Schedules", "category": "Schedules", "description": "Delete automation schedules"},

    # Alerts
    {"id": "alerts.view", "name": "View Alerts", "category": "Alerts", "description": "View alert inbox and active alerts"},
    {"id": "alerts.manage", "name": "Manage Alerts", "category": "Alerts", "description": "Acknowledge, resolve, or edit alert policies"},

    # Users
    {"id": "users.view", "name": "View Users", "category": "Users", "description": "View user directory"},
    {"id": "users.create", "name": "Create Users", "category": "Users", "description": "Create new system users"},
    {"id": "users.edit", "name": "Edit Users", "category": "Users", "description": "Update user profiles and roles"},
    {"id": "users.delete", "name": "Delete Users", "category": "Users", "description": "Disable or delete users"},

    # Roles
    {"id": "roles.view", "name": "View Roles", "category": "Roles", "description": "View system and custom roles"},
    {"id": "roles.create", "name": "Create Roles", "category": "Roles", "description": "Create custom roles"},
    {"id": "roles.edit", "name": "Edit Roles", "category": "Roles", "description": "Edit custom roles and permissions"},
    {"id": "roles.delete", "name": "Delete Roles", "category": "Roles", "description": "Delete custom roles"},
    {"id": "roles.manage", "name": "Manage Role Assignments", "category": "Roles", "description": "Assign roles to users and configure scopes"},

    # Credentials
    {"id": "credentials.view", "name": "View Credentials", "category": "Credentials", "description": "View configured execution profiles (no passwords)"},
    {"id": "credentials.create", "name": "Create Credentials", "category": "Credentials", "description": "Add new execution credentials"},
    {"id": "credentials.edit", "name": "Edit Credentials", "category": "Credentials", "description": "Update credentials"},
    {"id": "credentials.delete", "name": "Delete Credentials", "category": "Credentials", "description": "Remove execution profiles"},
    {"id": "credentials.test", "name": "Test Credentials", "category": "Credentials", "description": "Trigger remote credential verification"},

    # Agents
    {"id": "agents.view", "name": "View Agents", "category": "Agents", "description": "View agent versions and downloads"},
    {"id": "agents.create", "name": "Generate Agents", "category": "Agents", "description": "Generate preconfigured agent download bundles"},
    {"id": "agents.download", "name": "Download Agents", "category": "Agents", "description": "Download agent binaries and packages"},
    {"id": "agents.manage", "name": "Manage Agents", "category": "Agents", "description": "Revoke or upgrade agent tokens"},

    # Audit
    {"id": "audit.view", "name": "View Audit Log", "category": "Audit", "description": "View tamper-evident activity history"},

    # Settings
    {"id": "settings.view", "name": "View Settings", "category": "Settings", "description": "View workspace and integration settings"},
    {"id": "settings.manage", "name": "Manage Settings", "category": "Settings", "description": "Modify system preferences and Telegram config"},

    # Permissions
    {"id": "permissions.view", "name": "View Permissions", "category": "Permissions", "description": "View available permission catalog"},
    {"id": "permissions.manage", "name": "Manage Permissions", "category": "Permissions", "description": "Assign granular permissions to roles"},
]

DEFAULT_ROLE_PERMISSIONS = {
    "Super Admin": [p["id"] for p in ALL_PERMISSIONS],
    "Administrator": [
        "devices.view", "devices.create", "devices.edit", "devices.delete",
        "devices.wake", "devices.reboot", "devices.shutdown", "devices.force_shutdown",
        "monitoring.view", "monitoring.manage",
        "groups.view", "groups.create", "groups.edit", "groups.delete",
        "schedules.view", "schedules.create", "schedules.edit", "schedules.delete",
        "alerts.view", "alerts.manage",
        "users.view", "users.create", "users.edit",
        "roles.view", "roles.create", "roles.edit",
        "credentials.view", "credentials.create", "credentials.edit", "credentials.test",
        "agents.view", "agents.create", "agents.download", "agents.manage",
        "audit.view",
        "settings.view", "settings.manage",
        "permissions.view"
    ],
    "Operator": [
        "devices.view", "devices.wake", "devices.reboot", "devices.shutdown",
        "monitoring.view", "groups.view", "schedules.view", "alerts.view", "alerts.manage",
        "credentials.view", "credentials.test", "agents.view", "audit.view"
    ],
    "Viewer": [
        "devices.view", "monitoring.view", "groups.view", "schedules.view", "alerts.view", "audit.view"
    ]
}
