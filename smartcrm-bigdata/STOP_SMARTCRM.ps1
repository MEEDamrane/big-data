. (Join-Path $PSScriptRoot 'scripts\SmartCRM.Common.ps1')
Set-Location $script:SmartCrmRoot
Test-SmartCrmDocker
Write-Host 'Arrêt propre de SmartCRM (volumes conservés)...'
Invoke-SmartCrmCompose -Arguments @('down', '--remove-orphans')
Write-Host 'SmartCRM arrêté. Les volumes persistants sont conservés.' -ForegroundColor Green
