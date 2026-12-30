param(
    [switch]$Remove
)

$TaskName = "LocationSync"
$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonW = Join-Path $ProjectDir ".venv\Scripts\pythonw.exe"
$MainPy = Join-Path $ProjectDir "main.py"

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "Removed scheduled task '$TaskName' (if it existed)."
    exit 0
}

if (-not (Test-Path $PythonW)) {
    Write-Error "pythonw.exe not found at: $PythonW"
    exit 1
}

$Action = New-ScheduledTaskAction -Execute $PythonW -Argument "`"$MainPy`"" -WorkingDirectory $ProjectDir
$Trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Description "Runs LocationSync automatically at Windows logon." -Force | Out-Null
Write-Host "Registered scheduled task '$TaskName'. It will start automatically at logon."
Write-Host "To start it right now without waiting for reboot: Start-ScheduledTask -TaskName '$TaskName'"
Write-Host "To remove it later: .\setup_autostart.ps1 -Remove"
