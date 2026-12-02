<#
.SYNOPSIS
    Agenda a execução local do TN_dashdiario_bot no Agendador de Tarefas do Windows.
.EXAMPLE
    .\scripts\agendar_windows.ps1 -Hora "07:00" -Periodicidade "diario"
    .\scripts\agendar_windows.ps1 -Hora "08:30" -Periodicidade "semanal"
    .\scripts\agendar_windows.ps1 -Hora "09:00" -Periodicidade "mensal"
#>
param(
    [string]$Hora = "07:00",
    [ValidateSet("diario", "semanal", "quinzenal", "mensal")]
    [string]$Periodicidade = "diario",
    [string]$NomeTarefa = "TN_DashDiario_Bot"
)

$RootDir = Split-Path -Parent $PSScriptRoot
$PythonExe = Join-Path $RootDir ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    $PythonExe = "python"
}

$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument "-m src.main" -WorkingDirectory $RootDir

switch ($Periodicidade) {
    "diario" {
        $Triggers = @(New-ScheduledTaskTrigger -Daily -At $Hora)
    }
    "semanal" {
        $Triggers = @(New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At $Hora)
    }
    "quinzenal" {
        $Triggers = @(New-ScheduledTaskTrigger -Weekly -WeeksInterval 2 -DaysOfWeek Monday -At $Hora)
    }
    "mensal" {
        $Triggers = @(New-ScheduledTaskTrigger -Monthly -DaysOfMonth 1 -At $Hora)
    }
}

$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $NomeTarefa -Action $Action -Trigger $Triggers -Settings $Settings -Force | Out-Null
Write-Host "[OK] Tarefa '$NomeTarefa' agendada ($Periodicidade às $Hora) apontando para $RootDir" -ForegroundColor Green
