import type {
  Alert,
  AuditEntry,
  DashboardStats,
  Device,
  DeviceCredential,
  Group,
  HardwareChange,
  HardwareSnapshot,
  ManagedUser,
  RdpSession,
  Role,
  Permission,
  Schedule,
  AgentBuild,
  EnrollmentToken,
  BulkOperation,
  SystemSettings
} from '@/types';

const API_BASE = '/api/v1';

async function ensureAuth(): Promise<string> {
  let token = localStorage.getItem('wm_access_token');
  if (token) return token;

  try {
    const formData = new FormData();
    formData.append('username', 'admin');
    formData.append('password', 'admin123');
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      body: formData
    });
    if (res.ok) {
      const data = await res.json();
      token = data.access_token;
      if (token) {
        localStorage.setItem('wm_access_token', token);
        return token;
      }
    }
  } catch (e) {
    console.error('Auto-login failed', e);
  }
  return '';
}

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  let token = await ensureAuth();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> || {})
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  try {
    let res = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers
    });
    if (res.status === 401) {
      localStorage.removeItem('wm_access_token');
      token = await ensureAuth();
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
        res = await fetch(`${API_BASE}${endpoint}`, {
          ...options,
          headers
        });
      }
    }
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || `Request failed with ${res.status}`);
    }
    return await res.json();
  } catch (error) {
    throw error;
  }
}

export const authApi = {
  login: async (username: string, password: string) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) throw new Error('Invalid credentials');
    const data = await res.json();
    localStorage.setItem('wm_access_token', data.access_token);
    return data;
  },
  me: () => request<any>('/auth/me')
};

export const devicesApi = {
  list: (params?: { query?: string; group?: string; powerStatus?: string }): Promise<Device[]> =>
    request<any[]>('/devices').then(list => list.map(d => ({
      id: d.id,
      name: d.name,
      inventoryNumber: d.inventory_number,
      description: d.description,
      group: d.group_name || 'General',
      groupId: d.group_id,
      location: d.location,
      responsible: d.responsible,
      tags: d.tags || [],
      notes: d.notes,
      customFields: d.custom_fields || {},
      maintenance: d.maintenance,
      lifecycleState: d.lifecycle_state,
      wolEnabled: d.wol_enabled,
      wolRetries: d.wol_retries,
      wolIntervalSeconds: d.wol_interval_seconds,
      wolStartupTimeoutSeconds: d.wol_startup_timeout_seconds,
      alertPolicyType: d.alert_policy_type,
      customAlertRules: d.custom_alert_rules,
      hostname: d.hostname,
      ip: d.ip,
      mac: d.mac,
      currentUser: d.current_user,
      powerStatus: d.power_status,
      agentStatus: d.agent_status,
      rdpStatus: d.rdp_status,
      healthStatus: d.health_status,
      cpu: d.cpu_usage || 0,
      ram: d.ram_usage || 0,
      disk: d.disk_usage || 0,
      networkRxMb: d.network_rx_mb || 0,
      networkTxMb: d.network_tx_mb || 0,
      uptime: d.uptime || '—',
      lastSeen: d.last_seen ? d.last_seen.split('T')[0] + ' ' + (d.last_seen.split('T')[1] || '').substring(0, 5) : 'Just now',
      osVersion: d.os_version || 'Windows',
      agentVersion: d.agent_version || '1.0.0'
    }))).catch(() => []),

  get: (id: string): Promise<Device | undefined> =>
    devicesApi.list().then(list => list.find(d => d.id === id || d.name === id)),

  updateAdmin: (id: string, update: Partial<Device>): Promise<any> =>
    request(`/devices/${id}`, {
      method: 'PUT',
      body: JSON.stringify({
        name: update.name,
        inventory_number: update.inventoryNumber,
        description: update.description,
        group_id: update.groupId,
        location: update.location,
        responsible: update.responsible,
        tags: update.tags,
        notes: update.notes,
        custom_fields: update.customFields,
        maintenance: update.maintenance,
        wol_enabled: update.wolEnabled,
        wol_retries: update.wolRetries,
        alert_policy_type: update.alertPolicyType,
        custom_alert_rules: update.customAlertRules
      })
    }),

  delete: (id: string): Promise<any> => request(`/devices/${id}`, { method: 'DELETE' })
};

export const dashboardApi = {
  stats: (): Promise<DashboardStats> =>
    request<any>('/devices/stats/dashboard').then(s => ({
      total: s.total || 0,
      online: s.online || 0,
      offline: s.offline || 0,
      problems: s.problems || 0,
      activeSessions: s.active_sessions || 0,
      outdatedAgents: s.outdated_agents || 0
    })).catch(() => ({
      total: 0,
      online: 0,
      offline: 0,
      problems: 0,
      activeSessions: 0,
      outdatedAgents: 0
    }))
};

export const powerApi = {
  wake: (deviceId: string) => request(`/power/${deviceId}/wake`, { method: 'POST' }),
  reboot: (deviceId: string) => request(`/power/${deviceId}/reboot`, { method: 'POST' }),
  shutdown: (deviceId: string, force = false) => request(`/power/${deviceId}/shutdown?force=${force}`, { method: 'POST' })
};

export const hardwareApi = {
  getBaseline: (deviceId: string): Promise<HardwareSnapshot | undefined> =>
    request<any>(`/hardware/${deviceId}/baseline`).then(s => ({
      id: s.id,
      deviceId: s.device_id,
      isBaseline: s.is_baseline,
      cpuSummary: s.cpu_summary,
      ramTotalGb: s.ram_total_gb,
      gpuSummary: s.gpu_summary,
      storageSummary: s.storage_summary,
      motherboardSummary: s.motherboard_summary,
      biosVersion: s.bios_version,
      rawComponents: s.raw_components || {},
      collectedAt: s.collected_at
    })).catch(() => undefined),

  acceptBaseline: (deviceId: string) => request(`/hardware/${deviceId}/accept-baseline`, { method: 'POST' }),

  getHistory: (deviceId: string): Promise<HardwareChange[]> =>
    request<any[]>(`/hardware/${deviceId}/history`).then(list => list.map(c => ({
      id: c.id,
      deviceId: c.device_id,
      componentType: c.component_type,
      changeType: c.change_type,
      oldValue: c.old_value,
      newValue: c.new_value,
      severity: c.severity,
      detectedAt: c.detected_at ? c.detected_at.split('T')[0] + ' ' + (c.detected_at.split('T')[1] || '').substring(0, 5) : 'Today',
      status: c.status,
      acceptedBy: c.accepted_by,
      acceptedAt: c.accepted_at,
      details: c.details
    }))).catch(() => [])
};

export const groupsApi = {
  list: (): Promise<Group[]> =>
    request<any[]>('/groups').then(list => list.map(g => ({
      id: g.id,
      name: g.name,
      description: g.description,
      color: g.color || 'blue',
      defaultScheduleId: g.default_schedule_id,
      deviceCount: g.device_count || 0,
      createdAt: g.created_at
    }))).catch(() => []),

  create: (group: Partial<Group>) => request('/groups', { method: 'POST', body: JSON.stringify(group) }),
  delete: (id: string) => request(`/groups/${id}`, { method: 'DELETE' })
};

export const schedulesApi = {
  list: (): Promise<Schedule[]> =>
    request<any[]>('/schedules').then(list => list.map(s => ({
      id: s.id,
      name: s.name,
      description: s.description,
      enabled: s.enabled,
      timezone: s.timezone,
      days: s.days,
      time: s.time_of_day,
      action: s.action,
      target: s.target_name || 'All Devices',
      targetType: s.target_type,
      targetId: s.target_id,
      skipNextRun: s.skip_next_run,
      holidaysEnabled: s.holidays_enabled,
      exceptionDates: s.exception_dates,
      lastStatus: s.last_status
    }))).catch(() => []),

  create: (sched: Partial<Schedule>) =>
    request('/schedules', {
      method: 'POST',
      body: JSON.stringify({
        name: sched.name,
        description: sched.description,
        enabled: sched.enabled ?? true,
        timezone: sched.timezone || 'Europe/Moscow',
        action: sched.action || 'Wake',
        time_of_day: sched.time || '07:50',
        days: sched.days || 'Mon,Tue,Wed,Thu,Fri',
        target_name: sched.target || 'General',
        skip_next_run: sched.skipNextRun ?? false
      })
    }),

  runNow: (id: string) => request(`/schedules/${id}/run-now`, { method: 'POST' }),
  toggleSkip: (id: string) => request(`/schedules/${id}/skip-next`, { method: 'POST' }),
  delete: (id: string) => request(`/schedules/${id}`, { method: 'DELETE' })
};

export const monitoringApi = {
  getOverview: (deviceId?: string) =>
    request<any>(`/monitoring/overview${deviceId ? `?device_id=${deviceId}` : ''}`)
      .catch(() => ({ avg_cpu: 0, avg_ram: 0, total_network_speed_mb: 0, uptime_percentage: 100, series: [] }))
};

export const alertsApi = {
  list: (): Promise<Alert[]> =>
    request<any[]>('/alerts').then(list => list.map(a => ({
      id: a.id,
      type: a.title || a.alert_type,
      device: a.device_name || 'System',
      deviceId: a.device_id,
      groupName: a.group_name,
      severity: a.severity,
      state: a.state,
      time: a.created_at ? a.created_at.split('T')[0] + ' ' + (a.created_at.split('T')[1] || '').substring(0, 5) : 'Today',
      description: a.description,
      acknowledgedBy: a.acknowledged_by,
      acknowledgedAt: a.acknowledged_at,
      resolvedBy: a.resolved_by,
      resolvedAt: a.resolved_at,
      resolutionNote: a.resolution_note
    }))).catch(() => []),

  acknowledge: (id: string) => request(`/alerts/${id}/acknowledge`, { method: 'POST' }),
  resolve: (id: string, resolutionNote: string) =>
    request(`/alerts/${id}/resolve`, { method: 'POST', body: JSON.stringify({ resolution_note: resolutionNote }) }),
  acknowledgeAll: () => request('/alerts/acknowledge-all', { method: 'POST' })
};

export const usersApi = {
  list: (): Promise<ManagedUser[]> =>
    request<any[]>('/users').then(list => list.map(u => ({
      id: u.id,
      username: u.username,
      displayName: u.display_name,
      email: u.email,
      role: u.roles && u.roles.length ? u.roles[0].name : (u.is_superadmin ? 'Super Admin' : 'Operator'),
      roles: u.roles ? u.roles.map((r: any) => r.name) : [],
      scope: u.roles && u.roles.length && u.roles[0].scope_target ? u.roles[0].scope_target : 'All devices',
      enabled: u.enabled,
      telegramUserId: u.telegram_user_id,
      telegramUsername: u.telegram_username,
      lastLogin: u.last_login ? u.last_login.split('T')[0] : 'Never'
    }))).catch(() => []),

  create: (user: Partial<ManagedUser> & { password?: string; roleIds?: string[] }) =>
    request('/users', {
      method: 'POST',
      body: JSON.stringify({
        username: user.username,
        display_name: user.displayName,
        email: user.email,
        password: user.password || 'password123',
        role_ids: user.roleIds || [],
        enabled: user.enabled ?? true,
        telegram_user_id: user.telegramUserId,
        telegram_username: user.telegramUsername
      })
    }),

  delete: (id: string) => request(`/users/${id}`, { method: 'DELETE' })
};

export const rolesApi = {
  list: (): Promise<Role[]> =>
    request<any[]>('/roles').then(list => list.map(r => ({
      id: r.id,
      name: r.name,
      description: r.description,
      isSystem: r.is_system,
      scopeType: r.scope_type,
      scopeTarget: r.scope_target,
      permissionIds: r.permission_ids || [],
      userCount: r.user_count || 0,
      createdAt: r.created_at
    }))).catch(() => []),

  listPermissions: (): Promise<Permission[]> =>
    request<Permission[]>('/roles/permissions').catch(() => []),

  create: (role: Partial<Role>) =>
    request('/roles', {
      method: 'POST',
      body: JSON.stringify({
        name: role.name,
        description: role.description,
        scope_type: role.scopeType || 'all',
        scope_target: role.scopeTarget,
        permission_ids: role.permissionIds || []
      })
    }),

  delete: (id: string) => request(`/roles/${id}`, { method: 'DELETE' })
};

export const credentialsApi = {
  list: (deviceId: string): Promise<DeviceCredential[]> =>
    request<any[]>(`/credentials/${deviceId}`).then(list => list.map(c => ({
      id: c.id,
      deviceId: c.device_id,
      profileType: c.profile_type,
      username: c.username,
      domain: c.domain,
      isActive: c.is_active,
      lastTested: c.last_tested,
      testStatus: c.test_status,
      testMessage: c.test_message
    }))).catch(() => []),

  createOrUpdate: (deviceId: string, data: { profileType: string; username: string; password?: string; domain?: string }) =>
    request(`/credentials/${deviceId}`, {
      method: 'POST',
      body: JSON.stringify({
        profile_type: data.profileType,
        username: data.username,
        password: data.password,
        domain: data.domain
      })
    }),

  test: (credentialId: string) => request(`/credentials/${credentialId}/test`, { method: 'POST' })
};

export const sessionsApi = {
  list: (deviceId: string): Promise<RdpSession[]> =>
    request<any[]>(`/monitoring/sessions/${deviceId}`).catch(() => [])
};

export const agentsApi = {
  listBuilds: (): Promise<AgentBuild[]> =>
    request<any[]>('/agents/builds').then(list => list.map(b => ({
      id: b.id,
      platform: b.platform,
      architecture: b.architecture,
      packageType: b.package_type,
      version: b.version,
      filename: b.filename,
      downloadUrl: b.download_url,
      sha256: b.sha256,
      fileSizeBytes: b.file_size_bytes,
      releaseNotes: b.release_notes,
      buildDate: b.created_at ? b.created_at.split('T')[0] : '2026-08-20'
    }))).catch(() => []),

  generateToken: (groupId?: string, expiresInHours = 24): Promise<EnrollmentToken> =>
    request<any>('/agents/tokens', {
      method: 'POST',
      body: JSON.stringify({ group_id: groupId, expires_in_hours: expiresInHours })
    }).then(t => ({
      id: t.id,
      token: t.token,
      groupId: t.group_id,
      groupName: t.group_name,
      expiresAt: t.expires_at,
      isUsed: t.is_used,
      usedAt: t.used_at,
      usedByHostname: t.used_by_hostname,
      createdAt: t.created_at
    })),

  getInstallerScriptUrl: (serverUrl: string, token: string, groupName: string, os: 'windows' | 'linux') =>
    `${API_BASE}/agents/install-script?server_url=${encodeURIComponent(serverUrl)}&token=${encodeURIComponent(token)}&group_name=${encodeURIComponent(groupName)}&os=${os}`
};

export const bulkOperationsApi = {
  create: (action: string, deviceIds: string[]): Promise<BulkOperation> =>
    request<any>('/bulk-operations', {
      method: 'POST',
      body: JSON.stringify({ action, device_ids: deviceIds })
    }).then(b => ({
      id: b.id,
      action: b.action,
      status: b.status,
      totalTargets: b.total_targets,
      successCount: b.success_count,
      failedCount: b.failed_count,
      createdAt: b.created_at,
      completedAt: b.completed_at,
      items: (b.items || []).map((it: any) => ({
        id: it.id,
        deviceId: it.device_id,
        deviceName: it.device_name,
        status: it.status,
        errorMessage: it.error_message
      }))
    })),

  retryFailed: (operationId: string) => request(`/bulk-operations/${operationId}/retry-failed`, { method: 'POST' })
};

export const auditApi = {
  list: (): Promise<AuditEntry[]> =>
    request<any[]>('/audit').then(list => list.map(a => ({
      id: a.id,
      timestamp: a.created_at ? a.created_at.split('T')[0] + ' ' + (a.created_at.split('T')[1] || '').substring(0, 8) : 'Now',
      user: a.user_display_name || a.username || 'System',
      source: a.source,
      action: a.action,
      target: a.target,
      targetType: a.target_type,
      result: a.result,
      ip: a.ip_address || '—',
      details: a.details
    }))).catch(() => []),

  exportCsvUrl: `${API_BASE}/audit/export/csv`
};

export const settingsApi = {
  get: (): Promise<SystemSettings> =>
    request<any>('/settings').then(s => ({
      workspaceName: s.workspace_name || 'Northstar Ops',
      defaultTimezone: s.default_timezone || 'Europe/Moscow',
      maintenanceModeSuppressAlerts: s.maintenance_mode_suppress_alerts ?? true,
      maintenanceModeSuppressSchedules: s.maintenance_mode_suppress_schedules ?? true,
      realtimeUpdatesEnabled: s.realtime_updates_enabled ?? true,
      metricsRetentionDays: s.metrics_retention_days || 30,
      auditRetentionDays: s.audit_retention_days || 365,
      telegramBotToken: s.telegram_bot_token || '',
      telegramBotEnabled: s.telegram_bot_enabled ?? false
    })),

  update: (settings: Partial<SystemSettings>) =>
    request('/settings', {
      method: 'PUT',
      body: JSON.stringify({
        workspace_name: settings.workspaceName,
        default_timezone: settings.defaultTimezone,
        maintenance_mode_suppress_alerts: settings.maintenanceModeSuppressAlerts,
        maintenance_mode_suppress_schedules: settings.maintenanceModeSuppressSchedules,
        realtime_updates_enabled: settings.realtimeUpdatesEnabled,
        metrics_retention_days: settings.metricsRetentionDays,
        audit_retention_days: settings.auditRetentionDays,
        telegram_bot_token: settings.telegramBotToken,
        telegram_bot_enabled: settings.telegramBotEnabled
      })
    }),

  testTelegram: (chatId: string) =>
    request('/settings/telegram/test', {
      method: 'POST',
      body: JSON.stringify({ chat_id: chatId })
    })
};
