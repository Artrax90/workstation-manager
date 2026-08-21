import type { Alert, AuditEntry, DashboardStats, Device, ManagedUser, RdpSession, Schedule } from '@/types';

export const devices: Device[] = [];

export const sessions: RdpSession[] = [];

export const alerts: Alert[] = [];

export const schedules: Schedule[] = [];

export const managedUsers: ManagedUser[] = [
  { id: 'USR-01', username: 'admin', displayName: 'System Administrator', email: 'admin@workstation.local', role: 'Super Admin', scope: 'All Devices', enabled: true, lastLogin: 'Just now' },
];

export const auditEntries: AuditEntry[] = [];

export const dashboardStats: DashboardStats = {
  total: 0,
  online: 0,
  offline: 0,
  problems: 0,
  activeSessions: 0,
  outdatedAgents: 0,
};

export const monitoringSeries = [
  { label: '08:00', cpu: 0, ram: 0, network: 0 },
  { label: '09:00', cpu: 0, ram: 0, network: 0 },
  { label: '10:00', cpu: 0, ram: 0, network: 0 },
  { label: '11:00', cpu: 0, ram: 0, network: 0 },
  { label: '12:00', cpu: 0, ram: 0, network: 0 },
  { label: '13:00', cpu: 0, ram: 0, network: 0 },
  { label: '14:00', cpu: 0, ram: 0, network: 0 },
  { label: '15:00', cpu: 0, ram: 0, network: 0 },
];
