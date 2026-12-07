param(
    [string]$TaskName = "NobeemasXhsProAutoPublish"
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($null -eq $existing) {
    Write-Host "未找到定时任务：$TaskName（可能尚未安装或已卸载）" -ForegroundColor Yellow
    exit 0
}

Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
Write-Host "已成功卸载定时任务：$TaskName" -ForegroundColor Green
