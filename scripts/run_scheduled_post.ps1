param(
    [string]$Slot = "",
    [switch]$DryRun,
    [switch]$SkipImageGen,
    [switch]$NoJitter,
    [switch]$Private,
    [string]$Persona = "",
    [string]$ConfigPath = ""
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

$SkillRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if (-not $ConfigPath) {
    $ConfigPath = Join-Path $SkillRoot "config\schedule_config.json"
}

$LogsDir = Join-Path $SkillRoot "logs"
New-Item -ItemType Directory -Force -Path $LogsDir | Out-Null
$LogFile = Join-Path $LogsDir ("scheduler_" + (Get-Date -Format "yyyy-MM-dd") + ".log")

function Write-SchedLog {
    param([string]$Message)
    $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    Add-Content -Path $LogFile -Value $line -Encoding UTF8
    Write-Output $line
}

if (-not (Test-Path $ConfigPath)) {
    Write-SchedLog "ERROR: Config file not found: $ConfigPath"
    exit 1
}

$cfg = Get-Content -Path $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json
if (-not $DryRun -and $cfg.enabled -eq $false) {
    Write-SchedLog "SKIPPED: schedule_config.json has enabled=false (auto-publish paused)."
    exit 0
}

$PyExe = $cfg.xhs_python
if (-not $PyExe -or -not (Test-Path $PyExe)) {
    $PyExe = "D:\projects\xhs-all-in-one\venv\Scripts\python.exe"
}
if (-not (Test-Path $PyExe)) {
    $PyExe = "python"
}

if (-not $Slot) {
    $Slot = Get-Date -Format "HHmm"
}

# Ensure npm global bin (where codex.cmd lives) is in PATH even in non-interactive Task Scheduler shells
$NpmBin = Join-Path $env:APPDATA "npm"
if ((Test-Path $NpmBin) -and ($env:PATH -notlike "*$NpmBin*")) {
    $env:PATH = "$NpmBin;$env:PATH"
}

$AutoScript = Join-Path $SkillRoot "scripts\auto_publish.py"
$PyArgs = @($AutoScript, "--config", $ConfigPath, "--slot", $Slot)
if ($DryRun) { $PyArgs += "--dry-run" }
if ($SkipImageGen) { $PyArgs += "--skip-image-gen" }
if ($NoJitter) { $PyArgs += "--no-jitter" }
if ($Private) { $PyArgs += "--private" }
if ($Persona) { $PyArgs += @("--persona", $Persona) }

Write-SchedLog "START slot=$Slot dry_run=$DryRun python=$PyExe"
Push-Location $SkillRoot
try {
    & $PyExe @PyArgs 2>&1 | ForEach-Object {
        $text = $_.ToString()
        Add-Content -Path $LogFile -Value $text -Encoding UTF8
        Write-Output $text
    }
    $exitCode = $LASTEXITCODE
} finally {
    Pop-Location
}

Write-SchedLog "DONE slot=$Slot exit_code=$exitCode"
exit $exitCode
