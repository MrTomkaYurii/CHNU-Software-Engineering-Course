<# Застосовує маніфести, чекає готовності, а в разі невдачі повертає попередню версію.
   ./scripts/deploy.ps1                                         теку k8s як є
   ./scripts/deploy.ps1 -Image shop-api:1.7.0                   з іншим образом
   Код завершення не нуль, якщо нова версія не запрацювала. #>
param(
    [string]$Manifests = 'k8s',
    [string]$Image,
    [string]$Context = 'kind-tspp',
    [string]$Url = 'http://localhost:5090',
    [int]$Timeout = 120
)
$ErrorActionPreference = 'Stop'
function k { kubectl --context $Context -n shop @args }

if ($Image) {                                    # образ міняємо в копії, самі файли не чіпаємо
    $copy = Join-Path ([IO.Path]::GetTempPath()) "k8s-$([guid]::NewGuid())"
    Copy-Item $Manifests $copy -Recurse -Force
    foreach ($file in Get-ChildItem $copy -Filter *.yaml) {
        $text = [IO.File]::ReadAllText($file.FullName)
        $text = $text -replace '(image: )\S*shop-api\S*', "`${1}$Image"
        [IO.File]::WriteAllText($file.FullName, $text)
    }
    $Manifests = $copy
}

$how = if (Test-Path "$Manifests/kustomization.yaml") { '-k' } else { '-f' }   # Kustomize?
k apply $how $Manifests
if ($LASTEXITCODE) { throw 'Маніфести не застосовано' }
k rollout status statefulset/db "--timeout=${Timeout}s"
if (-not $LASTEXITCODE) { k rollout status deployment/api "--timeout=${Timeout}s" }

if ($LASTEXITCODE) {
    Write-Host 'Нова версія не стала готовою. Ось чому:' -ForegroundColor Red
    k get pods
    $sick = k get pods -l app=api --sort-by=.metadata.creationTimestamp -o name |
        Select-Object -Last 1                    # наймолодша копія
    k events --for $sick --types=Warning
    k logs $sick --tail 15                       # немає журналу: контейнер навіть не стартував
    k rollout undo deployment/api                # для першого розгортання повертати нема чого
    if (-not $LASTEXITCODE) {
        k rollout status deployment/api "--timeout=${Timeout}s"
        Write-Host 'Повернуто попередню версію.' -ForegroundColor Yellow
    }
    exit 1
}

$running = k get deployment api -o 'jsonpath={.spec.template.spec.containers[0].image}'
for ($i = 1; ; $i++) {                           # вхід дізнається про нові копії за мить
    try { Invoke-RestMethod "$Url/health/ready" -TimeoutSec 5 | Out-Null; break }
    catch { if ($i -ge 10) { throw "Кластер готовий, але $Url не відповідає" }; Start-Sleep 2 }
}
Write-Host "Працює $running, адреса $Url" -ForegroundColor Green
exit 0
