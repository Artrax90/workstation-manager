import { useEffect, useMemo, useState } from 'react';
import {
  Activity, AlertTriangle, ArrowDownToLine, ArrowUpRight, Bell, Check, ChevronDown, ChevronRight, CircleHelp,
  Clock3, Command, Cpu, Database, Download, Ellipsis, Eye, Filter, Gauge, Globe, HardDrive, LayoutDashboard, ListFilter,
  LoaderCircle, LogOut, Menu, Monitor, Moon, MoreHorizontal, Network, Package, Plus, Power, Radio, RefreshCw, Save,
  Search, Send, Server, Settings, ShieldAlert, ShieldCheck, Sun, Tag, Terminal, Trash2, UserCheck, UserPlus, UserRound,
  Users as UsersIcon, Wifi, X, Zap,
} from 'lucide-react';
import {
  agentsApi, alertsApi, auditApi, bulkOperationsApi, credentialsApi, dashboardApi, devicesApi,
  groupsApi, hardwareApi, monitoringApi, powerApi, rolesApi, schedulesApi, sessionsApi, settingsApi, usersApi
} from '@/api';
import type {
  AgentBuild, Alert, AlertPolicyType, AuditEntry, BulkOperation, DashboardStats, Device, DeviceCredential,
  EnrollmentToken, Group, HardwareChange, HardwareSnapshot, ManagedUser, Permission, PowerStatus, RdpSession,
  Role, Schedule, SystemSettings
} from '@/types';
import { useLanguage } from '@/i18n';
import { monitoringSeries } from '@/api/mockData';

type Page =
  | 'Dashboard'
  | 'Devices'
  | 'Device detail'
  | 'Groups'
  | 'Schedules'
  | 'Monitoring'
  | 'Alerts'
  | 'Agents'
  | 'Users'
  | 'Roles'
  | 'Audit Log'
  | 'Settings';

function App() {
  const { language, setLanguage, t } = useLanguage();
  const [page, setPage] = useState<Page>('Dashboard');
  const [selectedDevice, setSelectedDevice] = useState<string>('');
  const [dark, setDark] = useState(false);
  const [mobileNav, setMobileNav] = useState(false);
  const [toast, setToast] = useState('');
  const [alertCount, setAlertCount] = useState(0);

  const navigation: { label: Page; name: string; icon: typeof LayoutDashboard; group?: string }[] = [
    { label: 'Dashboard', name: t.navDashboard, icon: LayoutDashboard },
    { label: 'Devices', name: t.navDevices, icon: Monitor },
    { label: 'Groups', name: t.navGroups, icon: Database },
    { label: 'Schedules', name: t.navSchedules, icon: Clock3 },
    { label: 'Monitoring', name: t.navMonitoring, icon: Activity, group: t.navGroupOperations },
    { label: 'Alerts', name: t.navAlerts, icon: Bell },
    { label: 'Agents', name: t.navAgents, icon: Package, group: t.navGroupAdministration },
    { label: 'Users', name: t.navUsers, icon: UsersIcon },
    { label: 'Roles', name: t.navRoles, icon: ShieldCheck },
    { label: 'Audit Log', name: t.navAuditLog, icon: Terminal },
    { label: 'Settings', name: t.navSettings, icon: Settings },
  ];

  const notify = (message: string) => {
    setToast(message);
    window.setTimeout(() => setToast(''), 3500);
  };

  const openDevice = (id: string) => {
    setSelectedDevice(id);
    setPage('Device detail');
    setMobileNav(false);
  };

  return (
    <div className={dark ? 'app dark' : 'app'}>
      <aside className={`sidebar ${mobileNav ? 'open' : ''}`}>
        <div className="brand">
          <div className="brand-mark"><Command size={18} /></div>
          <div>
            <strong>{t.brandTitle}</strong>
            <span>{t.brandSubtitle}</span>
          </div>
        </div>
        <div className="workspace">
          <div className="workspace-icon">N</div>
          <div>
            <small>{t.workspaceLabel}</small>
            <strong>{t.workspaceName}</strong>
          </div>
          <ChevronDown size={15} />
        </div>
        <nav>
          {navigation.map((item) => (
            <div key={item.label}>
              {item.group && <div className="nav-group">{item.group}</div>}
              <button
                className={`nav-item ${page === item.label ? 'active' : ''}`}
                onClick={() => {
                  setPage(item.label);
                  setMobileNav(false);
                }}
              >
                <item.icon size={17} />
                <span>{item.name}</span>
                {item.label === 'Alerts' && alertCount > 0 && <b className="nav-count">{alertCount}</b>}
              </button>
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="connection">
            <span className="pulse-dot" /> {t.backendConnected} <span className="live">{t.live}</span>
          </div>
          <div className="profile">
            <div className="avatar">AM</div>
            <div>
              <strong>Admin</strong>
              <span>{t.superAdmin}</span>
            </div>
            <button onClick={() => notify(t.superAdmin)}><MoreHorizontal size={17} /></button>
          </div>
          <button className="logout" onClick={() => notify(t.signOut)}>
            <LogOut size={16} /> {t.signOut}
          </button>
        </div>
      </aside>

      {mobileNav && <button className="backdrop" onClick={() => setMobileNav(false)} aria-label="Close menu" />}

      <main className="main">
        <header className="topbar">
          <button className="mobile-menu" onClick={() => setMobileNav(true)}><Menu size={20} /></button>
          <div className="breadcrumbs">
            <span>{t.workspaceName}</span>
            <ChevronRight size={14} />
            <strong>{page === 'Device detail' ? t.navDevices : navigation.find(n => n.label === page)?.name || page}</strong>
            {page === 'Device detail' && selectedDevice && (
              <>
                <ChevronRight size={14} />
                <strong>{selectedDevice}</strong>
              </>
            )}
          </div>
          <div className="top-actions">
            <div className="system-status">
              <span className="pulse-dot" /> {t.allEnginesOperational}
            </div>

            {/* Quick Language Toggle in Topbar */}
            <button
              className="icon-button"
              style={{ fontWeight: 600, fontSize: '11px', width: 'auto', padding: '0 8px', gap: '4px', display: 'flex', alignItems: 'center' }}
              onClick={() => setLanguage(language === 'ru' ? 'en' : 'ru')}
              title={t.settingLanguage}
            >
              <Globe size={15} />
              <span>{language.toUpperCase()}</span>
            </button>

            <button className="icon-button" onClick={() => setDark(!dark)} aria-label={t.toggleTheme} title={t.toggleTheme}>
              {dark ? <Sun size={17} /> : <Moon size={17} />}
            </button>
            <button className="icon-button notification" onClick={() => setPage('Alerts')} aria-label={t.notifications} title={t.notifications}>
              <Bell size={17} />
              {alertCount > 0 && <i />}
            </button>
            <div className="top-avatar">AM</div>
          </div>
        </header>

        <div className="content">
          {page === 'Dashboard' && <Dashboard onDevice={openDevice} notify={notify} onNavigate={(p) => setPage(p)} />}
          {page === 'Devices' && <Devices onDevice={openDevice} notify={notify} onNavigate={(p) => setPage(p)} />}
          {page === 'Device detail' && <DeviceDetail deviceId={selectedDevice} onBack={() => setPage('Devices')} notify={notify} />}
          {page === 'Groups' && <Groups notify={notify} onSelectGroup={() => setPage('Devices')} />}
          {page === 'Schedules' && <Schedules notify={notify} />}
          {page === 'Monitoring' && <Monitoring />}
          {page === 'Alerts' && <Alerts notify={notify} />}
          {page === 'Agents' && <AgentsPage notify={notify} />}
          {page === 'Users' && <UsersPage notify={notify} />}
          {page === 'Roles' && <Roles notify={notify} />}
          {page === 'Audit Log' && <AuditLog />}
          {page === 'Settings' && <SettingsPage notify={notify} />}
        </div>
      </main>

      {toast && (
        <div className="toast">
          <div className="toast-icon"><Check size={16} /></div>
          <span>{toast}</span>
          <button onClick={() => setToast('')}><X size={15} /></button>
        </div>
      )}
    </div>
  );
}

// -------------------------------------------------------------
// UI Atomic Helpers
// -------------------------------------------------------------
function PageHeader({ eyebrow, title, description, actions }: { eyebrow?: string; title: string; description?: string; actions?: React.ReactNode }) {
  return (
    <div className="page-header">
      <div>
        {eyebrow && <div className="eyebrow">{eyebrow}</div>}
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {actions && <div className="header-actions">{actions}</div>}
    </div>
  );
}

function Button({ children, primary = false, danger = false, onClick, icon, disabled = false }: { children: React.ReactNode; primary?: boolean; danger?: boolean; onClick?: () => void; icon?: React.ReactNode; disabled?: boolean }) {
  const cls = danger ? 'button danger' : (primary ? 'button primary' : 'button');
  return (
    <button className={cls} onClick={onClick} disabled={disabled}>
      {icon}
      {children}
    </button>
  );
}

function StatusPill({ status, type = 'default' }: { status: string; type?: 'default' | 'health' | 'state' }) {
  const { t } = useLanguage();
  const cls = status ? status.toLowerCase().split(' ').join('-') : 'unknown';
  let display = status;
  if (status === 'On') display = t.statusOn;
  else if (status === 'Off') display = t.statusOff;
  else if (status === 'Online') display = t.statusOnline;
  else if (status === 'Offline') display = t.statusOffline;
  else if (status === 'Healthy') display = t.statusHealthy;
  else if (status === 'Warning') display = t.statusWarning;
  else if (status === 'Critical') display = t.statusCritical;
  else if (status === 'Open') display = t.statusOpen;
  else if (status === 'Acknowledged') display = t.statusAcknowledged;
  else if (status === 'Resolved') display = t.statusResolved;
  else if (status === 'Success') display = t.statusSuccess;
  else if (status === 'Failed') display = t.statusFailed;

  return <span className={`status-pill ${type} ${cls}`}><i />{display}</span>;
}

function MetricBar({ value }: { value: number }) {
  return (
    <div className="metric">
      <span>{value}%</span>
      <div>
        <i style={{ width: `${Math.min(100, Math.max(0, value))}%` }} className={value > 75 ? 'high' : ''} />
      </div>
    </div>
  );
}

// -------------------------------------------------------------
// Dashboard Screen
// -------------------------------------------------------------
function Dashboard({ onDevice, notify, onNavigate }: { onDevice: (id: string) => void; notify: (message: string) => void; onNavigate: (p: Page) => void }) {
  const { t } = useLanguage();
  const [stats, setStats] = useState<DashboardStats>();
  const [devices, setDevices] = useState<Device[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');

  const refreshData = () => {
    Promise.all([dashboardApi.stats(), devicesApi.list(), alertsApi.list()]).then(([s, d, a]) => {
      setStats(s);
      setDevices(d);
      setAlerts(a);
      setLoading(false);
    });
  };

  useEffect(() => {
    refreshData();
    const timer = setInterval(refreshData, 3000);
    return () => clearInterval(timer);
  }, []);

  const filtered = devices.filter((d) => `${d.name} ${d.id} ${d.ip} ${d.group}`.toLowerCase().includes(query.toLowerCase())).slice(0, 8);
  const cards = stats
    ? [
        { label: t.statTotalWorkstations, value: stats.total, icon: Server, tone: 'blue', foot: `${devices.length} ${t.groupWorkstationsCount}` },
        { label: t.statOnlineReady, value: stats.online, icon: Wifi, tone: 'green', foot: `${stats.total > 0 ? Math.round((stats.online / stats.total) * 100) : 0}% ${t.statOnlineFoot}` },
        { label: t.statPoweredOff, value: stats.offline, icon: Power, tone: 'slate', foot: t.statPoweredFoot },
        { label: t.statProblemsAlerts, value: stats.problems, icon: AlertTriangle, tone: 'orange', foot: t.statProblemsFoot },
        { label: t.statActiveSessions, value: stats.activeSessions, icon: Monitor, tone: 'blue', foot: t.statActiveFoot },
        { label: t.statOutdatedAgents, value: stats.outdatedAgents, icon: RefreshCw, tone: 'orange', foot: t.statOutdatedFoot },
      ]
    : [];

  return (
    <>
      <PageHeader
        eyebrow={t.dashEyebrow}
        title={t.dashGreeting}
        description={t.dashSubtitle}
        actions={
          <>
            <Button icon={<ArrowDownToLine size={15} />} onClick={() => window.open(auditApi.exportCsvUrl)}>
              {t.btnExportCsv}
            </Button>
            <Button primary icon={<Zap size={15} />} onClick={() => notify(t.btnQuickWakeAll)}>
              {t.btnQuickWakeAll}
            </Button>
          </>
        }
      />
      <div className="stat-grid">
        {loading
          ? [1, 2, 3, 4, 5, 6].map((i) => <div className="stat-card" key={i}><div className="skeleton-block" /></div>)
          : cards.map((card) => (
              <div className="stat-card" key={card.label}>
                <div className={`stat-icon ${card.tone}`}><card.icon size={18} /></div>
                <div className="stat-copy">
                  <span>{card.label}</span>
                  <strong>{card.value}</strong>
                  <small>{card.foot}</small>
                </div>
                <ArrowUpRight className="stat-arrow" size={16} />
              </div>
            ))}
      </div>

      <div className="dashboard-grid">
        <section className="panel problems-panel">
          <div className="panel-heading">
            <div>
              <h2>{t.dashProblemsTitle}</h2>
              <p>{t.dashProblemsSubtitle}</p>
            </div>
            <span className="heading-count">{alerts.filter((a) => a.state !== 'Resolved').length} {t.statusOpen.toLowerCase()}</span>
          </div>
          {alerts.filter((a) => a.state !== 'Resolved').length === 0 ? (
            <div className="empty-state" style={{ padding: '24px', textAlign: 'center', color: 'var(--muted)', fontSize: '12px' }}>
              <Check size={24} style={{ color: '#39b98a', margin: '0 auto 8px' }} />
              <div>Все системы работают штатно. Активных проблем нет.</div>
            </div>
          ) : (
            alerts.filter((a) => a.state !== 'Resolved').slice(0, 4).map((alert) => (
              <div className="problem-row" key={alert.id} onClick={() => alert.deviceId && onDevice(alert.deviceId)}>
                <div className={`problem-icon ${alert.severity.toLowerCase()}`}>
                  {alert.severity === 'Critical' ? <AlertTriangle size={16} /> : <Bell size={16} />}
                </div>
                <div className="problem-info">
                  <strong>{alert.type}</strong>
                  <span>{alert.device} · {alert.time} · {alert.description}</span>
                </div>
                <ChevronRight size={16} className="muted-icon" />
              </div>
            ))
          )}
        </section>

        <section className="panel fleet-panel">
          <div className="panel-heading">
            <div>
              <h2>{t.dashFleetTitle}</h2>
              <p>{t.dashFleetSubtitle}</p>
            </div>
            <Gauge size={19} className="heading-icon" />
          </div>
          <div className="fleet-visual">
            <div className="donut">
              <div>
                <strong>{stats && stats.total > 0 ? Math.round((stats.online / stats.total) * 100) : 0}%</strong>
                <span>{t.dashFleetOnline.toLowerCase()}</span>
              </div>
            </div>
            <div className="legend">
              <div><i className="dot green" /><span>{t.dashFleetOnline}</span><strong>{stats?.online || 0}</strong></div>
              <div><i className="dot gray" /><span>{t.dashFleetOffline}</span><strong>{stats?.offline || 0}</strong></div>
              <div><i className="dot orange" /><span>{t.dashFleetProblems}</span><strong>{stats?.problems || 0}</strong></div>
            </div>
          </div>
          <div className="fleet-footer">
            <span><span className="pulse-dot" /> {t.dashLiveStreaming}</span>
            <button onClick={() => notify(t.btnRefresh)}>{t.btnRefresh} <RefreshCw size={13} /></button>
          </div>
        </section>
      </div>

      <section className="panel table-panel">
        <div className="panel-heading table-heading">
          <div>
            <h2>{t.dashLiveTableTitle}</h2>
            <p>{t.dashLiveTableSubtitle}</p>
          </div>
          <div className="table-tools">
            <div className="search">
              <Search size={15} />
              <input placeholder={t.dashSearchPlaceholder} value={query} onChange={(e) => setQuery(e.target.value)} />
            </div>
          </div>
        </div>
        {devices.length === 0 ? (
          <div style={{ padding: '32px 24px', textAlign: 'center' }}>
            <Server size={32} style={{ color: 'var(--muted)', margin: '0 auto 12px' }} />
            <h3 style={{ margin: '0 0 6px', fontSize: '14px' }}>В парке пока нет подключенных компьютеров</h3>
            <p style={{ margin: '0 0 16px', fontSize: '11px', color: 'var(--muted)' }}>
              Скачайте готовый скрипт Агента в разделе «Агенты» или запустите его на целевом компьютере для автоматического подключения.
            </p>
            <Button primary icon={<Package size={14} />} onClick={() => onNavigate('Agents')}>
              Перейти к дистрибуции Агента
            </Button>
          </div>
        ) : (
          <DeviceTable devices={filtered} onDevice={onDevice} onAction={notify} />
        )}
      </section>
    </>
  );
}

// -------------------------------------------------------------
// Devices Screen & Multi-Select Bulk Operations
// -------------------------------------------------------------
function Devices({ onDevice, notify, onNavigate }: { onDevice: (id: string) => void; notify: (message: string) => void; onNavigate: (p: Page) => void }) {
  const { t } = useLanguage();
  const [items, setItems] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [bulkModal, setBulkModal] = useState<BulkOperation | null>(null);

  const load = () => {
    devicesApi.list().then((data) => {
      setItems(data);
      setLoading(false);
    });
  };

  useEffect(() => {
    load();
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, []);

  const filtered = items.filter((d) => `${d.name} ${d.id} ${d.group} ${d.ip} ${d.hostname}`.toLowerCase().includes(query.toLowerCase()));

  const toggleSelectAll = (checked: boolean) => {
    setSelectedIds(checked ? filtered.map((d) => d.id) : []);
  };

  const toggleSelectOne = (id: string) => {
    setSelectedIds((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]);
  };

  const handleBulkAction = async (action: string) => {
    if (!selectedIds.length) return;
    try {
      const res = await bulkOperationsApi.create(action, selectedIds);
      setBulkModal(res);
      notify(`${t.bulkModalTitle}: ${action}`);
      load();
    } catch (e: any) {
      notify(`Error: ${e.message}`);
    }
  };

  const handleRetryFailed = async () => {
    if (!bulkModal) return;
    await bulkOperationsApi.retryFailed(bulkModal.id);
    notify(t.btnRetryFailed);
    setBulkModal(null);
    load();
  };

  return (
    <>
      <PageHeader
        eyebrow={t.devicesEyebrow}
        title={t.devicesTitle}
        description={t.devicesSubtitle}
        actions={
          <>
            <Button icon={<ArrowDownToLine size={15} />} onClick={() => window.open(auditApi.exportCsvUrl)}>
              {t.btnExportCsv}
            </Button>
            <Button primary icon={<Server size={15} />} onClick={() => onNavigate('Agents')}>
              {t.btnEnrollWorkstation}
            </Button>
          </>
        }
      />

      <div className="toolbar">
        <div className="search wide">
          <Search size={15} />
          <input placeholder={t.devicesSearchPlaceholder} value={query} onChange={(e) => setQuery(e.target.value)} />
        </div>
      </div>

      {selectedIds.length > 0 && (
        <div className="bulk-bar">
          <strong>{selectedIds.length} {t.bulkSelectedCount}</strong>
          <span />
          <Button icon={<Zap size={15} />} onClick={() => handleBulkAction('WAKE')}>{t.bulkWakeSelected}</Button>
          <Button icon={<RefreshCw size={15} />} onClick={() => handleBulkAction('REBOOT')}>{t.reboot}</Button>
          <Button icon={<Power size={15} />} onClick={() => handleBulkAction('SHUTDOWN')}>{t.shutdown}</Button>
          <Button danger icon={<AlertTriangle size={15} />} onClick={() => handleBulkAction('FORCE_SHUTDOWN')}>{t.forceShutdown}</Button>
          <button className="bulk-close" onClick={() => setSelectedIds([])}><X size={16} /></button>
        </div>
      )}

      <section className="panel table-panel devices-panel">
        <div className="panel-heading table-heading">
          <div>
            <h2>{t.devicesTitle}</h2>
            <p>{loading ? t.loadingWorkstations : `${filtered.length} ${t.groupWorkstationsCount}`}</p>
          </div>
        </div>
        {loading ? (
          <div className="loading-state"><LoaderCircle className="spin" size={24} /><span>{t.loadingWorkstations}</span></div>
        ) : filtered.length === 0 ? (
          <div style={{ padding: '40px 24px', textAlign: 'center' }}>
            <Monitor size={36} style={{ color: 'var(--muted)', margin: '0 auto 12px' }} />
            <h3 style={{ margin: '0 0 6px', fontSize: '14px' }}>Список рабочих станций пуст</h3>
            <p style={{ margin: '0 0 16px', fontSize: '11px', color: 'var(--muted)' }}>
              После запуска Агента на физическом ПК (Windows или Linux) он автоматически зарегистрируется и появится в этом списке.
            </p>
            <Button primary icon={<Package size={14} />} onClick={() => onNavigate('Agents')}>
              {t.btnEnrollWorkstation}
            </Button>
          </div>
        ) : (
          <DeviceTable
            devices={filtered}
            onDevice={onDevice}
            onAction={notify}
            selectedIds={selectedIds}
            onToggleOne={toggleSelectOne}
            onToggleAll={toggleSelectAll}
          />
        )}
      </section>

      {/* Bulk Operation Execution Modal */}
      {bulkModal && (
        <div className="modal-backdrop">
          <div className="confirm-modal" style={{ width: '520px' }}>
            <div className="panel-heading" style={{ padding: '0 0 15px' }}>
              <div>
                <h2>{t.bulkModalTitle}: {bulkModal.action}</h2>
                <p>{t.bulkModalStatus}: <strong>{bulkModal.status}</strong> · {bulkModal.successCount} {t.statusSuccess.toLowerCase()}, {bulkModal.failedCount} {t.statusFailed.toLowerCase()}</p>
              </div>
              <button className="small-icon" onClick={() => setBulkModal(null)}><X size={17} /></button>
            </div>
            <div className="bulk-items-list" style={{ maxHeight: '240px', overflowY: 'auto', borderTop: '1px solid var(--line)', borderBottom: '1px solid var(--line)', padding: '10px 0' }}>
              {bulkModal.items.map((it) => (
                <div key={it.id} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '8px 12px', fontSize: '11px' }}>
                  <span><strong>{it.deviceId}</strong> {it.deviceName}</span>
                  <span className={`status-pill ${it.status === 'SUCCESS' ? 'success' : 'failed'}`}>
                    {it.status === 'SUCCESS' ? `✓ ${t.statusCompleted}` : (it.errorMessage || `✗ ${t.statusFailed}`)}
                  </span>
                </div>
              ))}
            </div>
            <div className="modal-actions" style={{ marginTop: '18px' }}>
              {bulkModal.failedCount > 0 && (
                <Button primary icon={<RefreshCw size={14} />} onClick={handleRetryFailed}>
                  {t.btnRetryFailed} ({bulkModal.failedCount})
                </Button>
              )}
              <Button onClick={() => setBulkModal(null)}>{t.btnClose}</Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

function DeviceTable({
  devices,
  onDevice,
  onAction,
  selectedIds = [],
  onToggleOne,
  onToggleAll,
}: {
  devices: Device[];
  onDevice: (id: string) => void;
  onAction: (message: string) => void;
  selectedIds?: string[];
  onToggleOne?: (id: string) => void;
  onToggleAll?: (checked: boolean) => void;
}) {
  const { t } = useLanguage();
  const allSelected = devices.length > 0 && selectedIds.length === devices.length;

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            {onToggleAll && (
              <th style={{ width: '36px' }}>
                <input type="checkbox" checked={allSelected} onChange={(e) => onToggleAll(e.target.checked)} />
              </th>
            )}
            <th>{t.thPower}</th>
            <th>{t.thWorkstation}</th>
            <th>{t.thGroup}</th>
            <th>{t.thIp}</th>
            <th>{t.thMac}</th>
            <th>{t.thResponsible}</th>
            <th>{t.thCpu}</th>
            <th>{t.thRam}</th>
            <th>{t.thAgent}</th>
            <th>{t.thLastHeartbeat}</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {devices.map((device) => {
            const isSelected = selectedIds.includes(device.id);
            return (
              <tr key={device.id}>
                {onToggleOne && (
                  <td>
                    <input type="checkbox" checked={isSelected} onChange={() => onToggleOne(device.id)} />
                  </td>
                )}
                <td>
                  <span className={`device-status ${device.powerStatus === 'On' ? 'healthy' : (device.powerStatus === 'Error' ? 'error' : 'off')}`}>
                    <i />
                    {device.powerStatus === 'On' ? t.statusOn : (device.powerStatus === 'Off' ? t.statusOff : t.statusError)}
                  </span>
                </td>
                <td>
                  <button className="device-name" onClick={() => onDevice(device.id)}>
                    <span className="device-symbol"><Monitor size={15} /></span>
                    <span>
                      <strong>{device.name}</strong>
                      <small>{device.id.substring(0, 8)} · {device.hostname}</small>
                    </span>
                  </button>
                  {device.maintenance && <span className="maintenance-badge">{t.statusMaintenance}</span>}
                </td>
                <td><span className="group-text">{device.group || t.statusUnassigned}</span></td>
                <td className="mono">{device.ip}</td>
                <td className="mono">{device.mac}</td>
                <td>{device.responsible || t.statusUnassigned}</td>
                <td><MetricBar value={device.cpu} /></td>
                <td><MetricBar value={device.ram} /></td>
                <td><StatusPill status={device.agentStatus} /></td>
                <td className="muted-text">{device.lastSeen}</td>
                <td>
                  <button className="row-more" onClick={() => onAction(`${t.powerControls}: ${device.name}`)}>
                    <Ellipsis size={17} />
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

// -------------------------------------------------------------
// Detailed Device Page (All 8 Tabs + Baseline Acceptance)
// -------------------------------------------------------------
function DeviceDetail({ deviceId, onBack, notify }: { deviceId: string; onBack: () => void; notify: (message: string) => void }) {
  const { t } = useLanguage();
  const [device, setDevice] = useState<Device>();
  const [baseline, setBaseline] = useState<HardwareSnapshot>();
  const [hwChanges, setHwChanges] = useState<HardwareChange[]>([]);
  const [credentials, setCredentials] = useState<DeviceCredential[]>([]);
  const [sessions, setSessions] = useState<RdpSession[]>([]);
  const [tab, setTab] = useState('Overview');
  const [isEditingAdmin, setIsEditingAdmin] = useState(false);
  const [adminForm, setAdminForm] = useState<any>({});

  const reload = () => {
    if (!deviceId) return;
    devicesApi.get(deviceId).then((d) => {
      if (d) {
        setDevice(d);
        setAdminForm({
          name: d.name,
          inventoryNumber: d.inventoryNumber || '',
          responsible: d.responsible || '',
          location: d.location || '',
          description: d.description || '',
          maintenance: d.maintenance,
          wolEnabled: d.wolEnabled ?? true,
          wolRetries: d.wolRetries || 3,
          alertPolicyType: d.alertPolicyType || 'FULL',
        });
      }
    });
    hardwareApi.getBaseline(deviceId).then(setBaseline);
    hardwareApi.getHistory(deviceId).then(setHwChanges);
    credentialsApi.list(deviceId).then(setCredentials);
    sessionsApi.list(deviceId).then(setSessions);
  };

  useEffect(() => { reload(); }, [deviceId]);

  if (!device) {
    return (
      <div style={{ padding: '40px', textAlign: 'center' }}>
        <button className="back-link" onClick={onBack} style={{ margin: '0 auto 16px', display: 'inline-flex' }}>
          <ChevronRight size={15} className="back-chevron" /> {t.backToFleet}
        </button>
        <div style={{ color: 'var(--muted)', fontSize: '13px' }}>Компьютер не найден или был удален.</div>
      </div>
    );
  }

  const handleSaveAdmin = async () => {
    try {
      await devicesApi.updateAdmin(device.id, adminForm);
      notify(t.saveAdminData);
      setIsEditingAdmin(false);
      reload();
    } catch (e: any) {
      notify(`Error: ${e.message}`);
    }
  };

  const handleAcceptBaseline = async () => {
    try {
      await hardwareApi.acceptBaseline(device.id);
      notify(t.btnAcceptBaseline);
      reload();
    } catch (e: any) {
      notify(`Error: ${e.message}`);
    }
  };

  const handleTestCredential = async (credId: string) => {
    try {
      await credentialsApi.test(credId);
      notify(t.btnTestCredentials);
      reload();
    } catch (e: any) {
      notify(`Error: ${e.message}`);
    }
  };

  const tabs: { key: string; label: string }[] = [
    { key: 'Overview', label: t.tabOverview },
    { key: 'Monitoring', label: t.tabMonitoring },
    { key: 'Hardware', label: t.tabHardware },
    { key: 'Hardware History', label: t.tabHardwareHistory },
    { key: 'Power', label: t.tabPower },
    { key: 'Automation', label: t.tabAutomation },
    { key: 'Credentials', label: t.tabCredentials },
    { key: 'Alert Policy', label: t.tabAlertPolicy },
    { key: 'Audit History', label: t.tabAuditHistory },
  ];

  return (
    <>
      <button className="back-link" onClick={onBack}>
        <ChevronRight size={15} className="back-chevron" /> {t.backToFleet}
      </button>

      <div className="detail-header">
        <div className="device-title">
          <div className="large-device-symbol"><Monitor size={24} /></div>
          <div>
            <div className="eyebrow">{t.detailEyebrow} · {device.id.substring(0, 8)}</div>
            <h1>{device.name}</h1>
            <p>{device.hostname} · {t.thGroup}: <strong>{device.group || t.statusUnassigned}</strong> · <span className="pulse-dot" /> {t.detailLastSeen} {device.lastSeen}</p>
          </div>
        </div>
        <div className="header-actions">
          <Button icon={<Zap size={15} />} onClick={() => powerApi.wake(device.id).then(() => notify(`${t.wakeWoL}: ${device.mac}`))}>
            {t.wakeWoL}
          </Button>
          <Button primary icon={<Power size={15} />} onClick={() => setTab('Power')}>
            {t.powerControls}
          </Button>
        </div>
      </div>

      <div className="detail-statuses">
        <div><span>{t.thPower}</span><StatusPill status={device.powerStatus} /></div>
        <div><span>{t.thAgent}</span><StatusPill status={device.agentStatus} /></div>
        <div><span>{t.tabMonitoring}</span><StatusPill status={device.healthStatus} type="health" /></div>
        <div><span>{t.tabAlertPolicy}</span><span className="status-pill open">{device.alertPolicyType || 'FULL'}</span></div>
        {device.maintenance && <div className="maintenance-banner"><Settings size={15} /> {t.statusMaintenance}</div>}
      </div>

      <div className="tabs">
        {tabs.map((item) => (
          <button className={tab === item.key ? 'active' : ''} key={item.key} onClick={() => setTab(item.key)}>
            {item.label}
            {item.key === 'Hardware History' && hwChanges.filter((c) => c.status === 'OPEN').length > 0 && (
              <span style={{ background: '#fdeded', color: '#d95b5b' }}>{hwChanges.filter((c) => c.status === 'OPEN').length} DRIFT</span>
            )}
          </button>
        ))}
      </div>

      {/* Tab 1: Overview */}
      {tab === 'Overview' && (
        <div className="detail-grid">
          <section className="panel info-panel">
            <div className="panel-heading" style={{ background: '#f8fafc', borderBottom: '1px solid var(--line)' }}>
              <div>
                <h2>{t.autoDataTitle}</h2>
                <p>{t.autoDataSubtitle}</p>
              </div>
              <Cpu size={19} className="heading-icon" />
            </div>
            <div className="info-grid">
              <Info label={t.lblHostname} value={device.hostname} mono />
              <Info label={t.lblIpAddress} value={device.ip} mono />
              <Info label={t.lblMacAddress} value={device.mac} mono />
              <Info label={t.lblOs} value={device.osVersion} />
              <Info label={t.lblAgentVersion} value={`v${device.agentVersion}`} />
              <Info label={t.lblCurrentUser} value={device.currentUser || t.statusUnassigned} />
              <Info label={t.lblUptime} value={device.uptime} />
              <Info label={t.lblLastHeartbeat} value={device.lastSeen} />
            </div>
          </section>

          <section className="panel tags-panel">
            <div className="panel-heading" style={{ background: '#f8fafc', borderBottom: '1px solid var(--line)' }}>
              <div>
                <h2>{t.adminDataTitle}</h2>
                <p>{t.adminDataSubtitle}</p>
              </div>
              <Button icon={isEditingAdmin ? <X size={14} /> : <Settings size={14} />} onClick={() => setIsEditingAdmin(!isEditingAdmin)}>
                {isEditingAdmin ? t.btnCancel : t.btnEdit}
              </Button>
            </div>
            <div style={{ padding: '16px 21px' }}>
              {isEditingAdmin ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  <div>
                    <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>{t.lblDisplayName}</label>
                    <input className="text-input" style={{ width: '100%' }} value={adminForm.name} onChange={(e) => setAdminForm({ ...adminForm, name: e.target.value })} />
                  </div>
                  <div>
                    <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>{t.lblInventoryNumber}</label>
                    <input className="text-input" style={{ width: '100%' }} value={adminForm.inventoryNumber} onChange={(e) => setAdminForm({ ...adminForm, inventoryNumber: e.target.value })} />
                  </div>
                  <div>
                    <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>{t.lblResponsiblePerson}</label>
                    <input className="text-input" style={{ width: '100%' }} value={adminForm.responsible} onChange={(e) => setAdminForm({ ...adminForm, responsible: e.target.value })} />
                  </div>
                  <div>
                    <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>{t.lblPhysicalLocation}</label>
                    <input className="text-input" style={{ width: '100%' }} value={adminForm.location} onChange={(e) => setAdminForm({ ...adminForm, location: e.target.value })} />
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '6px' }}>
                    <label className="switch">
                      <input type="checkbox" checked={adminForm.maintenance} onChange={(e) => setAdminForm({ ...adminForm, maintenance: e.target.checked })} />
                      <span />
                    </label>
                    <span style={{ fontSize: '11px' }}>{t.lblMaintenanceToggle}</span>
                  </div>
                  <Button primary icon={<Save size={14} />} onClick={handleSaveAdmin}>{t.btnSave}</Button>
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                  <div><span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblInventoryNumber}</span><strong style={{ display: 'block', fontSize: '12px' }}>{device.inventoryNumber || '—'}</strong></div>
                  <div><span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblResponsiblePerson}</span><strong style={{ display: 'block', fontSize: '12px' }}>{device.responsible || t.statusUnassigned}</strong></div>
                  <div><span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblPhysicalLocation}</span><strong style={{ display: 'block', fontSize: '12px' }}>{device.location || '—'}</strong></div>
                  <div><span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblTags}</span><div className="tags" style={{ padding: '6px 0 0' }}>{device.tags && device.tags.length ? device.tags.map((tg) => <span key={tg}><Tag size={12} />{tg}</span>) : <span className="muted-text" style={{ fontSize: '10px' }}>Нет тегов</span>}</div></div>
                </div>
              )}
            </div>
          </section>
        </div>
      )}

      {/* Tab 2: Monitoring */}
      {tab === 'Monitoring' && <Monitoring device={device} />}

      {/* Tab 3: Hardware */}
      {tab === 'Hardware' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <div className="panel" style={{ padding: '18px 21px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: '#f8fafc' }}>
            <div>
              <h2 style={{ margin: 0, fontSize: '14px' }}>{t.hwBaselineTitle}</h2>
              <p style={{ margin: '4px 0 0', fontSize: '11px', color: 'var(--muted)' }}>
                {t.hwBaselineSubtitle} ({baseline?.collectedAt || 'Live'})
              </p>
            </div>
            <Button primary icon={<ShieldCheck size={15} />} onClick={handleAcceptBaseline}>
              {t.btnAcceptBaseline}
            </Button>
          </div>

          <div className="detail-grid">
            <section className="panel">
              <div className="panel-heading">
                <div><h2>{t.hwCpuRamTitle}</h2><p>{t.hwCpuRamSubtitle}</p></div>
                <Cpu size={18} className="heading-icon" />
              </div>
              <div style={{ padding: '0 21px 18px' }}>
                <div style={{ padding: '10px 0', borderBottom: '1px solid var(--line)' }}>
                  <span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblCpuModel}</span>
                  <strong style={{ display: 'block', fontSize: '12px' }}>{baseline?.cpuSummary || 'CPU Data Scanning...'}</strong>
                </div>
                <div style={{ padding: '10px 0' }}>
                  <span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblRamInstalled}</span>
                  <div style={{ marginTop: '8px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {baseline?.rawComponents?.ram?.modules ? (
                      baseline.rawComponents.ram.modules.map((m: any) => (
                        <div key={m.slot} style={{ background: '#f8fafc', padding: '8px 12px', borderRadius: '6px', fontSize: '11px' }}>
                          <strong>{m.slot}: {m.size_gb} GB</strong> · {m.manufacturer} · Serial: <code className="mono">{m.serial}</code>
                        </div>
                      ))
                    ) : (
                      <div style={{ background: '#f8fafc', padding: '8px 12px', borderRadius: '6px', fontSize: '11px' }}>
                        <strong>RAM: {baseline?.ramTotalGb || 0} GB</strong>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </section>

            <section className="panel">
              <div className="panel-heading">
                <div><h2>{t.hwMotherboardBiosTitle}</h2><p>{t.hwMotherboardBiosSubtitle}</p></div>
                <HardDrive size={18} className="heading-icon" />
              </div>
              <div style={{ padding: '0 21px 18px' }}>
                <div style={{ padding: '10px 0', borderBottom: '1px solid var(--line)' }}>
                  <span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblMotherboard}</span>
                  <strong style={{ display: 'block', fontSize: '12px' }}>{baseline?.motherboardSummary || '—'}</strong>
                </div>
                <div style={{ padding: '10px 0', borderBottom: '1px solid var(--line)' }}>
                  <span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblBiosFirmware}</span>
                  <strong style={{ display: 'block', fontSize: '12px' }}>{baseline?.biosVersion ? `v${baseline.biosVersion}` : '—'}</strong>
                </div>
                <div style={{ padding: '10px 0' }}>
                  <span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t.lblStorageDisks}</span>
                  <div style={{ marginTop: '8px', background: '#f8fafc', padding: '8px 12px', borderRadius: '6px', fontSize: '11px' }}>
                    <strong>{baseline?.storageSummary || 'Disks detected'}</strong>
                  </div>
                </div>
              </div>
            </section>
          </div>
        </div>
      )}

      {/* Tab 4: Hardware History */}
      {tab === 'Hardware History' && (
        <section className="panel table-panel">
          <div className="panel-heading">
            <div>
              <h2>{t.hwDriftTitle}</h2>
              <p>{t.hwDriftSubtitle}</p>
            </div>
          </div>
          <div style={{ padding: '0 21px 20px' }}>
            {hwChanges.length === 0 ? (
              <div className="empty-state" style={{ padding: '24px', textAlign: 'center', color: 'var(--muted)', fontSize: '12px' }}>
                {t.hwNoDrift}
              </div>
            ) : (
              hwChanges.map((chg) => (
                <div
                  key={chg.id}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '14px 0',
                    borderTop: '1px solid var(--line)',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div className={`problem-icon ${chg.severity.toLowerCase()}`}>
                      {chg.severity === 'Critical' ? <AlertTriangle size={16} /> : <HardDrive size={16} />}
                    </div>
                    <div>
                      <strong style={{ fontSize: '12px' }}>{chg.componentType}: {chg.oldValue} → {chg.newValue}</strong>
                      <span style={{ display: 'block', fontSize: '10px', color: 'var(--muted)', marginTop: '3px' }}>
                        {t.hwDetectedAt}: {chg.detectedAt} · {t.bulkModalStatus}: <strong>{chg.status}</strong>
                      </span>
                    </div>
                  </div>
                  {chg.status === 'OPEN' && (
                    <Button primary icon={<Check size={14} />} onClick={handleAcceptBaseline}>
                      {t.btnAcceptBaseline}
                    </Button>
                  )}
                </div>
              ))
            )}
          </div>
        </section>
      )}

      {/* Tab 5: Power Controls */}
      {tab === 'Power' && <PowerPanel device={device} notify={notify} />}

      {/* Tab 6: Automation */}
      {tab === 'Automation' && <Automation notify={notify} />}

      {/* Tab 7: Credentials */}
      {tab === 'Credentials' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <div className="panel" style={{ padding: '18px 21px', background: '#f8fafc' }}>
            <h2 style={{ margin: 0, fontSize: '14px' }}>{t.credTitle}</h2>
            <p style={{ margin: '4px 0 0', fontSize: '11px', color: 'var(--muted)' }}>
              {t.credSubtitle}
            </p>
          </div>
          {credentials.length === 0 ? (
            <div className="empty-state" style={{ padding: '24px', textAlign: 'center', color: 'var(--muted)', fontSize: '12px' }}>
              Нет настроенных профилей учетных записей.
            </div>
          ) : (
            <div className="detail-grid">
              {credentials.map((cred) => (
                <section className="panel" key={cred.id}>
                  <div className="panel-heading">
                    <div>
                      <h2>{cred.profileType}</h2>
                      <p>{t.thUser}: <strong>{cred.username}</strong></p>
                    </div>
                    <span className={`status-pill ${cred.testStatus === 'SUCCESS' ? 'success' : 'warning'}`}>
                      {cred.testStatus === 'SUCCESS' ? t.statusSuccess : cred.testStatus}
                    </span>
                  </div>
                  <div style={{ padding: '0 21px 18px' }}>
                    <p style={{ fontSize: '11px', color: 'var(--muted)' }}>
                      {cred.testMessage || t.credConfiguredDesc}
                    </p>
                    <Button icon={<UserCheck size={14} />} onClick={() => handleTestCredential(cred.id)}>
                      {t.btnTestCredentials}
                    </Button>
                  </div>
                </section>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 8: Individual Alert Policy */}
      {tab === 'Alert Policy' && (
        <section className="panel">
          <div className="panel-heading" style={{ background: '#f8fafc', borderBottom: '1px solid var(--line)' }}>
            <div>
              <h2>{t.policyTitle}</h2>
              <p>{t.policySubtitle}</p>
            </div>
            <Button primary onClick={() => notify(t.policySave)}>{t.btnSave}</Button>
          </div>
          <div style={{ padding: '20px 21px' }}>
            <div style={{ display: 'flex', gap: '24px', marginBottom: '20px' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
                <input type="radio" name="policy" checked={adminForm.alertPolicyType === 'FULL'} onChange={() => setAdminForm({ ...adminForm, alertPolicyType: 'FULL' })} />
                <strong>{t.policyFull}</strong>
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
                <input type="radio" name="policy" checked={adminForm.alertPolicyType === 'HARDWARE'} onChange={() => setAdminForm({ ...adminForm, alertPolicyType: 'HARDWARE' })} />
                <strong>{t.policyHardwareOnly}</strong>
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
                <input type="radio" name="policy" checked={adminForm.alertPolicyType === 'CUSTOM'} onChange={() => setAdminForm({ ...adminForm, alertPolicyType: 'CUSTOM' })} />
                <strong>{t.policyCustom}</strong>
              </label>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px', borderTop: '1px solid var(--line)', paddingTop: '18px' }}>
              <div>
                <strong style={{ fontSize: '11px', textTransform: 'uppercase', color: 'var(--muted)', display: 'block', marginBottom: '8px' }}>{t.policyAvailTitle}</strong>
                {['PC offline', 'Agent offline', 'Failed WoL', 'Failed startup', 'Failed shutdown', 'Unexpected reboot'].map((item) => (
                  <label key={item} style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '6px 0', fontSize: '11px' }}>
                    <input type="checkbox" defaultChecked={adminForm.alertPolicyType !== 'HARDWARE'} />
                    <span>{item}</span>
                  </label>
                ))}
              </div>
              <div>
                <strong style={{ fontSize: '11px', textTransform: 'uppercase', color: 'var(--muted)', display: 'block', marginBottom: '8px' }}>{t.policyHwTitle}</strong>
                {['RAM changed', 'CPU changed', 'GPU changed', 'Disk added/removed', 'Motherboard changed', 'BIOS changed', 'Network adapter changed'].map((item) => (
                  <label key={item} style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '6px 0', fontSize: '11px' }}>
                    <input type="checkbox" defaultChecked />
                    <span>{item}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Tab 9: Audit History */}
      {tab === 'Audit History' && <AuditLog compact targetId={device.id} />}
    </>
  );
}

function Info({ label, value, mono = false }: { label: string; value: string; mono?: boolean }) {
  return (
    <div className="info-item">
      <span>{label}</span>
      <strong className={mono ? 'mono' : ''}>{value}</strong>
    </div>
  );
}

// -------------------------------------------------------------
// Power Controls & Modal
// -------------------------------------------------------------
function PowerPanel({ device, notify }: { device: Device; notify: (message: string) => void }) {
  const { t } = useLanguage();
  const [confirm, setConfirm] = useState<string>();

  const handleExecute = async () => {
    if (!confirm) return;
    if (confirm === 'Wake') {
      await powerApi.wake(device.id);
    } else if (confirm === 'Reboot') {
      await powerApi.reboot(device.id);
    } else if (confirm === 'Shutdown') {
      await powerApi.shutdown(device.id, false);
    } else if (confirm === 'Force shutdown') {
      await powerApi.shutdown(device.id, true);
    }
    notify(`${confirm}: ${device.name}`);
    setConfirm(undefined);
  };

  return (
    <>
      <div className="power-grid">
        <div className="panel power-card">
          <div className="power-orb"><Power size={24} /></div>
          <h2>{t.powerOperations}</h2>
          <p>{t.powerOperationsDesc}</p>
          <div className="power-buttons">
            <Button primary icon={<Zap size={15} />} onClick={() => setConfirm('Wake')}>
              {t.wakeWoL}
            </Button>
            <Button icon={<RefreshCw size={15} />} onClick={() => setConfirm('Reboot')}>
              {t.reboot}
            </Button>
            <Button icon={<Power size={15} />} onClick={() => setConfirm('Shutdown')}>
              {t.shutdown}
            </Button>
            <Button danger icon={<AlertTriangle size={15} />} onClick={() => setConfirm('Force shutdown')}>
              {t.forceShutdown}
            </Button>
          </div>
        </div>

        <div className="panel operation-card">
          <div className="panel-heading">
            <div><h2>{t.recentPowerOperations}</h2><p>{device.name}</p></div>
            <Terminal size={18} className="heading-icon" />
          </div>
          <div className="operation-row">
            <span className="operation-ok"><Check size={13} /></span>
            <div><strong>{t.wakeWoL}</strong><small>{t.executedBy} SCHEDULER</small></div>
            <time>Ready</time>
          </div>
        </div>
      </div>

      {confirm && (
        <div className="modal-backdrop">
          <div className="confirm-modal">
            <div className="confirm-icon"><AlertTriangle size={23} /></div>
            <h2>{t.modalConfirmTitle}: {confirm} {device.name}?</h2>
            <p>
              {confirm === 'Force shutdown'
                ? t.modalForceWarn
                : t.modalNormalWarn}
            </p>
            <div className="modal-actions">
              <Button onClick={() => setConfirm(undefined)}>{t.btnCancel}</Button>
              <Button primary danger={confirm === 'Force shutdown'} onClick={handleExecute}>
                {t.btnConfirm}
              </Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

function Automation({ notify }: { notify: (message: string) => void }) {
  const { t } = useLanguage();
  return (
    <section className="panel automation-panel">
      <div className="panel-heading">
        <div>
          <h2>{t.autoTitle}</h2>
          <p>{t.autoSubtitle}</p>
        </div>
        <label className="switch"><input type="checkbox" defaultChecked /><span /></label>
      </div>
      <div className="setting-row">
        <div><strong>{t.autoMorningRoutine}</strong><span>{t.autoMorningDesc}</span></div>
        <select defaultValue="5"><option value="5">5 мин таймаут</option><option value="10">10 мин</option></select>
      </div>
      <div className="setting-row">
        <div><strong>{t.autoEveningPolicy}</strong><span>{t.autoEveningDesc}</span></div>
        <select defaultValue="graceful"><option value="graceful">{t.autoGracefulWithForce}</option><option value="force">{t.autoImmediateForce}</option></select>
      </div>
      <div className="setting-row">
        <div><strong>{t.autoLogoffSessions}</strong><span>{t.autoLogoffDesc}</span></div>
        <label className="switch"><input type="checkbox" defaultChecked /><span /></label>
      </div>
      <div className="automation-footer">
        <span><ShieldCheck size={15} /> {t.autoRulesActive}</span>
        <Button primary onClick={() => notify(t.saveAutoRules)}>{t.btnSave}</Button>
      </div>
    </section>
  );
}

// -------------------------------------------------------------
// Agent Downloads & Preconfigured Generator Page
// -------------------------------------------------------------
function AgentsPage({ notify }: { notify: (message: string) => void }) {
  const { t } = useLanguage();
  const [builds, setBuilds] = useState<AgentBuild[]>([]);
  const [serverUrl, setServerUrl] = useState(window.location.origin);
  const [targetGroup, setTargetGroup] = useState('General');
  const [token, setToken] = useState('WM-7F4K-29MZ-8A21');
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    agentsApi.listBuilds().then(setBuilds);
  }, []);

  const handleGenerateNewToken = async () => {
    setGenerating(true);
    try {
      const tok = await agentsApi.generateToken();
      setToken(tok.token);
      notify(t.btnGenerateToken);
    } catch {
      notify(t.btnGenerateToken);
    } finally {
      setGenerating(false);
    }
  };

  const handleDownloadInstaller = (osType: 'windows' | 'linux') => {
    const url = agentsApi.getInstallerScriptUrl(serverUrl, token, targetGroup, osType);
    window.open(url, '_blank');
    notify(`${t.btnDownload}: ${osType.toUpperCase()}`);
  };

  return (
    <>
      <PageHeader
        eyebrow={t.agentsEyebrow}
        title={t.agentsTitle}
        description={t.agentsSubtitle}
      />

      <section className="panel" style={{ marginBottom: '24px', padding: '24px' }}>
        <div className="panel-heading" style={{ padding: '0 0 16px' }}>
          <div>
            <h2>{t.agentsGenTitle}</h2>
            <p>{t.agentsGenSubtitle}</p>
          </div>
          <Button icon={<RefreshCw size={14} className={generating ? 'spin' : ''} />} onClick={handleGenerateNewToken}>
            {t.btnGenerateToken}
          </Button>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr 1fr', gap: '16px', marginBottom: '20px' }}>
          <div>
            <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>{t.lblServerUrl}</label>
            <input className="text-input" style={{ width: '100%' }} value={serverUrl} onChange={(e) => setServerUrl(e.target.value)} />
          </div>
          <div>
            <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>{t.lblTargetGroup}</label>
            <select style={{ width: '100%' }} value={targetGroup} onChange={(e) => setTargetGroup(e.target.value)}>
              <option value="General">General</option>
              <option value="Office">Office</option>
              <option value="Warehouse">Warehouse</option>
            </select>
          </div>
          <div>
            <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>{t.lblEnrollmentToken}</label>
            <input className="text-input mono" style={{ width: '100%', fontWeight: 600 }} value={token} readOnly />
          </div>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <Button primary icon={<Download size={15} />} onClick={() => handleDownloadInstaller('windows')}>
            {t.btnDownloadWindows}
          </Button>
          <Button icon={<Download size={15} />} onClick={() => handleDownloadInstaller('linux')}>
            {t.btnDownloadLinux}
          </Button>
        </div>
      </section>

      <section className="panel table-panel">
        <div className="panel-heading">
          <div>
            <h2>{t.agentsBuildsTitle}</h2>
            <p>{t.agentsBuildsSubtitle}</p>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>{t.thPlatform}</th>
                <th>{t.thArchitecture}</th>
                <th>{t.thPackageFormat}</th>
                <th>{t.thBuildDate}</th>
                <th>{t.thSha256}</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {builds.map((b) => (
                <tr key={b.id}>
                  <td><strong>{b.platform}</strong></td>
                  <td><span className="group-text">{b.architecture}</span></td>
                  <td><span className="status-pill open">{b.packageType}</span></td>
                  <td className="muted-text">{b.buildDate}</td>
                  <td className="mono" style={{ fontSize: '9px' }}>{b.sha256.substring(0, 24)}...</td>
                  <td>
                    <Button icon={<Download size={13} />} onClick={() => { window.open(b.downloadUrl, '_blank'); notify(`${t.btnDownload}: ${b.filename}`); }}>
                      {t.btnDownload}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}

// -------------------------------------------------------------
// Other Sections: Monitoring, Alerts, Groups, Schedules, Users, Roles, Audit, Settings
// -------------------------------------------------------------
function Monitoring({ device }: { device?: Device }) {
  const { t } = useLanguage();
  return (
    <>
      <PageHeader
        eyebrow={t.monEyebrow}
        title={device ? `${device.name} — ${t.tabMonitoring}` : t.monTitleFleet}
        description={device ? t.monDescFleet : t.monDescFleet}
        actions={<Button icon={<RefreshCw size={15} />}>{t.btnRefresh}</Button>}
      />
      <div className="monitor-cards">
        <div className="monitor-card">
          <Cpu size={17} />
          <span>{t.monAvgCpu}</span>
          <strong>{device ? `${device.cpu}%` : '0%'}</strong>
          <small><span className="trend-neutral">— 0%</span> {t.monVsLastHour}</small>
        </div>
        <div className="monitor-card">
          <Database size={17} />
          <span>{t.monAvgRam}</span>
          <strong>{device ? `${device.ram}%` : '0%'}</strong>
          <small><span className="trend-neutral">— 0%</span> {t.monVsLastHour}</small>
        </div>
        <div className="monitor-card">
          <Network size={17} />
          <span>{t.monNetworkTraffic}</span>
          <strong>0 <small>MB/s</small></strong>
          <small><span className="trend-neutral">— 0%</span> {t.monVsLastHour}</small>
        </div>
        <div className="monitor-card">
          <Clock3 size={17} />
          <span>{t.monFleetUptime}</span>
          <strong>100%</strong>
          <small><span className="trend-up">↑ 0%</span></small>
        </div>
      </div>

      <section className="panel chart-panel">
        <div className="panel-heading">
          <div><h2>{t.monChartTitle}</h2><p>{device ? device.name : t.workspaceName}</p></div>
          <div className="chart-legend">
            <span><i className="blue-line" />{t.thCpu}</span>
            <span><i className="green-line" />{t.thRam}</span>
            <span><i className="orange-line" />Network</span>
          </div>
        </div>
        <div className="chart">
          <div className="y-axis"><span>100%</span><span>75%</span><span>50%</span><span>25%</span><span>0%</span></div>
          <div className="chart-area">
            <div className="grid-lines">{[1, 2, 3, 4].map((i) => <i key={i} />)}</div>
            <svg viewBox="0 0 800 240" preserveAspectRatio="none">
              <ChartLine data={monitoringSeries.map((p) => p.cpu)} color="#5b8def" />
              <ChartLine data={monitoringSeries.map((p) => p.ram)} color="#39b98a" />
              <ChartLine data={monitoringSeries.map((p) => p.network)} color="#e9a74d" />
            </svg>
            <div className="x-axis">{monitoringSeries.map((p) => <span key={p.label}>{p.label}</span>)}</div>
          </div>
        </div>
      </section>
    </>
  );
}

function ChartLine({ data, color }: { data: number[]; color: string }) {
  const points = data.length ? data.map((val, idx) => `${(idx / (data.length - 1)) * 800},${220 - val * 1.9}`).join(' ') : '0,220 800,220';
  return <polyline points={points} fill="none" stroke={color} strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />;
}

function Alerts({ notify }: { notify: (message: string) => void }) {
  const { t } = useLanguage();
  const [items, setItems] = useState<Alert[]>([]);
  const [query, setQuery] = useState('');

  const load = () => alertsApi.list().then(setItems);
  useEffect(() => { load(); }, []);

  const handleAcknowledge = async (id: string) => {
    await alertsApi.acknowledge(id);
    notify(t.btnAcknowledge);
    load();
  };

  const handleResolve = async (id: string) => {
    await alertsApi.resolve(id, 'Resolved by administrator');
    notify(t.btnResolve);
    load();
  };

  const filtered = items.filter((a) => `${a.type} ${a.device} ${a.description}`.toLowerCase().includes(query.toLowerCase()));

  return (
    <>
      <PageHeader
        eyebrow={t.alertEyebrow}
        title={t.alertTitle}
        description={t.alertSubtitle}
        actions={
          items.length > 0 ? (
            <Button icon={<Check size={15} />} onClick={() => alertsApi.acknowledgeAll().then(() => { notify(t.btnAcknowledgeAll); load(); })}>
              {t.btnAcknowledgeAll}
            </Button>
          ) : undefined
        }
      />

      <div className="alert-summary">
        <div>
          <span className="alert-summary-icon critical"><AlertTriangle size={17} /></span>
          <div><strong>{items.filter((a) => a.severity === 'Critical' && a.state !== 'Resolved').length}</strong><span>{t.statusCritical}</span></div>
        </div>
        <div>
          <span className="alert-summary-icon warning"><Bell size={17} /></span>
          <div><strong>{items.filter((a) => a.severity === 'Warning' && a.state !== 'Resolved').length}</strong><span>{t.statusWarning}</span></div>
        </div>
        <div>
          <span className="alert-summary-icon info"><CircleHelp size={17} /></span>
          <div><strong>{items.filter((a) => a.severity === 'Info' && a.state !== 'Resolved').length}</strong><span>{t.statusInfo}</span></div>
        </div>
        <div className="summary-spacer" />
        <span className="pulse-dot" /> {t.alertRealtimeActive}
      </div>

      <section className="panel table-panel">
        <div className="panel-heading table-heading">
          <div><h2>{t.alertTitle}</h2><p>{filtered.length} total</p></div>
          <div className="table-tools">
            <div className="search"><Search size={15} /><input placeholder={t.alertSearchPlaceholder} value={query} onChange={(e) => setQuery(e.target.value)} /></div>
          </div>
        </div>
        {filtered.length === 0 ? (
          <div className="empty-state" style={{ padding: '36px', textAlign: 'center', color: 'var(--muted)', fontSize: '13px' }}>
            <Check size={28} style={{ color: '#39b98a', margin: '0 auto 8px' }} />
            <div>Нет активных оповещений. Все рабочие станции работают стабильно.</div>
          </div>
        ) : (
          <div className="alert-list">
            {filtered.map((alert) => (
              <div className="alert-row" key={alert.id}>
                <div className={`problem-icon ${alert.severity.toLowerCase()}`}>
                  {alert.severity === 'Critical' ? <AlertTriangle size={16} /> : <Bell size={16} />}
                </div>
                <div className="alert-main">
                  <div>
                    <strong>{alert.type}</strong>
                    <StatusPill status={alert.state} />
                  </div>
                  <span>{alert.description}</span>
                  <small>{alert.device} · {alert.time}</small>
                </div>
                {alert.state === 'Open' ? (
                  <button className="row-action" onClick={() => handleAcknowledge(alert.id)}>{t.btnAcknowledge}</button>
                ) : alert.state === 'Acknowledged' ? (
                  <button className="row-action" onClick={() => handleResolve(alert.id)}>{t.btnResolve}</button>
                ) : (
                  <span className="muted-text" style={{ fontSize: '10px' }}>{t.statusResolved}</span>
                )}
              </div>
            ))}
          </div>
        )}
      </section>
    </>
  );
}

// -------------------------------------------------------------
// Groups Page with Interactive Modal
// -------------------------------------------------------------
function Groups({ notify, onSelectGroup }: { notify: (message: string) => void; onSelectGroup: () => void }) {
  const { t } = useLanguage();
  const [groups, setGroups] = useState<Group[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [name, setName] = useState('');
  const [desc, setDesc] = useState('');
  const [color, setColor] = useState('blue');

  const load = () => groupsApi.list().then(setGroups);
  useEffect(() => { load(); }, []);

  const handleCreate = async () => {
    if (!name.trim()) return;
    try {
      await groupsApi.create({ name, description: desc, color });
      notify(`Группа «${name}» создана.`);
      setShowModal(false);
      setName('');
      setDesc('');
      load();
    } catch (e: any) {
      notify(`Ошибка: ${e.message}`);
    }
  };

  return (
    <>
      <PageHeader
        eyebrow={t.groupsEyebrow}
        title={t.groupsTitle}
        description={t.groupsSubtitle}
        actions={<Button primary icon={<Database size={15} />} onClick={() => setShowModal(true)}>{t.btnCreateGroup}</Button>}
      />
      <div className="group-grid">
        {groups.map((group) => (
          <section className="panel group-card" key={group.name}>
            <div className={`group-hero ${group.color || 'blue'}`}>
              <div className="group-symbol"><Server size={20} /></div>
            </div>
            <div className="group-body">
              <div className="group-title">
                <div><h2>{group.name}</h2><p>{group.description}</p></div>
                <span>{group.deviceCount}</span>
              </div>
              <div className="group-info">
                <span><Monitor size={14} /> {group.deviceCount} {t.groupWorkstationsCount}</span>
                <span><Clock3 size={14} /> {t.groupScheduledPower}</span>
              </div>
              <Button onClick={onSelectGroup}>{t.btnViewWorkstations} <ChevronRight size={14} /></Button>
            </div>
          </section>
        ))}
      </div>

      {showModal && (
        <div className="modal-backdrop">
          <div className="confirm-modal" style={{ width: '460px' }}>
            <div className="panel-heading" style={{ padding: '0 0 16px' }}>
              <div><h2>{t.btnCreateGroup}</h2></div>
              <button className="small-icon" onClick={() => setShowModal(false)}><X size={17} /></button>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Название группы</label>
                <input className="text-input" style={{ width: '100%' }} value={name} onChange={(e) => setName(e.target.value)} placeholder="Например: Бухгалтерия, Склад, Отдел продаж" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Описание</label>
                <input className="text-input" style={{ width: '100%' }} value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Краткое назначение группы" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Цветовая метка</label>
                <select style={{ width: '100%' }} value={color} onChange={(e) => setColor(e.target.value)}>
                  <option value="blue">Синий (Blue)</option>
                  <option value="green">Зеленый (Green)</option>
                  <option value="orange">Оранжевый (Orange)</option>
                  <option value="purple">Фиолетовый (Purple)</option>
                  <option value="slate">Серый (Slate)</option>
                </select>
              </div>
            </div>
            <div className="modal-actions" style={{ marginTop: '20px' }}>
              <Button onClick={() => setShowModal(false)}>{t.btnCancel}</Button>
              <Button primary onClick={handleCreate}>{t.btnCreate}</Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

// -------------------------------------------------------------
// Schedules Page with Interactive Modal
// -------------------------------------------------------------
function Schedules({ notify }: { notify: (message: string) => void }) {
  const { t } = useLanguage();
  const [items, setItems] = useState<Schedule[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [name, setName] = useState('');
  const [action, setAction] = useState('Wake');
  const [time, setTime] = useState('07:50');
  const [days, setDays] = useState('Mon – Fri');
  const [target, setTarget] = useState('General');

  const load = () => schedulesApi.list().then(setItems);
  useEffect(() => { load(); }, []);

  const handleCreate = async () => {
    if (!name.trim()) return;
    try {
      await schedulesApi.create({ name, action, time, days, target, description: `Scheduled ${action}` });
      notify(`Расписание «${name}» создано.`);
      setShowModal(false);
      setName('');
      load();
    } catch (e: any) {
      notify(`Ошибка: ${e.message}`);
    }
  };

  const handleRunNow = async (id: string) => {
    await schedulesApi.runNow(id);
    notify(t.btnRunNow);
    load();
  };

  const handleToggleSkip = async (id: string) => {
    await schedulesApi.toggleSkip(id);
    notify(t.btnSkipNext);
    load();
  };

  return (
    <>
      <PageHeader
        eyebrow={t.schedEyebrow}
        title={t.schedTitle}
        description={t.schedSubtitle}
        actions={<Button primary icon={<Clock3 size={15} />} onClick={() => setShowModal(true)}>{t.btnCreateSchedule}</Button>}
      />
      <div className="schedule-layout">
        <div className="schedule-list">
          {items.length === 0 ? (
            <div className="empty-state" style={{ padding: '36px', textAlign: 'center', color: 'var(--muted)', fontSize: '13px', background: 'var(--card)', borderRadius: '12px', border: '1px solid var(--line)' }}>
              <Clock3 size={32} style={{ color: 'var(--muted)', margin: '0 auto 8px' }} />
              <div>Расписания пока не созданы. Нажмите «Создать расписание», чтобы настроить утренний WoL или вечернее выключение.</div>
            </div>
          ) : (
            items.map((schedule) => (
              <div className={`schedule-item ${!schedule.enabled ? 'disabled' : ''}`} key={schedule.id}>
                <div className="schedule-time">
                  <strong>{schedule.time}</strong>
                  <span>{schedule.days}</span>
                </div>
                <div className="schedule-line" />
                <div className="schedule-content">
                  <div>
                    <h3>{schedule.name}</h3>
                    <span>{schedule.description}</span>
                  </div>
                  <div className="schedule-meta">
                    <span className="action-badge">{schedule.action}</span>
                    <span><Server size={13} /> {schedule.target}</span>
                    <span><Clock3 size={13} /> {schedule.timezone}</span>
                    {schedule.skipNextRun && <span style={{ color: '#d95b5b', fontWeight: 600 }}>{t.schedSkippingNext}</span>}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: '6px' }}>
                  <Button icon={<Zap size={13} />} onClick={() => handleRunNow(schedule.id)}>{t.btnRunNow}</Button>
                  <Button icon={<Clock3 size={13} />} onClick={() => handleToggleSkip(schedule.id)}>
                    {schedule.skipNextRun ? t.btnUnskip : t.btnSkipNext}
                  </Button>
                </div>
              </div>
            ))
          )}
        </div>

        <aside className="panel week-preview">
          <div className="panel-heading">
            <div><h2>{t.schedTimelineTitle}</h2><p>Europe/Moscow</p></div>
            <Clock3 size={18} className="heading-icon" />
          </div>
          <div className="week-days">
            {['ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС'].map((day, i) => (
              <div key={`${day}${i}`} className={i < 5 ? 'active' : ''}>{day}</div>
            ))}
          </div>
          <div className="timeline">
            <div><span>07:50</span><i className="wake-dot" /><strong>{t.schedMorningWoL}</strong></div>
            <div><span>08:00</span><i className="check-dot" /><strong>{t.schedVerifyReady}</strong></div>
            <div><span>22:00</span><i className="shutdown-dot" /><strong>{t.schedEveningShutdown}</strong></div>
            <div><span>22:10</span><i className="force-dot" /><strong>{t.schedForceFallback}</strong></div>
          </div>
        </aside>
      </div>

      {showModal && (
        <div className="modal-backdrop">
          <div className="confirm-modal" style={{ width: '480px' }}>
            <div className="panel-heading" style={{ padding: '0 0 16px' }}>
              <div><h2>{t.btnCreateSchedule}</h2></div>
              <button className="small-icon" onClick={() => setShowModal(false)}><X size={17} /></button>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Название</label>
                <input className="text-input" style={{ width: '100%' }} value={name} onChange={(e) => setName(e.target.value)} placeholder="Например: Утренний старт отдела продаж" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Действие</label>
                <select style={{ width: '100%' }} value={action} onChange={(e) => setAction(e.target.value)}>
                  <option value="Wake">Включение (Wake-on-LAN)</option>
                  <option value="Shutdown">Плановое выключение (Shutdown)</option>
                  <option value="Force Shutdown">Принудительное выключение (Force Shutdown)</option>
                  <option value="Reboot">Перезагрузка (Reboot)</option>
                </select>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Время</label>
                  <input className="text-input" style={{ width: '100%' }} value={time} onChange={(e) => setTime(e.target.value)} placeholder="07:50" />
                </div>
                <div>
                  <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Дни недели</label>
                  <input className="text-input" style={{ width: '100%' }} value={days} onChange={(e) => setDays(e.target.value)} placeholder="Mon – Fri" />
                </div>
              </div>
            </div>
            <div className="modal-actions" style={{ marginTop: '20px' }}>
              <Button onClick={() => setShowModal(false)}>{t.btnCancel}</Button>
              <Button primary onClick={handleCreate}>{t.btnCreate}</Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

// -------------------------------------------------------------
// Users Page with Interactive Modal
// -------------------------------------------------------------
function UsersPage({ notify }: { notify: (message: string) => void }) {
  const { t } = useLanguage();
  const [items, setItems] = useState<ManagedUser[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [username, setUsername] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [selectedRoleId, setSelectedRoleId] = useState('');

  const load = () => {
    usersApi.list().then(setItems);
    rolesApi.list().then((r) => {
      setRoles(r);
      if (r.length && !selectedRoleId) setSelectedRoleId(r[0].id);
    });
  };
  useEffect(() => { load(); }, []);

  const handleCreate = async () => {
    if (!username.trim() || !password.trim()) return;
    try {
      await usersApi.create({
        username,
        displayName: displayName || username,
        email: email || `${username}@workstation.local`,
        password,
        roleIds: selectedRoleId ? [selectedRoleId] : []
      });
      notify(`Пользователь @${username} создан.`);
      setShowModal(false);
      setUsername('');
      setDisplayName('');
      setEmail('');
      setPassword('');
      load();
    } catch (e: any) {
      notify(`Ошибка: ${e.message}`);
    }
  };

  return (
    <>
      <PageHeader
        eyebrow={t.usersEyebrow}
        title={t.usersTitle}
        description={t.usersSubtitle}
        actions={<Button primary icon={<UserPlus size={15} />} onClick={() => setShowModal(true)}>{t.btnAddUser}</Button>}
      />
      <section className="panel table-panel">
        <div className="user-list">
          {items.map((user) => (
            <div className="user-row" key={user.id}>
              <div className="user-avatar">{user.displayName.split(' ').map((n) => n[0]).join('')}</div>
              <div className="user-main">
                <strong>{user.displayName}</strong>
                <span>@{user.username} · {user.email}</span>
              </div>
              <StatusPill status={user.role} />
              <span className="scope"><ShieldCheck size={14} /> {user.scope}</span>
              <span className={`enabled ${user.enabled ? 'yes' : 'no'}`}><i />{user.enabled ? t.statusEnabled : t.statusDisabled}</span>
              <span className="muted-text">{user.lastLogin}</span>
            </div>
          ))}
        </div>
      </section>

      {showModal && (
        <div className="modal-backdrop">
          <div className="confirm-modal" style={{ width: '480px' }}>
            <div className="panel-heading" style={{ padding: '0 0 16px' }}>
              <div><h2>{t.btnAddUser}</h2></div>
              <button className="small-icon" onClick={() => setShowModal(false)}><X size={17} /></button>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Логин (Username)</label>
                <input className="text-input" style={{ width: '100%' }} value={username} onChange={(e) => setUsername(e.target.value)} placeholder="ivan.ivanov" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Отображаемое имя (ФИО)</label>
                <input className="text-input" style={{ width: '100%' }} value={displayName} onChange={(e) => setDisplayName(e.target.value)} placeholder="Иван Иванов" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Email</label>
                <input className="text-input" style={{ width: '100%' }} value={email} onChange={(e) => setEmail(e.target.value)} placeholder="ivan@workstation.local" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Пароль</label>
                <input className="text-input" type="password" style={{ width: '100%' }} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Роль доступа</label>
                <select style={{ width: '100%' }} value={selectedRoleId} onChange={(e) => setSelectedRoleId(e.target.value)}>
                  {roles.map((r) => (
                    <option key={r.id} value={r.id}>{r.name} ({r.isSystem ? 'Системная' : 'Пользовательская'})</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="modal-actions" style={{ marginTop: '20px' }}>
              <Button onClick={() => setShowModal(false)}>{t.btnCancel}</Button>
              <Button primary onClick={handleCreate}>{t.btnCreate}</Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

// -------------------------------------------------------------
// Roles Page with Interactive Modal
// -------------------------------------------------------------
function Roles({ notify }: { notify: (message: string) => void }) {
  const { t } = useLanguage();
  const [roles, setRoles] = useState<Role[]>([]);
  const [permissions, setPermissions] = useState<Permission[]>([]);
  const [selectedRole, setSelectedRole] = useState<string>('Administrator');
  const [showModal, setShowModal] = useState(false);
  const [newRoleName, setNewRoleName] = useState('');
  const [newRoleDesc, setNewRoleDesc] = useState('');
  const [newRoleScope, setNewRoleScope] = useState('all');

  const load = () => {
    rolesApi.list().then((r) => {
      setRoles(r);
      if (r.length && !selectedRole) setSelectedRole(r[0].name);
    });
    rolesApi.listPermissions().then(setPermissions);
  };
  useEffect(() => { load(); }, []);

  const handleCreateRole = async () => {
    if (!newRoleName.trim()) return;
    try {
      await rolesApi.create({
        name: newRoleName,
        description: newRoleDesc,
        scopeType: newRoleScope as 'all' | 'groups' | 'devices',
        permissionIds: ['devices.view', 'devices.wake', 'monitoring.view']
      });
      notify(`Роль «${newRoleName}» создана.`);
      setShowModal(false);
      setNewRoleName('');
      setNewRoleDesc('');
      load();
    } catch (e: any) {
      notify(`Ошибка: ${e.message}`);
    }
  };

  return (
    <>
      <PageHeader
        eyebrow={t.rolesEyebrow}
        title={t.rolesTitle}
        description={t.rolesSubtitle}
        actions={<Button primary icon={<ShieldCheck size={15} />} onClick={() => setShowModal(true)}>{t.btnCreateCustomRole}</Button>}
      />
      <div className="roles-grid">
        <section className="panel role-list">
          <div className="panel-heading"><div><h2>{t.rolesTitle}</h2></div></div>
          {roles.map((role) => (
            <div
              className={`role-card ${selectedRole === role.name ? 'active' : ''}`}
              key={role.name}
              onClick={() => setSelectedRole(role.name)}
              style={{ cursor: 'pointer' }}
            >
              <div className={`role-icon ${role.isSystem ? 'blue' : 'green'}`}><ShieldCheck size={18} /></div>
              <div>
                <strong>{role.name}</strong>
                <span>{role.userCount} {t.thUser.toLowerCase()} · {t.rolesScopeDesc}: {role.scopeType.toUpperCase()} ({role.scopeTarget || 'All'})</span>
              </div>
              <ChevronRight size={16} className="muted-icon" />
            </div>
          ))}
        </section>

        <section className="panel permission-panel">
          <div className="panel-heading">
            <div>
              <h2>{selectedRole}</h2>
              <p>{t.rolesRbacDesc}</p>
            </div>
            <Button primary onClick={() => notify(t.btnSaveRole)}>{t.btnSave}</Button>
          </div>
          <div className="permissions">
            {permissions.map((perm) => (
              <label key={perm.id}>
                <input type="checkbox" defaultChecked={selectedRole === 'Super Admin' || perm.id.includes('view') || (selectedRole.includes('Operator') && perm.id.includes('devices'))} />
                <span>{perm.id} ({perm.name})</span>
              </label>
            ))}
          </div>
        </section>
      </div>

      {showModal && (
        <div className="modal-backdrop">
          <div className="confirm-modal" style={{ width: '480px' }}>
            <div className="panel-heading" style={{ padding: '0 0 16px' }}>
              <div><h2>{t.btnCreateCustomRole}</h2></div>
              <button className="small-icon" onClick={() => setShowModal(false)}><X size={17} /></button>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Название роли</label>
                <input className="text-input" style={{ width: '100%' }} value={newRoleName} onChange={(e) => setNewRoleName(e.target.value)} placeholder="Например: Дежурный инженер" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Описание</label>
                <input className="text-input" style={{ width: '100%' }} value={newRoleDesc} onChange={(e) => setNewRoleDesc(e.target.value)} placeholder="Назначение и полномочия" />
              </div>
              <div>
                <label style={{ fontSize: '10px', color: 'var(--muted)', display: 'block', marginBottom: '4px' }}>Область видимости (Scope)</label>
                <select style={{ width: '100%' }} value={newRoleScope} onChange={(e) => setNewRoleScope(e.target.value)}>
                  <option value="all">Все рабочие станции (All Devices)</option>
                  <option value="groups">Выбранные группы (Selected Groups)</option>
                  <option value="devices">Выбранные компьютеры (Selected Devices)</option>
                </select>
              </div>
            </div>
            <div className="modal-actions" style={{ marginTop: '20px' }}>
              <Button onClick={() => setShowModal(false)}>{t.btnCancel}</Button>
              <Button primary onClick={handleCreateRole}>{t.btnCreate}</Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

function AuditLog({ compact = false, targetId }: { compact?: boolean; targetId?: string }) {
  const { t } = useLanguage();
  const [items, setItems] = useState<AuditEntry[]>([]);
  useEffect(() => { auditApi.list().then(setItems); }, []);
  const filtered = targetId ? items.filter((it) => it.target === targetId || it.target.includes(targetId)) : items;

  return (
    <>
      {!compact && (
        <PageHeader
          eyebrow={t.auditEyebrow}
          title={t.auditTitle}
          description={t.auditSubtitle}
          actions={<Button icon={<ArrowDownToLine size={15} />} onClick={() => window.open(auditApi.exportCsvUrl)}>{t.btnExportCsv}</Button>}
        />
      )}
      <section className="panel table-panel">
        <div className="audit-list">
          <div className="audit-head">
            <span>{t.thTimestamp}</span>
            <span>{t.thUser}</span>
            <span>{t.thSource}</span>
            <span>{t.thAction}</span>
            <span>{t.thTarget}</span>
            <span>{t.thResult}</span>
            <span>{t.thDetails}</span>
          </div>
          {filtered.length === 0 ? (
            <div className="empty-state" style={{ padding: '36px', textAlign: 'center', color: 'var(--muted)', fontSize: '12px' }}>
              Журнал аудита пуст.
            </div>
          ) : (
            filtered.map((entry) => (
              <div className="audit-row" key={entry.id}>
                <span className="muted-text">{entry.timestamp}</span>
                <strong>{entry.user}</strong>
                <span className="status-pill open">{entry.source}</span>
                <span className="action-code">{entry.action}</span>
                <span>{entry.target}</span>
                <StatusPill status={entry.result} />
                <span className="muted-text audit-detail">{entry.details}</span>
              </div>
            ))
          )}
        </div>
      </section>
    </>
  );
}

function SettingsPage({ notify }: { notify: (message: string) => void }) {
  const { language, setLanguage, t } = useLanguage();
  const [settings, setSettings] = useState<SystemSettings>({
    workspaceName: 'Northstar Ops',
    defaultTimezone: 'Europe/Moscow',
    maintenanceModeSuppressAlerts: true,
    maintenanceModeSuppressSchedules: true,
    realtimeUpdatesEnabled: true,
    metricsRetentionDays: 30,
    auditRetentionDays: 365,
    telegramBotToken: '',
    telegramBotEnabled: false,
  });
  const [testChatId, setTestChatId] = useState('');

  useEffect(() => { settingsApi.get().then(setSettings); }, []);

  const handleSave = async () => {
    await settingsApi.update(settings);
    notify(t.saveSettings);
  };

  const handleTestTelegram = async () => {
    if (!testChatId) {
      notify('Please enter a Telegram Chat ID');
      return;
    }
    try {
      await settingsApi.testTelegram(testChatId);
      notify(t.settingTelegramTest);
    } catch (e: any) {
      notify(`Telegram error: ${e.message}`);
    }
  };

  return (
    <>
      <PageHeader eyebrow={t.settingsEyebrow} title={t.settingsTitle} description={t.settingsSubtitle} />
      <div className="settings-layout">
        <aside className="panel settings-nav">
          <button className="active"><Settings size={16} /> {t.tabGeneralPrefs}</button>
          <button><Bell size={16} /> {t.tabNotifications}</button>
          <button><ShieldCheck size={16} /> {t.tabSecurity}</button>
          <button><Database size={16} /> {t.tabDataRetention}</button>
        </aside>

        <section className="panel settings-content">
          <div className="panel-heading"><div><h2>{t.tabGeneralPrefs}</h2></div></div>
          
          {/* Language Selector in User Settings */}
          <div className="setting-row" style={{ background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '8px', padding: '14px 16px' }}>
            <div>
              <strong style={{ color: '#166534', fontSize: '13px' }}>{t.settingLanguage}</strong>
              <span>{t.settingLanguageDesc}</span>
            </div>
            <select
              style={{ fontWeight: 600, padding: '8px 14px', borderRadius: '6px', borderColor: '#86efac' }}
              value={language}
              onChange={(e) => {
                const newLang = e.target.value as 'ru' | 'en';
                setLanguage(newLang);
                notify(newLang === 'ru' ? 'Язык интерфейса изменен на Русский' : 'Interface language set to English');
              }}
            >
              <option value="ru">🇷🇺 Русский (Russian)</option>
              <option value="en">🇬🇧 English (US/UK)</option>
            </select>
          </div>

          <div className="setting-row">
            <div><strong>{t.settingWorkspaceName}</strong><span>{t.settingWorkspaceNameDesc}</span></div>
            <input className="text-input" value={settings.workspaceName} onChange={(e) => setSettings({ ...settings, workspaceName: e.target.value })} />
          </div>
          <div className="setting-row">
            <div><strong>{t.settingDefaultTimezone}</strong><span>{t.settingDefaultTimezoneDesc}</span></div>
            <select value={settings.defaultTimezone} onChange={(e) => setSettings({ ...settings, defaultTimezone: e.target.value })}>
              <option value="Europe/Moscow">Europe/Moscow (UTC+3)</option>
              <option value="Europe/Berlin">Europe/Berlin (UTC+1)</option>
              <option value="UTC">UTC</option>
              <option value="America/New_York">America/New_York (EST)</option>
            </select>
          </div>
          <div className="setting-row">
            <div><strong>{t.settingTelegramEnabled}</strong><span>{t.settingTelegramEnabledDesc}</span></div>
            <label className="switch">
              <input type="checkbox" checked={settings.telegramBotEnabled} onChange={(e) => setSettings({ ...settings, telegramBotEnabled: e.target.checked })} />
              <span />
            </label>
          </div>
          <div className="setting-row">
            <div><strong>{t.settingTelegramToken}</strong><span>{t.settingTelegramTokenDesc}</span></div>
            <input className="text-input" placeholder="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11" value={settings.telegramBotToken || ''} onChange={(e) => setSettings({ ...settings, telegramBotToken: e.target.value })} />
          </div>
          <div className="setting-row">
            <div><strong>{t.settingTelegramTest}</strong><span>{t.settingTelegramTestDesc}</span></div>
            <div style={{ display: 'flex', gap: '8px' }}>
              <input className="text-input" placeholder="Chat ID (e.g. 123456789)" value={testChatId} onChange={(e) => setTestChatId(e.target.value)} />
              <Button icon={<Send size={14} />} onClick={handleTestTelegram}>{t.btnTest}</Button>
            </div>
          </div>
          <div className="settings-footer">
            <Button primary onClick={handleSave}>{t.saveSettings}</Button>
          </div>
        </section>
      </div>
    </>
  );
}

export default App;
