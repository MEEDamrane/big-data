. (Join-Path $PSScriptRoot 'scripts\SmartCRM.Common.ps1')
Set-Location $script:SmartCrmRoot
Test-SmartCrmDocker
Import-SmartCrmEnv

Write-Host '=== Conteneurs SmartCRM ==='
Invoke-SmartCrmCompose -Arguments @('ps')

$python = Get-SmartCrmPython
Write-Host '=== Endpoints publics ==='
& $python (Join-Path $script:SmartCrmRoot 'scripts\healthcheck.py')
$healthExit = $LASTEXITCODE

Write-Host '=== Connecteur Debezium ==='
try {
    $status = Invoke-RestMethod -Uri 'http://localhost:8083/connectors/smartcrm-postgres-cdc/status' -TimeoutSec 5
    $status | ConvertTo-Json -Depth 6
    $connectorOk = $status.connector.state -eq 'RUNNING' -and @($status.tasks | Where-Object state -ne 'RUNNING').Count -eq 0
} catch {
    Write-Error $_
    $connectorOk = $false
}

Write-Host '=== MinIO Console ==='
$minioConsoleOk = Test-SmartCrmUrl -Url 'http://localhost:9001/'
Write-Host "Console MinIO HTTP: $minioConsoleOk"

if ($healthExit -ne 0 -or -not $connectorOk -or -not $minioConsoleOk) {
    throw 'Le diagnostic SmartCRM a détecté au moins un échec.'
}
Write-Host 'Diagnostic SmartCRM réussi.' -ForegroundColor Green
