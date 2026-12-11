. (Join-Path $PSScriptRoot 'scripts\SmartCRM.Common.ps1')
& (Join-Path $script:SmartCrmRoot 'STOP_SMARTCRM.ps1')
& (Join-Path $script:SmartCrmRoot 'START_SMARTCRM.ps1')
