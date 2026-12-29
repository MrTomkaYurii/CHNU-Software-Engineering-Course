<# Стежить за гілкою production і тримає кластер таким, як у ній записано.
   Запускають на комп'ютері з кластером, у репозиторії рішення. Зупинити: Ctrl+C.
   ./scripts/agent.ps1              дивитися кожні 30 секунд
   ./scripts/agent.ps1 -Once        подивитися один раз і завершити #>
param([int]$Every = 30, [switch]$Once,
      [string]$Context = 'kind-tspp', [string]$Branch = 'production')
$ErrorActionPreference = 'Stop'
$work = Join-Path ([IO.Path]::GetTempPath()) 'shop-production'
function Say($text, $color = 'Gray') {
    Write-Host "$(Get-Date -Format HH:mm:ss) $text" -ForegroundColor $color
}

Say "Стежу за гілкою $Branch, кластер $Context"
while ($true) {
    $line = git ls-remote --heads origin $Branch
    if ($LASTEXITCODE) { Say 'GitHub недоступний, спробую ще' Yellow }
    elseif (-not $line) { Say "Гілки $Branch ще немає: нічого не розгортали" }
    else {
        $wanted = "$line".Split("`t")[0]
        $seen = kubectl --context $Context get namespace shop `
            -o 'jsonpath={.metadata.annotations.tspp/commit}'
        if ($LASTEXITCODE) { Say 'Кластер не відповідає або в ньому немає простору shop' Red }
        elseif ($wanted -ne $seen) {
            git fetch --quiet origin $Branch
            Say "Нове розгортання: $(git log -1 --format=%s $wanted)" Cyan
            if (Test-Path $work) { git worktree remove --force $work }   # лишок із минулого разу
            git worktree add --quiet --force --detach $work $wanted
            if (-not (Test-Path "$work/k8s")) { throw "У гілці $Branch немає теки k8s" }
            try {
                & "$PSScriptRoot/deploy.ps1" -Manifests "$work/k8s" -Context $Context
                $code = $LASTEXITCODE
            }
            catch { Say "$_" Red; $code = 1 }
            finally { git worktree remove --force $work }
            # запам'ятовуємо й невдалий коміт: інакше агент пробував би його вічно
            kubectl --context $Context annotate namespace shop `
                "tspp/commit=$wanted" --overwrite | Out-Null
            if ($code) { Say 'Не вдалося. Працює те, що було' Red } else { Say 'Готово' Green }
        }
    }
    if ($Once) { break }
    Start-Sleep -Seconds $Every
}
