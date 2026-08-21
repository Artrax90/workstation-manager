export type UserRole = 'Super Admin' | 'Administrator' | 'Operator' | 'Viewer' | string;
export type PowerStatus = 'On' | 'Off' | 'Booting' | 'Shutting down' | 'Unknown' | 'Error';
export type AgentStatus = 'Connected' | 'Disconnected' | 'Outdated';
export type RdpStatus = 'Running' | 'Stopped' | 'Error';
export type HealthStatus = 'Healthy' | 'Warning' | 'Critical';
export type LifecycleState = 'NEW' | 'PENDING_ENROLLMENT' | 'MANAGED' | 'MAINTENANCE' | 'DECOMMISSIONED' | 'REVOKED';
export type AlertPolicyType = 'FULL' | 'HARDWARE' | 'CUSTOM';
export type Severity = 'Critical' | 'Warning' | 'Info';
export type AlertState = 'Open' | 'Acknowledged' | 'Resolved';

export interface Device {
  id: string;
  // Administrative Data (Editable by Admin)
  name: string;
  inventoryNumber?: string;
  description?: string;
  group: string;
  groupId?: string;
  location?: string;
  responsible?: string;
  tags: string[];
  notes?: string;
  customFields?: Record<string, any>;
  maintenance: boolean;
  lifecycleState?: LifecycleState;
  wolEnabled?: boolean;
  wolRetries?: number;
  wolIntervalSeconds?: number;
  wolStartupTimeoutSeconds?: number;
  alertPolicyType?: AlertPolicyType;
  customAlertRules?: Record<string, boolean>;

  // Auto-collected Data (Agent-controlled, Read-Only)
  hostname: string;
  ip: string;
  mac: string;
  currentUser: string;
  powerStatus: PowerStatus;
  agentStatus: AgentStatus;
  rdpStatus: RdpStatus;
  healthStatus: HealthStatus;
  cpu: number;
  ram: number;
  disk: number;
  networkRxMb?: number;
  networkTxMb?: number;
  uptime: string;
  lastSeen: string;
  osVersion: string;
  agentVersion: string;
}

export interface Group {
  id: string;
  name: string;
  description?: string;
  color: string;
  defaultScheduleId?: string;
  deviceCount: number;
  createdAt: string;
}

export interface HardwareSnapshot {
  id: string;
  deviceId: string;
  isBaseline: boolean;
  cpuSummary: string;
  ramTotalGb: number;
  gpuSummary: string;
  storageSummary: string;
  motherboardSummary: string;
  biosVersion: string;
  rawComponents: {
    cpu?: { model: string; cores: number; threads: number; clock_ghz: number };
    ram?: { total_gb: number; modules: Array<{ slot: string; size_gb: number; manufacturer: string; part_number: string; serial: string; speed_mhz: number }> };
    gpus?: Array<{ vendor: string; model: string; vram_gb: number }>;
    disks?: Array<{ model: string; serial: string; size_gb: number; type: string }>;
    motherboard?: { manufacturer: string; product: string; serial: string };
    bios?: { vendor: string; version: string; release_date?: string };
    network_adapters?: Array<{ name: string; mac: string; speed_mbps: number }>;
    monitors?: Array<{ model: string; serial: string; resolution: string }>;
  };
  collectedAt: string;
}

export interface HardwareChange {
  id: string;
  deviceId: string;
  componentType: string;
  changeType: string;
  oldValue: string;
  newValue: string;
  severity: Severity;
  detectedAt: string;
  status: 'OPEN' | 'ACCEPTED_BASELINE' | 'ACKNOWLEDGED';
  acceptedBy?: string;
  acceptedAt?: string;
  details?: Record<string, any>;
}

export interface DeviceCredential {
  id: string;
  deviceId: string;
  profileType: 'SYSTEM' | 'LOCAL_USER' | 'LOCAL_ADMIN' | 'SPECIAL_USER';
  username: string;
  domain?: string;
  isActive: boolean;
  lastTested?: string;
  testStatus: 'NOT_TESTED' | 'SUCCESS' | 'FAILED';
  testMessage?: string;
}

export interface RdpSession {
  id: number;
  deviceId: string;
  username: string;
  state: 'Active' | 'Disconnected' | 'Idle';
  idleTime: string;
  logonTime: string;
  disconnectedSince?: string;
}

export interface Alert {
  id: string;
  type: string;
  device: string;
  deviceId?: string;
  groupName?: string;
  severity: Severity;
  state: AlertState;
  time: string;
  description: string;
  acknowledgedBy?: string;
  acknowledgedAt?: string;
  resolvedBy?: string;
  resolvedAt?: string;
  resolutionNote?: string;
}

export interface AuditEntry {
  id: string;
  timestamp: string;
  user: string;
  source?: 'WEB' | 'TELEGRAM' | 'SCHEDULER' | 'AGENT' | 'SYSTEM' | string;
  action: string;
  target: string;
  targetType: string;
  result: 'Success' | 'Failed' | 'Pending';
  ip: string;
  details: string;
}

export interface Schedule {
  id: string;
  name: string;
  description: string;
  enabled: boolean;
  timezone: string;
  days: string;
  time: string;
  action: string;
  target: string;
  targetType?: string;
  targetId?: string;
  skipNextRun?: boolean;
  holidaysEnabled?: boolean;
  exceptionDates?: string[];
  lastStatus?: string;
}

export interface ManagedUser {
  id: string;
  username: string;
  displayName: string;
  email: string;
  role: UserRole;
  roles?: string[];
  scope: string;
  scopeType?: string;
  scopeTargets?: string[];
  enabled: boolean;
  telegramUserId?: string;
  telegramUsername?: string;
  lastLogin: string;
}

export interface Permission {
  id: string;
  name: string;
  category: string;
  description?: string;
}

export interface Role {
  id: string;
  name: string;
  description?: string;
  isSystem: boolean;
  scopeType: 'all' | 'groups' | 'devices';
  scopeTarget?: string;
  permissionIds: string[];
  userCount: number;
  createdAt: string;
}

export interface BulkOperation {
  id: string;
  action: string;
  createdBy?: string;
  source?: string;
  totalTargets: number;
  pendingCount?: number;
  successCount: number;
  failedCount: number;
  status: 'RUNNING' | 'COMPLETED' | 'PARTIALLY_FAILED' | 'FAILED' | string;
  items: Array<{
    id: string;
    deviceId: string;
    deviceName?: string;
    commandId?: string;
    status: string;
    errorMessage?: string;
  }>;
  createdAt: string;
  completedAt?: string;
}

export interface AgentBuild {
  id: string;
  version: string;
  platform: string;
  architecture: string;
  packageType: string;
  filename: string;
  fileSizeBytes: number;
  sha256: string;
  downloadUrl: string;
  buildDate: string;
  releaseNotes?: string;
}

export interface EnrollmentToken {
  id: string;
  token: string;
  groupId?: string;
  groupName?: string;
  createdBy?: string;
  expiresAt: string;
  isUsed: boolean;
  usedAt?: string;
  usedByHostname?: string;
  createdAt: string;
}

export interface DashboardStats {
  total: number;
  online: number;
  offline: number;
  problems: number;
  activeSessions: number;
  disconnectedSessions?: number;
  outdatedAgents?: number;
  maintenanceCount?: number;
}

export interface SystemSettings {
  workspaceName: string;
  defaultTimezone: string;
  maintenanceModeSuppressAlerts: boolean;
  maintenanceModeSuppressSchedules: boolean;
  realtimeUpdatesEnabled: boolean;
  metricsRetentionDays: number;
  auditRetentionDays: number;
  telegramBotToken?: string;
  telegramBotEnabled: boolean;
  telegramBotUsername?: string;
}
