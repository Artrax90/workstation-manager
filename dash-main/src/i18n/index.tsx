import React, { createContext, useContext, useState, ReactNode } from 'react';

export type Language = 'ru' | 'en';

export interface Translations {
  // Navigation
  navDashboard: string;
  navDevices: string;
  navDeviceDetail: string;
  navGroups: string;
  navSchedules: string;
  navMonitoring: string;
  navAlerts: string;
  navAgents: string;
  navUsers: string;
  navRoles: string;
  navAuditLog: string;
  navSettings: string;
  navGroupOperations: string;
  navGroupAdministration: string;

  // Sidebar & Topbar
  brandTitle: string;
  brandSubtitle: string;
  workspaceLabel: string;
  workspaceName: string;
  backendConnected: string;
  live: string;
  superAdmin: string;
  signOut: string;
  allEnginesOperational: string;
  toggleTheme: string;
  notifications: string;

  // Common Buttons & Actions
  btnSave: string;
  btnCancel: string;
  btnEdit: string;
  btnDelete: string;
  btnCreate: string;
  btnExportCsv: string;
  btnRefresh: string;
  btnClose: string;
  btnConfirm: string;
  btnBack: string;
  btnTest: string;
  btnDownload: string;
  btnRunNow: string;
  btnSkipNext: string;
  btnUnskip: string;
  btnAcknowledge: string;
  btnAcknowledgeAll: string;
  btnResolve: string;
  btnAcceptBaseline: string;
  btnTestCredentials: string;
  btnRetryFailed: string;
  btnQuickWakeAll: string;
  btnEnrollWorkstation: string;
  btnGenerateToken: string;

  // Power Actions
  wakeWoL: string;
  reboot: string;
  shutdown: string;
  forceShutdown: string;
  powerControls: string;
  powerOperations: string;
  powerOperationsDesc: string;
  recentPowerOperations: string;
  executedBy: string;

  // Statuses
  statusOn: string;
  statusOff: string;
  statusError: string;
  statusOnline: string;
  statusOffline: string;
  statusHealthy: string;
  statusWarning: string;
  statusCritical: string;
  statusInfo: string;
  statusOpen: string;
  statusAcknowledged: string;
  statusResolved: string;
  statusSuccess: string;
  statusFailed: string;
  statusPending: string;
  statusRunning: string;
  statusCompleted: string;
  statusEnabled: string;
  statusDisabled: string;
  statusMaintenance: string;
  statusUnassigned: string;

  // Dashboard
  dashEyebrow: string;
  dashGreeting: string;
  dashSubtitle: string;
  statTotalWorkstations: string;
  statTotalFoot: string;
  statOnlineReady: string;
  statOnlineFoot: string;
  statPoweredOff: string;
  statPoweredFoot: string;
  statProblemsAlerts: string;
  statProblemsFoot: string;
  statActiveSessions: string;
  statActiveFoot: string;
  statOutdatedAgents: string;
  statOutdatedFoot: string;
  dashProblemsTitle: string;
  dashProblemsSubtitle: string;
  dashFleetTitle: string;
  dashFleetSubtitle: string;
  dashFleetOnline: string;
  dashFleetOffline: string;
  dashFleetProblems: string;
  dashLiveStreaming: string;
  dashLiveTableTitle: string;
  dashLiveTableSubtitle: string;
  dashSearchPlaceholder: string;

  // Devices & Table
  devicesEyebrow: string;
  devicesTitle: string;
  devicesSubtitle: string;
  devicesSearchPlaceholder: string;
  thPower: string;
  thWorkstation: string;
  thGroup: string;
  thIp: string;
  thMac: string;
  thResponsible: string;
  thCpu: string;
  thRam: string;
  thAgent: string;
  thLastHeartbeat: string;
  bulkSelectedCount: string;
  bulkWakeSelected: string;
  bulkModalTitle: string;
  bulkModalStatus: string;
  loadingWorkstations: string;

  // Device Detail
  backToFleet: string;
  detailEyebrow: string;
  detailLastSeen: string;
  tabOverview: string;
  tabMonitoring: string;
  tabHardware: string;
  tabHardwareHistory: string;
  tabPower: string;
  tabAutomation: string;
  tabCredentials: string;
  tabAlertPolicy: string;
  tabAuditHistory: string;

  // Overview Tab
  autoDataTitle: string;
  autoDataSubtitle: string;
  adminDataTitle: string;
  adminDataSubtitle: string;
  lblHostname: string;
  lblIpAddress: string;
  lblMacAddress: string;
  lblOs: string;
  lblAgentVersion: string;
  lblCurrentUser: string;
  lblUptime: string;
  lblLastHeartbeat: string;
  lblDisplayName: string;
  lblInventoryNumber: string;
  lblResponsiblePerson: string;
  lblPhysicalLocation: string;
  lblMaintenanceToggle: string;
  lblTags: string;
  saveAdminData: string;

  // Hardware Tab
  hwBaselineTitle: string;
  hwBaselineSubtitle: string;
  hwCpuRamTitle: string;
  hwCpuRamSubtitle: string;
  hwMotherboardBiosTitle: string;
  hwMotherboardBiosSubtitle: string;
  lblCpuModel: string;
  lblRamInstalled: string;
  lblMotherboard: string;
  lblBiosFirmware: string;
  lblStorageDisks: string;
  hwDriftTitle: string;
  hwDriftSubtitle: string;
  hwNoDrift: string;
  hwDetectedAt: string;

  // Power Modal
  modalConfirmTitle: string;
  modalForceWarn: string;
  modalNormalWarn: string;

  // Automation Tab
  autoTitle: string;
  autoSubtitle: string;
  autoMorningRoutine: string;
  autoMorningDesc: string;
  autoEveningPolicy: string;
  autoEveningDesc: string;
  autoLogoffSessions: string;
  autoLogoffDesc: string;
  autoGracefulWithForce: string;
  autoImmediateForce: string;
  autoRulesActive: string;
  saveAutoRules: string;

  // Credentials Tab
  credTitle: string;
  credSubtitle: string;
  credConfiguredDesc: string;

  // Alert Policy Tab
  policyTitle: string;
  policySubtitle: string;
  policyFull: string;
  policyHardwareOnly: string;
  policyCustom: string;
  policyAvailTitle: string;
  policyHwTitle: string;
  policySave: string;

  // Monitoring Page
  monEyebrow: string;
  monTitleFleet: string;
  monDescFleet: string;
  monAvgCpu: string;
  monAvgRam: string;
  monNetworkTraffic: string;
  monFleetUptime: string;
  monChartTitle: string;
  monVsLastHour: string;

  // Alerts Page
  alertEyebrow: string;
  alertTitle: string;
  alertSubtitle: string;
  alertSearchPlaceholder: string;
  alertRealtimeActive: string;

  // Groups Page
  groupsEyebrow: string;
  groupsTitle: string;
  groupsSubtitle: string;
  btnCreateGroup: string;
  groupWorkstationsCount: string;
  groupScheduledPower: string;
  btnViewWorkstations: string;

  // Schedules Page
  schedEyebrow: string;
  schedTitle: string;
  schedSubtitle: string;
  btnCreateSchedule: string;
  schedMorningWoL: string;
  schedVerifyReady: string;
  schedEveningShutdown: string;
  schedForceFallback: string;
  schedSkippingNext: string;
  schedTimelineTitle: string;

  // Agents Page
  agentsEyebrow: string;
  agentsTitle: string;
  agentsSubtitle: string;
  agentsGenTitle: string;
  agentsGenSubtitle: string;
  lblServerUrl: string;
  lblTargetGroup: string;
  lblEnrollmentToken: string;
  btnDownloadWindows: string;
  btnDownloadLinux: string;
  agentsBuildsTitle: string;
  agentsBuildsSubtitle: string;
  thPlatform: string;
  thArchitecture: string;
  thPackageFormat: string;
  thBuildDate: string;
  thSha256: string;

  // Users & Roles
  usersEyebrow: string;
  usersTitle: string;
  usersSubtitle: string;
  btnAddUser: string;
  rolesEyebrow: string;
  rolesTitle: string;
  rolesSubtitle: string;
  btnCreateCustomRole: string;
  rolesScopeDesc: string;
  rolesRbacDesc: string;
  btnSaveRole: string;

  // Audit Log
  auditEyebrow: string;
  auditTitle: string;
  auditSubtitle: string;
  thTimestamp: string;
  thUser: string;
  thSource: string;
  thAction: string;
  thTarget: string;
  thResult: string;
  thDetails: string;

  // Settings Page
  settingsEyebrow: string;
  settingsTitle: string;
  settingsSubtitle: string;
  tabGeneralPrefs: string;
  tabNotifications: string;
  tabSecurity: string;
  tabDataRetention: string;
  settingWorkspaceName: string;
  settingWorkspaceNameDesc: string;
  settingDefaultTimezone: string;
  settingDefaultTimezoneDesc: string;
  settingLanguage: string;
  settingLanguageDesc: string;
  settingTelegramEnabled: string;
  settingTelegramEnabledDesc: string;
  settingTelegramToken: string;
  settingTelegramTokenDesc: string;
  settingTelegramTest: string;
  settingTelegramTestDesc: string;
  saveSettings: string;
}

export const translations: Record<Language, Translations> = {
  ru: {
    // Navigation
    navDashboard: 'Панель управления',
    navDevices: 'Устройства',
    navDeviceDetail: 'Карточка устройства',
    navGroups: 'Группы',
    navSchedules: 'Расписания',
    navMonitoring: 'Мониторинг',
    navAlerts: 'Оповещения',
    navAgents: 'Агенты',
    navUsers: 'Пользователи',
    navRoles: 'Роли и права',
    navAuditLog: 'Журнал аудита',
    navSettings: 'Настройки',
    navGroupOperations: 'Операции',
    navGroupAdministration: 'Администрирование',

    // Sidebar & Topbar
    brandTitle: 'workstation',
    brandSubtitle: 'manager',
    workspaceLabel: 'РАБОЧАЯ ОБЛАСТЬ',
    workspaceName: 'Northstar Ops',
    backendConnected: 'Сервер подключен',
    live: 'ОНЛАЙН',
    superAdmin: 'Супер-администратор',
    signOut: 'Выйти из системы',
    allEnginesOperational: 'Все службы работают штатно',
    toggleTheme: 'Сменить тему',
    notifications: 'Оповещения',

    // Common Buttons & Actions
    btnSave: 'Сохранить',
    btnCancel: 'Отмена',
    btnEdit: 'Редактировать',
    btnDelete: 'Удалить',
    btnCreate: 'Создать',
    btnExportCsv: 'Экспорт в CSV',
    btnRefresh: 'Обновить',
    btnClose: 'Закрыть',
    btnConfirm: 'Подтвердить',
    btnBack: 'Назад',
    btnTest: 'Проверить',
    btnDownload: 'Скачать',
    btnRunNow: 'Запустить сейчас',
    btnSkipNext: 'Пропустить следующий',
    btnUnskip: 'Отменить пропуск',
    btnAcknowledge: 'Подтвердить',
    btnAcknowledgeAll: 'Подтвердить все',
    btnResolve: 'Закрыть инцидент',
    btnAcceptBaseline: 'Принять текущую конфигурацию как эталон',
    btnTestCredentials: 'Проверить учетные данные',
    btnRetryFailed: 'Повторить сбойные',
    btnQuickWakeAll: 'Разбудить все ПК',
    btnEnrollWorkstation: 'Зарегистрировать ПК',
    btnGenerateToken: 'Сгенерировать новый токен',

    // Power Actions
    wakeWoL: 'Включить (WoL)',
    reboot: 'Перезагрузить',
    shutdown: 'Выключить',
    forceShutdown: 'Принудительное выключение',
    powerControls: 'Управление питанием',
    powerOperations: 'Операции электропитания',
    powerOperationsDesc: 'Отправка пакетов Wake-on-LAN и команд выключения. Все операции логируются в журнал аудита.',
    recentPowerOperations: 'Последние операции питания',
    executedBy: 'Выполнено',

    // Statuses
    statusOn: 'Включен',
    statusOff: 'Выключен',
    statusError: 'Ошибка',
    statusOnline: 'В сети',
    statusOffline: 'Не в сети',
    statusHealthy: 'Исправен',
    statusWarning: 'Предупреждение',
    statusCritical: 'Критический',
    statusInfo: 'Информация',
    statusOpen: 'Открыт',
    statusAcknowledged: 'Подтвержден',
    statusResolved: 'Решен',
    statusSuccess: 'Успешно',
    statusFailed: 'Сбой',
    statusPending: 'В очереди',
    statusRunning: 'Выполняется',
    statusCompleted: 'Завершено',
    statusEnabled: 'Включено',
    statusDisabled: 'Отключено',
    statusMaintenance: 'ОБСЛУЖИВАНИЕ',
    statusUnassigned: 'Не назначен',

    // Dashboard
    dashEyebrow: 'ОБЗОР ПАРКА ПК',
    dashGreeting: 'Добрый день, Alex',
    dashSubtitle: 'Единый центр управления жизненным циклом и аппаратной целостностью рабочих станций.',
    statTotalWorkstations: 'Всего рабочих станций',
    statTotalFoot: 'В 4 рабочих группах',
    statOnlineReady: 'В сети и готовы к работе',
    statOnlineFoot: 'от общего парка ПК',
    statPoweredOff: 'Выключены',
    statPoweredFoot: 'Режим ожидания / ночь',
    statProblemsAlerts: 'Проблемы и алерты',
    statProblemsFoot: 'Требуется внимание админа',
    statActiveSessions: 'Активные RDP сессии',
    statActiveFoot: 'Защищенные сессии',
    statOutdatedAgents: 'Устаревшие агенты',
    statOutdatedFoot: 'Обнаружена v0.9.4',
    dashProblemsTitle: 'Требуют внимания и изменения комплектующих',
    dashProblemsSubtitle: 'Критический дрейф конфигурации и алерты доступности',
    dashFleetTitle: 'Состояние электропитания парка',
    dashFleetSubtitle: 'Физическое распределение в реальном времени',
    dashFleetOnline: 'В сети',
    dashFleetOffline: 'Выключены',
    dashFleetProblems: 'Проблемы',
    dashLiveStreaming: 'Прямая трансляция телеметрии',
    dashLiveTableTitle: 'Парк рабочих станций в реальном времени',
    dashLiveTableSubtitle: 'Физические компьютеры на Windows и Linux',
    dashSearchPlaceholder: 'Поиск компьютеров...',

    // Devices & Table
    devicesEyebrow: 'ИНВЕНТАРИЗАЦИЯ ФЛОТА',
    devicesTitle: 'Рабочие станции',
    devicesSubtitle: 'Управление жизненным циклом, Wake-on-LAN и контроль изменений комплектующих.',
    devicesSearchPlaceholder: 'Поиск по имени, хосту, IP, MAC или инвентарному номеру...',
    thPower: 'Питание',
    thWorkstation: 'Рабочая станция',
    thGroup: 'Группа',
    thIp: 'IP-адрес',
    thMac: 'MAC-адрес',
    thResponsible: 'Ответственный',
    thCpu: 'ЦП',
    thRam: 'Память',
    thAgent: 'Агент',
    thLastHeartbeat: 'Последний сигнал',
    bulkSelectedCount: 'компьютеров выбрано',
    bulkWakeSelected: 'Разбудить выбранные',
    bulkModalTitle: 'Массовая операция',
    bulkModalStatus: 'Статус',
    loadingWorkstations: 'Загрузка списка компьютеров...',

    // Device Detail
    backToFleet: 'Назад к списку рабочих станций',
    detailEyebrow: 'ФИЗИЧЕСКАЯ РАБОЧАЯ СТАНЦИЯ',
    detailLastSeen: 'Был в сети',
    tabOverview: 'Обзор',
    tabMonitoring: 'Мониторинг',
    tabHardware: 'Оборудование',
    tabHardwareHistory: 'История оборудования',
    tabPower: 'Питание',
    tabAutomation: 'Автоматизация',
    tabCredentials: 'Учетные записи',
    tabAlertPolicy: 'Политика оповещений',
    tabAuditHistory: 'Журнал аудита',

    // Overview Tab
    autoDataTitle: 'Автоматически собранные данные (Agent)',
    autoDataSubtitle: 'Неизменяемые данные по «железу» и ОС, переданные Агентом (Read-Only)',
    adminDataTitle: 'Административные метаданные',
    adminDataSubtitle: 'Настраиваются администратором парка компьютеров',
    lblHostname: 'Сетевое имя (Hostname)',
    lblIpAddress: 'IP-адрес',
    lblMacAddress: 'MAC-адрес',
    lblOs: 'Операционная система',
    lblAgentVersion: 'Версия агента',
    lblCurrentUser: 'Текущий вошедший пользователь',
    lblUptime: 'Время непрерывной работы (Uptime)',
    lblLastHeartbeat: 'Последний сигнал (Heartbeat)',
    lblDisplayName: 'Отображаемое имя ПК',
    lblInventoryNumber: 'Инвентарный номер',
    lblResponsiblePerson: 'Ответственное лицо',
    lblPhysicalLocation: 'Физическое расположение',
    lblMaintenanceToggle: 'Режим обслуживания (подавлять выключение и алерты)',
    lblTags: 'Теги и метки',
    saveAdminData: 'Сохранить административные данные',

    // Hardware Tab
    hwBaselineTitle: 'Эталонный снимок оборудования (Baseline)',
    hwBaselineSubtitle: 'Снимок зафиксирован. Система автоматически сверяет текущую конфигурацию с эталоном.',
    hwCpuRamTitle: 'Процессор и модули оперативной памяти',
    hwCpuRamSubtitle: 'Ядра ЦП и детальная информация по слотам RAM',
    hwMotherboardBiosTitle: 'Материнская плата, BIOS и накопители',
    hwMotherboardBiosSubtitle: 'Серийные номера комплектующих и версии прошивок',
    lblCpuModel: 'Модель процессора',
    lblRamInstalled: 'Установленные модули памяти (RAM)',
    lblMotherboard: 'Материнская плата',
    lblBiosFirmware: 'Прошивка BIOS / UEFI',
    lblStorageDisks: 'Накопители данных (SSD / HDD)',
    hwDriftTitle: 'Хронология изменений комплектующих',
    hwDriftSubtitle: 'Записи автоматического сравнения и обнаруженные отклонения',
    hwNoDrift: 'Изменений не обнаружено. Все комплектующие соответствуют эталону.',
    hwDetectedAt: 'Обнаружено',

    // Power Modal
    modalConfirmTitle: 'Подтвердите действие',
    modalForceWarn: 'Компьютер выключится немедленно без сохранения несохраненных данных приложений.',
    modalNormalWarn: 'Вы уверены, что хотите отправить команду управления на этот компьютер?',

    // Automation Tab
    autoTitle: 'Автоматизация жизненного цикла и сторожевой таймер',
    autoSubtitle: 'Правила автоматического управления питанием и сессиями',
    autoMorningRoutine: 'Утренний сценарий запуска',
    autoMorningDesc: 'Ожидание сигнала агента после отправки пакета Wake-on-LAN.',
    autoEveningPolicy: 'Вечерняя политика выключения',
    autoEveningDesc: 'Мягкое выключение с автоматическим принудительным завершением при сбое.',
    autoLogoffSessions: 'Авто-завершение неактивных сессий',
    autoLogoffDesc: 'Завершать отключенные сессии RDP перед выключением.',
    autoGracefulWithForce: 'Мягкое с принудительным Fallback',
    autoImmediateForce: 'Немедленное принудительное выключение',
    autoRulesActive: 'Правила автоматизации активны',
    saveAutoRules: 'Сохранить правила автоматизации',

    // Credentials Tab
    credTitle: 'Профили выполнения (Зашифрованы AES-256)',
    credSubtitle: 'Учетные записи ОС (SYSTEM, LOCAL_USER, LOCAL_ADMIN) для задач. Пароли не хранятся в открытом виде.',
    credConfiguredDesc: 'Настроен для выполнения локальных системных операций.',

    // Alert Policy Tab
    policyTitle: 'Индивидуальная политика оповещений ПК',
    policySubtitle: 'Настройка триггеров алертов для данного компьютера',
    policyFull: 'Полная (Все события)',
    policyHardwareOnly: 'Только оборудование',
    policyCustom: 'Выборочная настройка',
    policyAvailTitle: 'Оповещения доступности',
    policyHwTitle: 'Оповещения об оборудовании',
    policySave: 'Сохранить политику',

    // Monitoring Page
    monEyebrow: 'МОНИТОРИНГ',
    monTitleFleet: 'Телеметрия флота',
    monDescFleet: 'Прямая трансляция метрик утилизации ресурсов физических компьютеров.',
    monAvgCpu: 'Средняя загрузка ЦП',
    monAvgRam: 'Среднее исп. памяти',
    monNetworkTraffic: 'Сетевой трафик',
    monFleetUptime: 'Доступность парка',
    monChartTitle: 'Использование ресурсов (за последние 8 часов)',
    monVsLastHour: 'к прошлому часу',

    // Alerts Page
    alertEyebrow: 'ОПЕРАЦИИ',
    alertTitle: 'Центр оповещений и инцидентов',
    alertSubtitle: 'Контроль изменений комплектующих, сбоев электропитания и доступности.',
    alertSearchPlaceholder: 'Поиск оповещений...',
    alertRealtimeActive: 'Движок оповещений активен',

    // Groups Page
    groupsEyebrow: 'СТРУКТУРА ПАРКА',
    groupsTitle: 'Группы компьютеров',
    groupsSubtitle: 'Организация рабочих станций по подразделениям и локациям.',
    btnCreateGroup: 'Создать группу',
    groupWorkstationsCount: 'физических рабочих станций',
    groupScheduledPower: 'Автоматическое расписание питания',
    btnViewWorkstations: 'Просмотреть компьютеры',

    // Schedules Page
    schedEyebrow: 'АВТОМАТИЗАЦИЯ ЖИЗНЕННОГО ЦИКЛА',
    schedTitle: 'Расписания и сценарии',
    schedSubtitle: 'Утреннее включение Wake-on-LAN и вечернее гарантированное выключение.',
    btnCreateSchedule: 'Создать расписание',
    schedMorningWoL: 'Утреннее включение (Wake-on-LAN)',
    schedVerifyReady: 'Проверка готовности и оборудования',
    schedEveningShutdown: 'Вечернее плановое выключение',
    schedForceFallback: 'Принудительное выключение при зависании',
    schedSkippingNext: '[ПРОПУСК СЛЕДУЮЩЕГО ЗАПУСКА]',
    schedTimelineTitle: 'Хронология жизненного цикла',

    // Agents Page
    agentsEyebrow: 'ДИСТРИБУЦИЯ АГЕНТА',
    agentsTitle: 'Загрузка и подключение Агентов',
    agentsSubtitle: 'Развертывание нативного фонового сервиса (без GUI) на Windows и Linux ПК.',
    agentsGenTitle: 'Генератор преднастроенного инсталлятора',
    agentsGenSubtitle: 'Скачайте готовый скрипт установки с предустановленным адресом сервера и токеном.',
    lblServerUrl: 'URL сервера Workstation Manager',
    lblTargetGroup: 'Целевая группа компьютеров',
    lblEnrollmentToken: 'Одноразовый токен регистрации',
    btnDownloadWindows: 'Скачать Windows инсталлятор (.bat + Служба)',
    btnDownloadLinux: 'Скачать Linux инсталлятор (.sh + systemd)',
    agentsBuildsTitle: 'Доступные нативные сборки (Движок Go v1.0.0)',
    agentsBuildsSubtitle: 'Подписанные бинарные файлы и пакеты для корпоративного развертывания',
    thPlatform: 'Платформа',
    thArchitecture: 'Архитектура',
    thPackageFormat: 'Формат пакета',
    thBuildDate: 'Дата сборки',
    thSha256: 'Контрольная сумма SHA-256',

    // Users & Roles
    usersEyebrow: 'УПРАВЛЕНИЕ ДОСТУПОМ',
    usersTitle: 'Справочник пользователей',
    usersSubtitle: 'Управление учетными записями администраторов и операторов с разграничением прав.',
    btnAddUser: 'Добавить пользователя',
    rolesEyebrow: 'НАСТРОЙКА RBAC',
    rolesTitle: 'Роли и матрица прав',
    rolesSubtitle: 'Системные роли и создание пользовательских ролей с гранулярными правами и Scopes.',
    btnCreateCustomRole: 'Создать пользовательскую роль',
    rolesScopeDesc: 'Область действия',
    rolesRbacDesc: 'Применение матрицы RBAC в Web UI, REST API и Telegram Bot',
    btnSaveRole: 'Сохранить роль',

    // Audit Log
    auditEyebrow: 'БЕЗОПАСНОСТЬ И КОМПЛАЕНС',
    auditTitle: 'Журнал аудита',
    auditSubtitle: 'Неизменяемый журнал действий. Пароли никогда не записываются в открытом виде.',
    thTimestamp: 'Время',
    thUser: 'Пользователь',
    thSource: 'Источник',
    thAction: 'Действие',
    thTarget: 'Объект',
    thResult: 'Результат',
    thDetails: 'Детали',

    // Settings Page
    settingsEyebrow: 'СИСТЕМА',
    settingsTitle: 'Настройки и интеграции',
    settingsSubtitle: 'Параметры рабочей области, Telegram Бот, язык интерфейса и хранение данных.',
    tabGeneralPrefs: 'Основные настройки',
    tabNotifications: 'Каналы уведомлений',
    tabSecurity: 'Безопасность и пароли',
    tabDataRetention: 'Хранение данных',
    settingWorkspaceName: 'Название рабочей области',
    settingWorkspaceNameDesc: 'Отображается в заголовках консоли и отчетах.',
    settingDefaultTimezone: 'Часовой пояс по умолчанию',
    settingDefaultTimezoneDesc: 'Используется для утреннего WoL и вечернего выключения.',
    settingLanguage: 'Язык интерфейса / UI Language',
    settingLanguageDesc: 'Выберите предпочитаемый язык отображения (Русский / English).',
    settingTelegramEnabled: 'Интеграция с Telegram Ботом',
    settingTelegramEnabledDesc: 'Второй интерактивный интерфейс управления и рассылка критических алертов.',
    settingTelegramToken: 'Токен Telegram Bot API',
    settingTelegramTokenDesc: 'Получен от @BotFather.',
    settingTelegramTest: 'Проверка отправки в Telegram',
    settingTelegramTestDesc: 'Отправка тестового сообщения на ваш Telegram Chat ID.',
    saveSettings: 'Сохранить настройки',
  },
  en: {
    // Navigation
    navDashboard: 'Dashboard',
    navDevices: 'Devices',
    navDeviceDetail: 'Device Detail',
    navGroups: 'Groups',
    navSchedules: 'Schedules',
    navMonitoring: 'Monitoring',
    navAlerts: 'Alerts',
    navAgents: 'Agents',
    navUsers: 'Users',
    navRoles: 'Roles & Permissions',
    navAuditLog: 'Audit Log',
    navSettings: 'Settings',
    navGroupOperations: 'Operations',
    navGroupAdministration: 'Administration',

    // Sidebar & Topbar
    brandTitle: 'workstation',
    brandSubtitle: 'manager',
    workspaceLabel: 'WORKSPACE',
    workspaceName: 'Northstar Ops',
    backendConnected: 'Backend connected',
    live: 'LIVE',
    superAdmin: 'Super Admin',
    signOut: 'Sign out',
    allEnginesOperational: 'All engines operational',
    toggleTheme: 'Toggle theme',
    notifications: 'Notifications',

    // Common Buttons & Actions
    btnSave: 'Save',
    btnCancel: 'Cancel',
    btnEdit: 'Edit',
    btnDelete: 'Delete',
    btnCreate: 'Create',
    btnExportCsv: 'Export CSV',
    btnRefresh: 'Refresh',
    btnClose: 'Close',
    btnConfirm: 'Confirm',
    btnBack: 'Back',
    btnTest: 'Test',
    btnDownload: 'Download',
    btnRunNow: 'Run Now',
    btnSkipNext: 'Skip Next',
    btnUnskip: 'Unskip',
    btnAcknowledge: 'Acknowledge',
    btnAcknowledgeAll: 'Acknowledge all',
    btnResolve: 'Resolve',
    btnAcceptBaseline: 'Accept current configuration as baseline',
    btnTestCredentials: 'Test Credentials',
    btnRetryFailed: 'Retry Failed',
    btnQuickWakeAll: 'Quick Wake All',
    btnEnrollWorkstation: 'Enroll Workstation',
    btnGenerateToken: 'Generate New Token',

    // Power Actions
    wakeWoL: 'Wake (WoL)',
    reboot: 'Reboot',
    shutdown: 'Shutdown',
    forceShutdown: 'Force Shutdown',
    powerControls: 'Power Controls',
    powerOperations: 'Workstation Power Operations',
    powerOperationsDesc: 'Send Wake-on-LAN packets or power down commands. All operations are logged to the audit trail.',
    recentPowerOperations: 'Recent Power Operations',
    executedBy: 'Executed by',

    // Statuses
    statusOn: 'On',
    statusOff: 'Off',
    statusError: 'Error',
    statusOnline: 'Online',
    statusOffline: 'Offline',
    statusHealthy: 'Healthy',
    statusWarning: 'Warning',
    statusCritical: 'Critical',
    statusInfo: 'Info',
    statusOpen: 'Open',
    statusAcknowledged: 'Acknowledged',
    statusResolved: 'Resolved',
    statusSuccess: 'Success',
    statusFailed: 'Failed',
    statusPending: 'Pending',
    statusRunning: 'Running',
    statusCompleted: 'Completed',
    statusEnabled: 'Enabled',
    statusDisabled: 'Disabled',
    statusMaintenance: 'MAINTENANCE',
    statusUnassigned: 'Unassigned',

    // Dashboard
    dashEyebrow: 'FLEET OVERVIEW',
    dashGreeting: 'Good afternoon, Alex',
    dashSubtitle: 'Unified physical workstation lifecycle & hardware integrity telemetry.',
    statTotalWorkstations: 'Total workstations',
    statTotalFoot: 'Across 4 groups',
    statOnlineReady: 'Online & Ready',
    statOnlineFoot: 'of fleet',
    statPoweredOff: 'Powered Off',
    statPoweredFoot: 'Standby / night state',
    statProblemsAlerts: 'Problems & Alerts',
    statProblemsFoot: 'Needs admin review',
    statActiveSessions: 'Active RDP Sessions',
    statActiveFoot: 'Protected sessions',
    statOutdatedAgents: 'Outdated Agents',
    statOutdatedFoot: 'v0.9.4 detected',
    dashProblemsTitle: 'Needs attention & Hardware Changes',
    dashProblemsSubtitle: 'Critical configuration drift & availability alerts',
    dashFleetTitle: 'Fleet Power & Health',
    dashFleetSubtitle: 'Real-time physical distribution',
    dashFleetOnline: 'Online',
    dashFleetOffline: 'Offline',
    dashFleetProblems: 'Problems',
    dashLiveStreaming: 'Live heartbeat streaming',
    dashLiveTableTitle: 'Live Workstation Fleet',
    dashLiveTableSubtitle: 'Physical Windows & Linux systems',
    dashSearchPlaceholder: 'Search workstations...',

    // Devices & Table
    devicesEyebrow: 'FLEET INVENTORY',
    devicesTitle: 'Workstations',
    devicesSubtitle: 'Physical hardware lifecycle, Wake-on-LAN controls, and baseline change monitoring.',
    devicesSearchPlaceholder: 'Search by name, hostname, IP, MAC, or inventory number...',
    thPower: 'Power',
    thWorkstation: 'Workstation',
    thGroup: 'Group',
    thIp: 'IP Address',
    thMac: 'MAC',
    thResponsible: 'Responsible',
    thCpu: 'CPU',
    thRam: 'RAM',
    thAgent: 'Agent',
    thLastHeartbeat: 'Last Heartbeat',
    bulkSelectedCount: 'workstations selected',
    bulkWakeSelected: 'Wake Selected',
    bulkModalTitle: 'Bulk Operation',
    bulkModalStatus: 'Status',
    loadingWorkstations: 'Loading workstations...',

    // Device Detail
    backToFleet: 'Back to workstation fleet',
    detailEyebrow: 'PHYSICAL WORKSTATION',
    detailLastSeen: 'Last seen',
    tabOverview: 'Overview',
    tabMonitoring: 'Monitoring',
    tabHardware: 'Hardware',
    tabHardwareHistory: 'Hardware History',
    tabPower: 'Power',
    tabAutomation: 'Automation',
    tabCredentials: 'Credentials',
    tabAlertPolicy: 'Alert Policy',
    tabAuditHistory: 'Audit History',

    // Overview Tab
    autoDataTitle: 'Auto-Collected Data (Agent-Controlled)',
    autoDataSubtitle: 'Read-only authoritative hardware & OS data reported by Agent',
    adminDataTitle: 'Administrative Metadata',
    adminDataSubtitle: 'Configured by fleet administrator',
    lblHostname: 'Hostname',
    lblIpAddress: 'IP Address',
    lblMacAddress: 'MAC Address',
    lblOs: 'Operating System',
    lblAgentVersion: 'Agent Version',
    lblCurrentUser: 'Current Logged-in User',
    lblUptime: 'System Uptime',
    lblLastHeartbeat: 'Last Heartbeat',
    lblDisplayName: 'Workstation Display Name',
    lblInventoryNumber: 'Inventory Number',
    lblResponsiblePerson: 'Responsible Person',
    lblPhysicalLocation: 'Physical Location',
    lblMaintenanceToggle: 'Maintenance Mode (Suppress scheduled shutdowns & alerts)',
    lblTags: 'Tags',
    saveAdminData: 'Save Administrative Metadata',

    // Hardware Tab
    hwBaselineTitle: 'Authoritative Hardware Baseline',
    hwBaselineSubtitle: 'Baseline captured. The system actively compares live hardware inventory against this configuration.',
    hwCpuRamTitle: 'Processor & Memory (RAM)',
    hwCpuRamSubtitle: 'CPU cores & granular RAM module slots',
    hwMotherboardBiosTitle: 'Motherboard, BIOS & Storage',
    hwMotherboardBiosSubtitle: 'Serial numbers & firmware versions',
    lblCpuModel: 'CPU Model',
    lblRamInstalled: 'RAM Modules Installed',
    lblMotherboard: 'Motherboard',
    lblBiosFirmware: 'BIOS Firmware',
    lblStorageDisks: 'Storage Disks',
    hwDriftTitle: 'Hardware Configuration Drift History',
    hwDriftSubtitle: 'Automated comparison records & baseline change logs',
    hwNoDrift: 'No hardware drift detected. All components match the baseline.',
    hwDetectedAt: 'Detected',

    // Power Modal
    modalConfirmTitle: 'Confirm Action',
    modalForceWarn: 'Workstation will power off immediately without waiting for applications. Unsaved data may be lost.',
    modalNormalWarn: 'Are you sure you want to send this power command to this workstation?',

    // Automation Tab
    autoTitle: 'Workstation Lifecycle & Watchdog Automation',
    autoSubtitle: 'Configure automated session handling and recovery rules',
    autoMorningRoutine: 'Morning Startup Routine',
    autoMorningDesc: 'Wait for agent heartbeat after Wake-on-LAN.',
    autoEveningPolicy: 'Evening Powerdown Policy',
    autoEveningDesc: 'Attempt graceful shutdown before fallback to force shutdown.',
    autoLogoffSessions: 'Auto-Logoff Inactive Sessions',
    autoLogoffDesc: 'Terminate disconnected RDP sessions before shutdown.',
    autoGracefulWithForce: 'Graceful with Force Fallback',
    autoImmediateForce: 'Immediate Force Shutdown',
    autoRulesActive: 'Automation rules active',
    saveAutoRules: 'Save Automation Rules',

    // Credentials Tab
    credTitle: 'Execution Profiles (Encrypted at Rest)',
    credSubtitle: 'Configure OS accounts (SYSTEM, LOCAL_USER, LOCAL_ADMIN) for task execution. Passwords are never sent in plaintext.',
    credConfiguredDesc: 'Configured for local service operations.',

    // Alert Policy Tab
    policyTitle: 'Workstation Individual Alert Policy',
    policySubtitle: 'Configure which alerts are enabled for this workstation',
    policyFull: 'Full (All alerts)',
    policyHardwareOnly: 'Hardware Only',
    policyCustom: 'Custom Selection',
    policyAvailTitle: 'Availability Alerts',
    policyHwTitle: 'Hardware Drift Alerts',
    policySave: 'Save Policy',

    // Monitoring Page
    monEyebrow: 'MONITORING',
    monTitleFleet: 'Fleet Telemetry',
    monDescFleet: 'Fleet-wide live telemetry streaming.',
    monAvgCpu: 'Average CPU',
    monAvgRam: 'Average Memory',
    monNetworkTraffic: 'Network Traffic',
    monFleetUptime: 'Fleet Uptime',
    monChartTitle: 'Resource Utilization (Last 8 Hours)',
    monVsLastHour: 'vs last hour',

    // Alerts Page
    alertEyebrow: 'OPERATIONS',
    alertTitle: 'Alert Engine & Inbox',
    alertSubtitle: 'Review hardware configuration drift, power failures, and availability notifications.',
    alertSearchPlaceholder: 'Search alerts...',
    alertRealtimeActive: 'Realtime alert engine active',

    // Groups Page
    groupsEyebrow: 'FLEET STRUCTURE',
    groupsTitle: 'Workstation Groups',
    groupsSubtitle: 'Organize physical workstations into divisions and apply automation policies at scale.',
    btnCreateGroup: 'Create group',
    groupWorkstationsCount: 'physical workstations',
    groupScheduledPower: 'Scheduled power management',
    btnViewWorkstations: 'View workstations',

    // Schedules Page
    schedEyebrow: 'LIFECYCLE AUTOMATION',
    schedTitle: 'Schedules & Routines',
    schedSubtitle: 'Automate morning Wake-on-LAN boots and evening verified powerdowns across the fleet.',
    btnCreateSchedule: 'Create schedule',
    schedMorningWoL: 'Morning Wake-on-LAN',
    schedVerifyReady: 'Verify Ready & Inventory',
    schedEveningShutdown: 'Evening Scheduled Shutdown',
    schedForceFallback: 'Force Shutdown Fallback',
    schedSkippingNext: '[SKIPPING NEXT RUN]',
    schedTimelineTitle: 'Lifecycle Timeline',

    // Agents Page
    agentsEyebrow: 'AGENT DISTRIBUTION',
    agentsTitle: 'Agent Downloads & Onboarding',
    agentsSubtitle: 'Deploy native zero-GUI background services on Windows & Linux workstations with pre-configured enrollment.',
    agentsGenTitle: 'Generate & Download Pre-Configured Agent',
    agentsGenSubtitle: 'Download a ready-to-use installer bundle configured with server address and temporary enrollment credentials.',
    lblServerUrl: 'Workstation Manager Server URL',
    lblTargetGroup: 'Target Workstation Group',
    lblEnrollmentToken: 'Enrollment Token',
    btnDownloadWindows: 'Download Windows Installer (.bat + Service)',
    btnDownloadLinux: 'Download Linux Installer (.sh + systemd)',
    agentsBuildsTitle: 'Available Native Builds (Go Engine v1.0.0)',
    agentsBuildsSubtitle: 'Signed binaries and package formats for enterprise deployment',
    thPlatform: 'Platform',
    thArchitecture: 'Architecture',
    thPackageFormat: 'Package Format',
    thBuildDate: 'Build Date',
    thSha256: 'SHA-256 Checksum',

    // Users & Roles
    usersEyebrow: 'ACCESS CONTROL',
    usersTitle: 'Users Directory',
    usersSubtitle: 'Manage administrator and operator accounts with RBAC scopes.',
    btnAddUser: 'Add user',
    rolesEyebrow: 'RBAC CONFIGURATION',
    rolesTitle: 'Roles & Permissions',
    rolesSubtitle: 'Configure built-in system roles or create custom roles with granular permissions and scopes.',
    btnCreateCustomRole: 'Create custom role',
    rolesScopeDesc: 'Scope',
    rolesRbacDesc: 'Granular RBAC enforcement across Web UI, REST API, and Telegram Bot',
    btnSaveRole: 'Save Role',

    // Audit Log
    auditEyebrow: 'SECURITY & COMPLIANCE',
    auditTitle: 'Audit Trail',
    auditSubtitle: 'Tamper-evident activity log. Plaintext credentials are never logged.',
    thTimestamp: 'Timestamp',
    thUser: 'User',
    thSource: 'Source',
    thAction: 'Action',
    thTarget: 'Target',
    thResult: 'Result',
    thDetails: 'Details',

    // Settings Page
    settingsEyebrow: 'SYSTEM',
    settingsTitle: 'Settings & Integrations',
    settingsSubtitle: 'Workspace configuration, Telegram Bot, interface language, and data retention policies.',
    tabGeneralPrefs: 'General Preferences',
    tabNotifications: 'Notification Channels',
    tabSecurity: 'Security & Passwords',
    tabDataRetention: 'Data Retention',
    settingWorkspaceName: 'Workspace Name',
    settingWorkspaceNameDesc: 'Shown in console headers and reports.',
    settingDefaultTimezone: 'Default Timezone',
    settingDefaultTimezoneDesc: 'Used for morning WoL and evening shutdown schedules.',
    settingLanguage: 'Interface Language',
    settingLanguageDesc: 'Choose your preferred display language (Russian / English).',
    settingTelegramEnabled: 'Telegram Bot Integration',
    settingTelegramEnabledDesc: 'Enable second interactive management interface and alert broadcasting.',
    settingTelegramToken: 'Telegram Bot API Token',
    settingTelegramTokenDesc: 'Provided by @BotFather.',
    settingTelegramTest: 'Test Telegram Notification',
    settingTelegramTestDesc: 'Verify bot dispatch to your Telegram User/Chat ID.',
    saveSettings: 'Save Settings',
  }
};

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: Translations;
}

const LanguageContext = createContext<LanguageContextType>({
  language: 'ru',
  setLanguage: () => {},
  t: translations.ru,
});

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<Language>(() => {
    const saved = localStorage.getItem('wm_lang') as Language;
    return saved === 'en' ? 'en' : 'ru'; // Default to Russian as requested!
  });

  const setLanguage = (lang: Language) => {
    setLanguageState(lang);
    localStorage.setItem('wm_lang', lang);
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t: translations[language] }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  return useContext(LanguageContext);
}
