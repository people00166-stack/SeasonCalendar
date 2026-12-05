# SeasonCalendar installer - season wallpaper calendar (2026-12 ~ 2027-12)
# Online :  irm <this file's URL> | iex
# Offline:  put SeasonCalendar.zip next to this file and run:  powershell -ExecutionPolicy Bypass -File install.ps1
# Remove :  & ([scriptblock]::Create((irm <URL>))) -Uninstall
param([switch]$Uninstall, [string]$ZipUrl = "", [switch]$Local)

$ErrorActionPreference = "Stop"
$Name     = "SeasonCalendar"
$Root     = Join-Path $env:LOCALAPPDATA $Name
$AppDir   = Join-Path $Root "app"
$Exe      = Join-Path $AppDir "SeasonCalendar.exe"
$Desktop  = [Environment]::GetFolderPath("Desktop")
$Shortcut = Join-Path $Desktop ([char]0xB2EC + [char]0xB825 + " " + [char]0xBA54 + [char]0xBAA8 + ".lnk")   # "달력 메모"
$TaskName = "SeasonCalendar Daily Refresh"
if (-not $ZipUrl) { $ZipUrl = "https://github.com/people00166-stack/SeasonCalendar/releases/latest/download/SeasonCalendar.zip" }

if ($Uninstall) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Remove-Item $Shortcut -Force -ErrorAction SilentlyContinue
    Remove-Item $AppDir -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "SeasonCalendar removed. (Your memos are kept in $Root\memos.json)"
    return
}

Write-Host "Installing SeasonCalendar..."
New-Item -ItemType Directory -Force $Root | Out-Null
if (-not $Local) {
    $zip = $null
    if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot "SeasonCalendar.zip"))) {
        $zip = Join-Path $PSScriptRoot "SeasonCalendar.zip"
    } else {
        if ($ZipUrl -like "*__ZIP_URL__*") { throw "No download address set and no SeasonCalendar.zip next to this script." }
        $zip = Join-Path $env:TEMP "SeasonCalendar.zip"
        Write-Host "Downloading..."
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $ZipUrl -OutFile $zip -UseBasicParsing
    }
    Get-Process SeasonCalendar -ErrorAction SilentlyContinue | Stop-Process -Force
    if (Test-Path $AppDir) { Remove-Item $AppDir -Recurse -Force }
    Expand-Archive -Path $zip -DestinationPath $AppDir -Force
}

# desktop shortcut + Ctrl+Alt+M
$ws  = New-Object -ComObject WScript.Shell
$lnk = $ws.CreateShortcut($Shortcut)
$lnk.TargetPath = $Exe
$lnk.WorkingDirectory = $AppDir
$lnk.Hotkey = "CTRL+ALT+M"
$lnk.IconLocation = "$Exe,0"
$lnk.Save()

# redraw every day at 00:01 and at logon (month/today change)
$act = New-ScheduledTaskAction -Execute $Exe -Argument "--refresh" -WorkingDirectory $AppDir
$t1  = New-ScheduledTaskTrigger -Daily -At "00:01"
$t2  = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 5)
Register-ScheduledTask -TaskName $TaskName -Action $act -Trigger $t1,$t2 -Settings $set -Force | Out-Null

Start-Process -FilePath $Exe -ArgumentList "--refresh" -Wait
Write-Host "Done. Wallpaper is set. Press Ctrl+Alt+M (or the desktop icon) to add memos."
Start-Process -FilePath $Exe -WorkingDirectory $AppDir   # open the memo window once so new users see it
