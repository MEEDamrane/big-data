. (Join-Path $PSScriptRoot 'scripts\SmartCRM.Common.ps1')

$script:OpenedCount = 0
function Open-SmartCrmInterface {
    param(
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)][string]$Url
    )
    if (Test-SmartCrmUrl -Url $Url) {
        Write-Host "Ouverture: $Name — $Url"
        Start-Process -FilePath $Url
        $script:OpenedCount += 1
    } else {
        Write-Host "Indisponible: $Name — $Url"
    }
}

Open-SmartCrmInterface -Name 'CRM React' -Url 'http://localhost:3000/'
Open-SmartCrmInterface -Name 'FastAPI' -Url 'http://localhost:8000/docs'
Open-SmartCrmInterface -Name 'Kafka UI' -Url 'http://localhost:8085/'
Open-SmartCrmInterface -Name 'Spark Master' -Url 'http://localhost:8080/'
Open-SmartCrmInterface -Name 'MinIO Console' -Url 'http://localhost:9001/'
Open-SmartCrmInterface -Name 'Kafka Connect' -Url 'http://localhost:8083/connectors'
Open-SmartCrmInterface -Name 'MLflow' -Url 'http://localhost:5000/'
Open-SmartCrmInterface -Name 'Airflow' -Url 'http://localhost:8082/'
Open-SmartCrmInterface -Name 'Superset' -Url 'http://localhost:8088/'
Open-SmartCrmInterface -Name 'Grafana' -Url 'http://localhost:3001/'
Open-SmartCrmInterface -Name 'OpenMetadata' -Url 'http://localhost:8585/'

if ($script:OpenedCount -eq 0) { throw 'Aucune interface SmartCRM disponible.' }
