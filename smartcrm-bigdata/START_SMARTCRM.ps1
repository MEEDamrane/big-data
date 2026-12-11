param([switch]$SkipOpen)

. (Join-Path $PSScriptRoot 'scripts\SmartCRM.Common.ps1')
Set-Location $script:SmartCrmRoot

Write-Host 'Vérification de Docker, de .env et des ports...'
Test-SmartCrmDocker
Import-SmartCrmEnv
Test-SmartCrmPorts
Invoke-SmartCrmCompose -Arguments @('config', '--quiet')

Write-Host 'Démarrage du profil core adapté à 16 Go de RAM...'
Invoke-SmartCrmCompose -Arguments @('up', '-d')
Wait-SmartCrmCore

Write-Host 'Initialisation idempotente des buckets et du cache Spark...'
Invoke-SmartCrmCompose -Arguments @('run', '--rm', 'minio-init')
Invoke-SmartCrmCompose -Arguments @('run', '--rm', 'spark-ivy-init')

$python = Get-SmartCrmPython
& $python (Join-Path $script:SmartCrmRoot 'scripts\register_debezium.py')
if ($LASTEXITCODE -ne 0) { throw 'Le connecteur Debezium n’a pas pu être validé.' }
& $python (Join-Path $script:SmartCrmRoot 'scripts\healthcheck.py')
if ($LASTEXITCODE -ne 0) { throw 'Le contrôle final SmartCRM a échoué.' }

Write-Host 'SmartCRM core est opérationnel.' -ForegroundColor Green
if (-not $SkipOpen) { & (Join-Path $script:SmartCrmRoot 'OPEN_SMARTCRM.ps1') }
