# Підключається іншими сценаріями: . "$PSScriptRoot\спільне.ps1"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.Encoding]::UTF8
$cluster = 'kramnytsia'
$temp = Join-Path $env:TEMP 'tspp-lecture15'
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
    kubectl -n shop get deploy api *> $null
    if ($LASTEXITCODE -ne 0) { Write-Host 'Спершу створіть кластер: пункт 5.' -ForegroundColor Yellow; exit 1 }
}
function Shop { kubectl -n shop @args 2>&1 | Where-Object { "$_" -notmatch 'PodSecurity' } | ForEach-Object { "$_" } }
# Навантаження зсередини кластера. Повертає рядки з кодами відповідей.
function Start-Load($name, $time, $url = 'http://api/', $qps = 100, $clients = 8) {
    # kubectl напряму: функція PowerShell з'їла б розділювач --
    kubectl -n shop run $name --image=fortio/fortio:latest --restart=Never -q -- load -quiet '-keepalive=false' -allow-initial-errors -qps $qps -c $clients -t $time $url 2>&1 | Out-Null
}
function Stop-Load($name) {
    kubectl -n shop wait '--for=jsonpath={.status.phase}=Succeeded' "pod/$name" --timeout=180s | Out-Null
    Shop logs $name | Select-String '^Code|All done' | ForEach-Object { "  $($_.Line)" }
    Shop delete pod $name --now | Out-Null
}
