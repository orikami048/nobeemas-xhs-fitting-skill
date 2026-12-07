param(
    [string]$ConfigPath = "",
    [switch]$Force
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$SkillRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if (-not $ConfigPath) {
    $ConfigPath = Join-Path $SkillRoot "config\schedule_config.json"
}
if (-not (Test-Path $ConfigPath)) {
    throw "Config file not found: $ConfigPath"
}

$cfg = Get-Content -Path $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json
$TaskName = if ($cfg.task_name) { [string]$cfg.task_name } else { "NobeemasXhsProAutoPublish" }
$Times = @($cfg.schedule_times)
if ($Times.Count -eq 0) {
    $Times = @("08:30", "11:30", "17:30", "22:00")
}

$PyExe = if ($cfg.xhs_python -and (Test-Path $cfg.xhs_python)) { [string]$cfg.xhs_python } else { "python" }
$AutoScript = Join-Path $SkillRoot "scripts\auto_publish.py"
$RunnerScript = Join-Path $SkillRoot "scripts\run_scheduled_post.ps1"

Write-Host "=== 1. 检查 xhs-all-in-one 体雕发布账号状态 ===" -ForegroundColor Cyan
$acctJson = & $PyExe $AutoScript --config $ConfigPath --list-accounts
$acctExit = $LASTEXITCODE
Write-Host $acctJson

if ($acctExit -ne 0 -and -not $Force) {
    Write-Host ""
    Write-Host "[已阻止安装] 当前没有可用的体雕 Creator 账号（或唯一在线账号在防误发排除列表 exclude_account_names 中）。" -ForegroundColor Yellow
    Write-Host "请先完成以下两步之一后再运行本脚本：" -ForegroundColor Yellow
    Write-Host "  1) 启动 D:\projects\xhs-all-in-one\start_xhs.bat 并扫码登录你的体雕小红书账号；" -ForegroundColor Yellow
    Write-Host "  2) 在 $ConfigPath 中确认 account_name 或 account_id（默认已排除「学徒」号）；" -ForegroundColor Yellow
    Write-Host "  * 如确需先注册定时任务占位，可追加 -Force 参数运行。" -ForegroundColor Gray
    exit 2
}

Write-Host ""
Write-Host "=== 2. 注册 Windows 每日定时任务：$TaskName ===" -ForegroundColor Cyan

$Triggers = @()
foreach ($t in $Times) {
    $Triggers += New-ScheduledTaskTrigger -Daily -At $t
}

$ActionArgs = "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$RunnerScript`" -ConfigPath `"$ConfigPath`""
$Action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $ActionArgs -WorkingDirectory $SkillRoot

$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 30)

$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Triggers `
    -Settings $Settings `
    -Principal $Principal `
    -Description "Xiaohongshu Pro v1.5 Body-Sculpting Auto-Publish (Daily: $($Times -join ', '))" `
    -Force | Out-Null

Write-Host "注册成功！任务名：$TaskName" -ForegroundColor Green
Write-Host "每日触发时间：$($Times -join ' / ')（开启随机抖动 0~$($cfg.jitter_minutes) 分钟）" -ForegroundColor Green
Write-Host "运行目录：$SkillRoot" -ForegroundColor Gray
Write-Host "日志目录：$(Join-Path $SkillRoot 'logs')" -ForegroundColor Gray
Write-Host ""
Write-Host "常用管理命令：" -ForegroundColor Cyan
Write-Host "  查看状态：Get-ScheduledTaskInfo -TaskName `"$TaskName`""
Write-Host "  干跑测试：powershell -ExecutionPolicy Bypass -File `"$RunnerScript`" -DryRun"
Write-Host "  手动立即发一篇私密测试：powershell -ExecutionPolicy Bypass -File `"$RunnerScript`" -NoJitter -Private"
Write-Host "  临时暂停：将 $ConfigPath 中的 `"enabled`" 改为 false"
Write-Host "  卸载任务：powershell -ExecutionPolicy Bypass -File `"$(Join-Path $SkillRoot 'scripts\uninstall_schedule.ps1')`""
