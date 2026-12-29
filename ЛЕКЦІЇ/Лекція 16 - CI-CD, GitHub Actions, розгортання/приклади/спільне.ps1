# Підключається іншими сценаріями: . "$PSScriptRoot\спільне.ps1"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.UTF8Encoding]::new($false)
$cluster = 'vypusk'
$temp = Join-Path $env:TEMP 'tspp-lecture16'
New-Item -ItemType Directory -Force $temp | Out-Null
$env:KUBECONFIG = Join-Path $temp 'kubeconfig'      # власний файл: ваші інші кластери не зачепить
Set-Location (Join-Path $PSScriptRoot 'код')

function Title($text) { Write-Host "`n== $text" -ForegroundColor Cyan }
function Need($program, $hint) {
    if (-not (Get-Command $program -ErrorAction SilentlyContinue)) { Write-Host "Потрібна програма ${program}: $hint" -ForegroundColor Yellow; exit 1 }
}
function Need-Docker { Need docker 'Docker Desktop'; docker info *> $null; if ($LASTEXITCODE -ne 0) { Write-Host 'Запустіть Docker Desktop.' -ForegroundColor Yellow; exit 1 } }
function Need-Cluster {
    Need-Docker; Need kubectl 'разом із Docker Desktop'
    kubectl get deploy api-blue *> $null
    if ($LASTEXITCODE -ne 0) { Write-Host 'Спершу створіть кластер: пункт 2.' -ForegroundColor Yellow; exit 1 }
}
# Надіслати N запитів зсередини кластера й порахувати відповіді за версією та кодом.
function Ask($count, $url, $hostName = 'live', $pause = 0) {
    $loop = "for i in `$(seq $count); do curl -s -o /dev/null -m 2 -H 'Host: $hostName' -w '%header{x-version} %{http_code}\n' $url; sleep $pause; done | sort | uniq -c"
    kubectl exec asker '--' sh -c $loop
}
# Лишити з виводу програми тільки рядки, що відповідають виразу.
filter Lines($pattern) { $line = "$_".Trim(); if ($line -cmatch $pattern) { "  $line" } }
