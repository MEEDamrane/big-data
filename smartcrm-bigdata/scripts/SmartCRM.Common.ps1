Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:SmartCrmRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$script:ComposeFiles = @(
    (Join-Path $script:SmartCrmRoot 'docker-compose.yml'),
    (Join-Path $script:SmartCrmRoot 'docker-compose.16gb.yml')
)
$script:CorePorts = [ordered]@{
    55432 = 'postgres'
    9092  = 'kafka'
    8083  = 'kafka-connect'
    8085  = 'kafka-ui'
    7077  = 'spark-master'
    8080  = 'spark-master'
    9000  = 'minio'
    9001  = 'minio'
}

function Get-SmartCrmPython {
    $candidate = Join-Path $script:SmartCrmRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $candidate)) {
        throw "Environnement Python introuvable: $candidate"
    }
    return $candidate
}

function Import-SmartCrmEnv {
    $envFile = Join-Path $script:SmartCrmRoot '.env'
    if (-not (Test-Path -LiteralPath $envFile)) {
        throw 'Fichier .env absent. Copiez .env.example et définissez les secrets localement.'
    }
    foreach ($line in Get-Content -LiteralPath $envFile -Encoding utf8) {
        $trimmed = $line.Trim()
        if (-not $trimmed -or $trimmed.StartsWith('#') -or -not $trimmed.Contains('=')) { continue }
        $name, $value = $trimmed.Split('=', 2)
        [Environment]::SetEnvironmentVariable($name.Trim(), $value.Trim(), 'Process')
    }
}

function Invoke-SmartCrmCompose {
    param([Parameter(Mandatory)][string[]]$Arguments)
    & docker compose -f $script:ComposeFiles[0] -f $script:ComposeFiles[1] --profile core @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Docker Compose a échoué (code $LASTEXITCODE)." }
}

function Test-SmartCrmDocker {
    & docker info --format '{{.ServerVersion}}' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Docker Desktop n’est pas opérationnel ou son moteur est inaccessible.' }
}

function Test-SmartCrmPorts {
    foreach ($entry in $script:CorePorts.GetEnumerator()) {
        $port = [int]$entry.Key
        $service = [string]$entry.Value
        $listener = Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue
        if (-not $listener) { continue }
        $containers = @(& docker ps --filter "publish=$port" --format '{{.Names}}')
        $owned = $containers | Where-Object { $_ -like 'smartcrm-*' }
        if (-not $owned) {
            throw "Conflit: le port $port requis par $service est déjà utilisé hors de SmartCRM."
        }
    }
}

function Wait-SmartCrmCore {
    param([int]$Attempts = 36, [int]$DelaySeconds = 5)
    $python = Get-SmartCrmPython
    for ($attempt = 1; $attempt -le $Attempts; $attempt++) {
        & $python (Join-Path $script:SmartCrmRoot 'scripts\healthcheck.py') *> $null
        if ($LASTEXITCODE -eq 0) { return }
        Write-Host "Attente des services SmartCRM ($attempt/$Attempts)..."
        Start-Sleep -Seconds $DelaySeconds
    }
    throw 'Les services SmartCRM ne sont pas tous devenus disponibles dans le délai prévu.'
}

function Test-SmartCrmUrl {
    param([Parameter(Mandatory)][string]$Url)
    try {
        $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 4
        return $response.StatusCode -ge 200 -and $response.StatusCode -lt 400
    } catch { return $false }
}
