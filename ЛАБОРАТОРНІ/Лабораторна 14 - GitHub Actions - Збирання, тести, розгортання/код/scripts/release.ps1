<# Записує в гілку production, яка версія має працювати: маніфести цієї версії та її образ.
   Кластера не торкається. Зміну забирає сценарій agent.ps1 на комп'ютері з кластером.
   ./scripts/release.ps1 -Image ghcr.io/ваш-логін/shop-api -Version 1.7.0 #>
param(
    [Parameter(Mandatory)][string]$Image,
    [Parameter(Mandatory)][string]$Version,
    [string]$Branch = 'production'
)
$ErrorActionPreference = 'Stop'
if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw "Версія має вигляд 1.7.0, а не «$Version»" }

docker pull --quiet "${Image}:$Version"
if ($LASTEXITCODE) { throw "У реєстрі немає ${Image}:$Version" }
$exact = docker inspect --format '{{index .RepoDigests 0}}' "${Image}:$Version"
$labels = docker inspect --format '{{json .Config.Labels}}' "${Image}:$Version" |
    ConvertFrom-Json
$commit = $labels.'org.opencontainers.image.revision'
$digest = $exact.Split('@')[1]
if (-not $commit) { throw 'В образі не записано, з якого коміту його зібрано' }

$work = Join-Path ([IO.Path]::GetTempPath()) "release-$PID"
git worktree add --quiet --detach $work
if (git ls-remote --heads origin $Branch) {
    git -C $work fetch --quiet origin $Branch
    git -C $work checkout --quiet FETCH_HEAD
}
else { git -C $work checkout --quiet --orphan $Branch }      # перше розгортання
if ($LASTEXITCODE) { throw 'Не вдалося підготувати гілку' }

try {
    git -C $work rm -r --quiet --force --ignore-unmatch .
    git -C $work checkout $commit -- k8s         # маніфести того самого коміту, що й образ
    if ($LASTEXITCODE) { throw "Коміту $commit немає в цій копії репозиторію" }
    $file = Join-Path $work 'k8s/30-api.yaml'
    $text = [IO.File]::ReadAllText($file)
    $text = $text -replace '(image: )\S*shop-api\S*', "`${1}${Image}:$Version@$digest"
    [IO.File]::WriteAllText($file, $text)
    git -C $work add --all
    git -C $work diff --cached --quiet
    if (-not $LASTEXITCODE) { Write-Host "У $Branch уже записано $Version"; return }
    git -C $work commit --quiet -m "production: $Version" -m "Образ $digest, коміт $commit"
    git -C $work push --quiet origin "HEAD:refs/heads/$Branch"
    if ($LASTEXITCODE) { throw 'Гілку production не оновлено' }
    Write-Host "Гілка ${Branch}: $Version, $digest"
}
finally { git worktree remove --force $work }
