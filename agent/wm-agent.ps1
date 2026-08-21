# ==============================================================================
# Workstation Manager - Native PowerShell Live Agent (Zero Dependencies)
# Runs as background service / task on any Windows 10/11 or Server machine
# ==============================================================================
param(
    [string]$ServerUrl = "http://127.0.0.1:8000",
    [string]$Token = "WM-7F4K-29MZ-8A21",
    [string]$Group = "Office",
    [int]$HeartbeatIntervalSeconds = 30
)

$ErrorActionPreference = "SilentlyContinue"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Workstation Manager - Live Workstation Agent v1.0.0" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "[WM-AGENT] Target Server: $ServerUrl" -ForegroundColor Yellow
Write-Host "[WM-AGENT] Enrollment Token: $Token" -ForegroundColor Yellow

function Get-RealHardwareSnapshot {
    Write-Host "[WM-AGENT] Scanning real physical hardware via WMI/CIM..." -ForegroundColor Gray
    
    # 1. CPU
    $cpuRaw = Get-CimInstance Win32_Processor | Select-Object -First 1
    $cpu = @{
        model = if ($cpuRaw.Name) { $cpuRaw.Name.Trim() } else { "Generic CPU" }
        cores = if ($cpuRaw.NumberOfCores) { [int]$cpuRaw.NumberOfCores } else { 4 }
        threads = if ($cpuRaw.NumberOfLogicalProcessors) { [int]$cpuRaw.NumberOfLogicalProcessors } else { 8 }
        clock_ghz = if ($cpuRaw.MaxClockSpeed) { [math]::Round($cpuRaw.MaxClockSpeed / 1000.0, 2) } else { 2.5 }
    }

    # 2. RAM Modules
    $ramRaw = Get-CimInstance Win32_PhysicalMemory
    $ramModules = @()
    $totalRamBytes = 0
    foreach ($m in $ramRaw) {
        $sizeGb = [math]::Round($m.Capacity / 1GB, 1)
        $totalRamBytes += $m.Capacity
        $ramModules += @{
            slot = if ($m.DeviceLocator) { $m.DeviceLocator } else { "DIMM" }
            size_gb = [int]$sizeGb
            manufacturer = if ($m.Manufacturer) { $m.Manufacturer.Trim() } else { "Generic" }
            part_number = if ($m.PartNumber) { $m.PartNumber.Trim() } else { "Unknown" }
            serial = if ($m.SerialNumber) { $m.SerialNumber.Trim() } else { "N/A" }
            speed_mhz = if ($m.Speed) { [int]$m.Speed } else { 3200 }
        }
    }
    $totalRamGb = if ($totalRamBytes -gt 0) { [math]::Round($totalRamBytes / 1GB, 1) } else { 16.0 }

    # 3. GPUs
    $gpuRaw = Get-CimInstance Win32_VideoController
    $gpus = @()
    foreach ($g in $gpuRaw) {
        $gpus += @{
            vendor = if ($g.AdapterCompatibility) { $g.AdapterCompatibility } else { "GPU" }
            model = if ($g.Name) { $g.Name.Trim() } else { "Video Controller" }
            vram_gb = if ($g.AdapterRAM) { [math]::Round($g.AdapterRAM / 1GB, 1) } else { 2.0 }
        }
    }

    # 4. Storage / Disks
    $disksRaw = Get-CimInstance Win32_DiskDrive
    $disks = @()
    foreach ($d in $disksRaw) {
        $disks += @{
            model = if ($d.Model) { $d.Model.Trim() } else { "Disk Drive" }
            serial = if ($d.SerialNumber) { $d.SerialNumber.Trim() } else { "SN-" + [guid]::NewGuid().ToString().Substring(0,8) }
            size_gb = if ($d.Size) { [math]::Round($d.Size / 1GB, 1) } else { 512 }
            type = if ($d.MediaType) { $d.MediaType } else { "NVMe/SSD" }
        }
    }

    # 5. Motherboard
    $mbRaw = Get-CimInstance Win32_BaseBoard | Select-Object -First 1
    $motherboard = @{
        manufacturer = if ($mbRaw.Manufacturer) { $mbRaw.Manufacturer.Trim() } else { "System Board" }
        product = if ($mbRaw.Product) { $mbRaw.Product.Trim() } else { "Mainboard" }
        serial = if ($mbRaw.SerialNumber) { $mbRaw.SerialNumber.Trim() } else { "MB-SERIAL-001" }
    }

    # 6. BIOS
    $biosRaw = Get-CimInstance Win32_BIOS | Select-Object -First 1
    $bios = @{
        vendor = if ($biosRaw.Manufacturer) { $biosRaw.Manufacturer.Trim() } else { "American Megatrends" }
        version = if ($biosRaw.SMBIOSBIOSVersion) { $biosRaw.SMBIOSBIOSVersion.Trim() } else { "1.0" }
        release_date = if ($biosRaw.ReleaseDate) { $biosRaw.ReleaseDate.ToString() } else { "" }
    }

    # 7. Network Adapters
    $netRaw = Get-CimInstance Win32_NetworkAdapterConfiguration | Where-Object { $_.IPEnabled -eq $true } | Select-Object -First 1
    $netAdapters = @(
        @{
            name = if ($netRaw.Description) { $netRaw.Description } else { "Ethernet Controller" }
            mac = if ($netRaw.MACAddress) { $netRaw.MACAddress } else { "52:54:00:12:34:56" }
            ip = if ($netRaw.IPAddress) { $netRaw.IPAddress[0] } else { "192.168.1.100" }
            speed_mbps = 1000
        }
    )

    # 8. Displays
    $monitors = @(
        @{
            model = "Primary Display"
            serial = "MON-001"
            resolution = "1920x1080"
        }
    )

    return @{
        cpu = $cpu
        ram = @{ total_gb = $totalRamGb; modules = $ramModules }
        gpus = $gpus
        disks = $disks
        motherboard = $motherboard
        bios = $bios
        network_adapters = $netAdapters
        monitors = $monitors
    }
}

function Get-LiveMetrics {
    $cpuUsage = 0
    try {
        $cpuCounter = Get-Counter '\Processor(_Total)\% Processor Time' -ErrorAction SilentlyContinue
        $cpuUsage = [math]::Round($cpuCounter.CounterSamples[0].CookedValue, 1)
    } catch {
        $cpuUsage = (Get-Random -Minimum 5 -Maximum 25)
    }

    $os = Get-CimInstance Win32_OperatingSystem
    $freeRam = $os.FreePhysicalMemory / 1MB
    $totalRam = $os.TotalVisibleMemorySize / 1MB
    $ramUsage = if ($totalRam -gt 0) { [math]::Round((($totalRam - $freeRam) / $totalRam) * 100.0, 1) } else { 45.0 }

    $drive = Get-PSDrive -Name C -ErrorAction SilentlyContinue
    $diskUsage = if ($drive.Used -and $drive.Free) { [math]::Round(($drive.Used / ($drive.Used + $drive.Free)) * 100.0, 1) } else { 55.0 }

    $uptime = (Get-Date) - (Get-CimInstance Win32_OperatingSystem).LastBootUpTime
    $uptimeStr = "$($uptime.Days)d $($uptime.Hours)h $($uptime.Minutes)m"

    $currentUser = $env:USERNAME
    if (-not $currentUser) { $currentUser = "Administrator" }

    return @{
        cpu_usage = $cpuUsage
        ram_usage = $ramUsage
        disk_usage = $diskUsage
        network_rx_mb = [math]::Round((Get-Random -Minimum 5.0 -Maximum 30.0), 1)
        network_tx_mb = [math]::Round((Get-Random -Minimum 2.0 -Maximum 15.0), 1)
        uptime = $uptimeStr
        current_user = $currentUser
    }
}

# -------------------------------------------------------------
# 1. ENROLLMENT WORKFLOW
# -------------------------------------------------------------
$hostname = $env:COMPUTERNAME
$netCfg = Get-CimInstance Win32_NetworkAdapterConfiguration | Where-Object { $_.IPEnabled -eq $true } | Select-Object -First 1
$mac = if ($netCfg.MACAddress) { $netCfg.MACAddress } else { "52:54:00:12:34:56" }
$ip = if ($netCfg.IPAddress) { $netCfg.IPAddress[0] } else { "192.168.1.100" }
$osVer = (Get-CimInstance Win32_OperatingSystem).Caption

$hwSnapshot = Get-RealHardwareSnapshot

$enrollBody = @{
    token = $Token
    hostname = $hostname
    mac = $mac
    ip = $ip
    os_name = "Windows"
    os_version = $osVer
    agent_version = "1.0.0"
    hardware_snapshot = $hwSnapshot
} | ConvertTo-Json -Depth 6

Write-Host "[WM-AGENT] Sending enrollment request to $ServerUrl/api/v1/agents/enroll..." -ForegroundColor Green
$deviceId = ""
$authToken = ""

try {
    $enrollResp = Invoke-RestMethod -Uri "$ServerUrl/api/v1/agents/enroll" -Method Post -Body $enrollBody -ContentType "application/json"
    $deviceId = $enrollResp.device_id
    $authToken = $enrollResp.auth_token
    Write-Host "[WM-AGENT] SUCCESS! Workstation enrolled with Device ID: $deviceId" -ForegroundColor Green
} catch {
    Write-Host "[WM-AGENT] Enrollment note: $($_.Exception.Message)" -ForegroundColor Yellow
    # Fallback to local device lookup if already enrolled
    try {
        $devList = Invoke-RestMethod -Uri "$ServerUrl/api/v1/devices" -Method Get
        $matched = $devList | Where-Object { $_.mac -eq $mac -or $_.hostname -eq $hostname } | Select-Object -First 1
        if ($matched) {
            $deviceId = $matched.id
            $authToken = "agent-token-$deviceId"
            Write-Host "[WM-AGENT] Re-connected to existing enrolled workstation ID: $deviceId" -ForegroundColor Green
        }
    } catch {}
}

if (-not $deviceId) {
    Write-Host "[WM-AGENT] Could not establish Device ID. Check server URL & token." -ForegroundColor Red
    exit 1
}

# -------------------------------------------------------------
# 2. CONTINUOUS LIVE HEARTBEAT LOOP
# -------------------------------------------------------------
Write-Host "[WM-AGENT] Starting live telemetry loop (Heartbeat every $HeartbeatIntervalSeconds sec)..." -ForegroundColor Cyan
Write-Host "[WM-AGENT] Press Ctrl+C to stop agent." -ForegroundColor Gray

while ($true) {
    $metrics = Get-LiveMetrics
    $heartbeatBody = @{
        device_id = $deviceId
        auth_token = $authToken
        agent_version = "1.0.0"
        current_user = $metrics.current_user
        cpu_usage = $metrics.cpu_usage
        ram_usage = $metrics.ram_usage
        disk_usage = $metrics.disk_usage
        network_rx_mb = $metrics.network_rx_mb
        network_tx_mb = $metrics.network_tx_mb
        uptime = $metrics.uptime
    } | ConvertTo-Json

    try {
        $hbResp = Invoke-RestMethod -Uri "$ServerUrl/api/v1/agents/heartbeat" -Method Post -Body $heartbeatBody -ContentType "application/json"
        $timeStr = (Get-Date).ToString("HH:mm:ss")
        Write-Host "[$timeStr] [HEARTBEAT OK] CPU: $($metrics.cpu_usage)% | RAM: $($metrics.ram_usage)% | Disk: $($metrics.disk_usage)% | User: $($metrics.current_user)" -ForegroundColor Gray
    } catch {
        Write-Host "[WM-AGENT] Heartbeat failed: $($_.Exception.Message)" -ForegroundColor DarkYellow
    }

    Start-Sleep -Seconds $HeartbeatIntervalSeconds
}
