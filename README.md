# Workstation Manager

**Workstation Manager** — централизованная production-ready система управления парком физических Windows-ПК и Linux-компьютеров.

Система полностью автоматизирует жизненный цикл физических рабочих станций:
* **Утро:** Wake-on-LAN → загрузка компьютера → запуск Agent → подключение Agent → проверка оборудования → компьютер становится `READY`.
* **Вечер:** запланированное выключение → проверка результата → повторная попытка / принудительное выключение → alert при ошибке.
* **В течение дня:** мониторинг метрик → аппаратная инвентаризация → обнаружение изменений комплектующих (RAM, CPU, GPU, диски, материнская плата, BIOS, сеть, мониторы) → централизованное управление через Web UI и Telegram Bot.

---

## 1. Архитектура системы

```
                            WORKSTATION MANAGER
        ┌────────────────────────────┼────────────────────────────┐
        ▼                            ▼                            ▼
     Web UI                    Telegram Bot                 Native Agents
 (React + Vite)             (RBAC + Inline Keys)       (Windows / Linux Daemon)
        └────────────────────────────┬────────────────────────────┘
                                     │
                             FastAPI Backend
                    ┌────────────────┼────────────────┐
                    ▼                ▼                ▼
               PostgreSQL          Redis          Scheduler
                    │                                 │
                    ▼                                 ▼
              Audit Trail                        Alert Engine
```

### Управляемые компьютеры:
* **PC-001 ... PC-N ── Agent ── HTTPS/WSS ── Workstation Manager**
* Agent устанавливает **исходящее** защищённое соединение.
* Сервер не требует постоянных WinRM / SMB подключений.

---

## 2. Основные компоненты

### 1. Backend (FastAPI, Python 3.12+)
* **Аутентификация и RBAC:** JWT, bcrypt-хеширование паролей, системные (`Super Admin`, `Administrator`, `Operator`, `Viewer`) и пользовательские Custom Roles с матрицей из 30+ прав и Scopes (`all`, `groups:[...]`, `devices:[...]`).
* **Разделение данных:**
  * *Auto-collected data (Agent-controlled, Read-Only):* hostname, IP, MAC, CPU, RAM, GPU, motherboard, BIOS, disks, network adapters, OS version, agent version, uptime, monitoring metrics.
  * *Administrative data (Editable in Web UI):* Device Name, Inventory Number, Description, Group, Location, Responsible, Tags, Notes, Custom Fields, Maintenance Status, WoL parameters, Alert Policy.
* **Hardware Baseline Engine:** Сравнение текущей конфигурации с эталонным snapshot. Автоматическое обнаружение изменений (например, RAM 16 GB → 8 GB), создание `CRITICAL` alert, запись в историю оборудования и аудит, кнопка `Accept current configuration as baseline`.
* **Power Management & Scheduler:**
  * Wake-on-LAN: генерация magic packet (UDP broadcast), настраиваемые retries, interval, startup timeout.
  * Утренний сценарий: WoL → boot → Agent connect → Hardware verification → READY.
  * Вечерний сценарий: Shutdown → проверка offline → принудительное выключение (Force Shutdown) при необходимости → Alert при сбое.
  * Поддержка исключений, праздников, флагов `Skip next Wake` / `Skip next Shutdown`.
* **Execution Profiles & Credentials:**
  * Профили: `SYSTEM`, `LOCAL_USER`, `LOCAL_ADMIN`, `SPECIAL_USER`.
  * Шифрование паролей на уровне БД через AES-256 / Fernet (пароли никогда не отдаются в открытом виде в API, логах или Telegram).
  * Безопасное тестирование учетных данных (`[ Test Credentials ]`).
* **Bulk Operations:**
  * Массовые операции (Wake, Reboot, Shutdown, Force Shutdown, Assign Group).
  * Отслеживание каждого устройства (`✓`, `⏳`, `✗`) с кнопкой `[ Retry Failed ]`.
* **Alert Engine & Индивидуальная Alert Policy:**
  * Режимы: `Full` (все события), `Hardware` (только изменения «железа»), `Custom` (точечный выбор чекбоксами).
* **Audit Log:** Полный аудит действий (WEB, TELEGRAM, SCHEDULER, AGENT, SYSTEM) с экспортом в CSV.

### 2. Native Agent (Go)
* Работает как нативный фоновый сервис:
  * **Windows:** Windows Service (`sc create WorkstationAgent`) без GUI, tray icon и всплывающих окон.
  * **Linux:** systemd daemon (`/etc/systemd/system/workstation-agent.service`).
* Автоматический сбор аппаратного snapshot и метрик (CPU, RAM modules, GPU, disks, BIOS, network).
* Одноразовый enrollment по токену (например, `WM-7F4K-29MZ-8A21`).
* Постоянный heartbeat и WebSocket для безопасного приема команд управления питанием.
* Отзыв агента (`REVOKED`) при выводе из эксплуатации.

### 3. Web UI (`dash-main`, React + Vite + TypeScript + Tailwind)
* **Dashboard:** Индикаторы флота, donut chart статусов, блок активных проблем и изменений «железа», таблица ПК с быстрыми действиями.
* **Devices:** Список с поиском, фильтрами, мультивыбором и модальным окном Bulk Operations с прогрессом и повтором ошибок.
* **Device Detail (8 вкладок):**
  1. *Overview:* Четкое визуальное разделение Auto-collected (Read-Only) и Administrative (Editable) данных.
  2. *Monitoring:* Графики загрузки CPU, RAM, Disk, Network в реальном времени.
  3. *Hardware:* Детальная информация по слотам RAM, серийным номерам дисков, материнской плате, BIOS + кнопка «Accept as baseline».
  4. *Hardware History:* Вся хронология изменений комплектующих с бейджами важности (`CRITICAL`, `WARNING`, `INFO`).
  5. *Power:* WoL, Reboot, Shutdown, Force Shutdown с модальным окном подтверждения безопасности.
  6. *Automation:* Настройки таймаутов, авто-logoff сессий, watchdog.
  7. *Credentials:* Управление профилями выполнения и проверка учетных данных.
  8. *Alert Policy:* Переключатель Full / Hardware / Custom с чекбоксами.
  9. *Audit History:* История операций по данному ПК.
* **Agents (Administration → Agents):**
  * Генератор готового инсталлятора (выбор Server URL, целевой группы, токена).
  * Каталог сборок (Windows .exe, Debian .deb, RPM .rpm, Linux binary) с SHA-256 суммами.
* **Roles & Permissions:** Создание Custom Roles, выбор из 30+ permissions и назначение Scope (Все ПК / Выбранные группы / Выбранные ПК).
* **Audit Log:** Фильтрация по пользователю, источнику, действию и экспорт в CSV.
* **Settings:** Настройки воркспейса, Telegram Bot интеграция с отправкой тестового сообщения, политики хранения данных.

### 4. Telegram Bot
* Привязка учетной записи через Telegram User ID.
* Единое применение RBAC и Scopes (пользователь видит и управляет только ПК в рамках своих прав и групп).
* Инлайн-кнопки управления (`⚡ Wake`, `🔄 Reboot`, `⏻ Shutdown`), запрос подтверждения для опасных операций.
* Мгновенная рассылка критических alerts в чат администратора.

---

## 3. Быстрый запуск через Docker Compose

```bash
# 1. Склонировать репозиторий и перейти в директорию
cd c:/AG/dash

# 2. Скопировать переменные окружения
cp .env.example .env

# 3. Запустить полный стек (PostgreSQL, Redis, Backend, Frontend)
docker compose up -d --build
```

После запуска:
* **Web UI:** [http://localhost](http://localhost) (или порт 80 / 5173 при dev запуске)
* **Backend API Docs:** [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)
* **Default Super Admin:** `admin` / `admin123`

---

## 4. Локальный запуск для разработки

### Backend:
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python -m app.main
```

### Запуск тестов Backend:
```bash
pytest backend/tests/test_all.py -v
```

### Frontend (`dash-main`):
```bash
cd dash-main
npm install
npm run dev
```

### Сборка Agent (Go):
```bash
cd agent
go build -o workstation-agent.exe ./cmd/agent
```
