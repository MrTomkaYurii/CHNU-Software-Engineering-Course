# Збирає чотири версії образу й вимірює: перше збирання, повторне після правки одного рядка, розмір.
# Копія коду в тимчасовій теці, тож початкові файли не змінюються.
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$work = Join-Path $env:TEMP 'tspp-lecture15\образи'
if (Test-Path $work) { Remove-Item $work -Recurse -Force }
Copy-Item (Join-Path $PSScriptRoot 'код') $work -Recurse
Set-Location $work

function Measure-Build($file, $tag, [switch]$cold) {
    $options = @('build', '-q', '-f', $file, '-t', $tag, '.')
    if ($cold) { $options = @('build', '-q', '--no-cache', '-f', $file, '-t', $tag, '.') }
    $clock = [Diagnostics.Stopwatch]::StartNew()
    & docker @options | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Не зібралося: $file" }
    [math]::Round($clock.Elapsed.TotalSeconds, 1)
}

$versions = @(
    @{ Name = '1 наївний';        File = 'docker/1-наївний.Dockerfile';    Tag = 'kramnytsia/shop-api:v1' },
    @{ Name = '2 порядок і кеш';  File = 'docker/2-кеш.Dockerfile';        Tag = 'kramnytsia/shop-api:v2' },
    @{ Name = '3 два етапи';      File = 'docker/3-два-етапи.Dockerfile';  Tag = 'kramnytsia/shop-api:v3' },
    @{ Name = '4 малий без root'; File = 'Dockerfile';                     Tag = 'kramnytsia/shop-api:v4' })

$rows = foreach ($v in $versions) {
    $first = Measure-Build $v.File $v.Tag -cold
    Add-Content 'src/Shop.Api/Program.cs' "// правка для $($v.Tag)" -Encoding utf8
    $again = Measure-Build $v.File $v.Tag
    $size = (docker images $v.Tag --format '{{.Size}}')
    $user = (docker image inspect $v.Tag --format '{{.Config.User}}')
    $layers = (docker image inspect $v.Tag --format '{{len .RootFS.Layers}}')
    $sent = [regex]::Matches((docker images $v.Tag | Select-Object -Last 1), '[\d.]+[MG]B')[1].Value      # стиснуті шари: їх передає мережа
    [pscustomobject]@{ 'Версія' = $v.Name; 'Перше, с' = $first; 'Після правки, с' = $again; 'На диску' = $size; 'Передати' = $sent; 'Шарів' = $layers; 'Користувач' = $(if ($user) { $user } else { 'root' }) }
}
$rows | Format-Table -AutoSize | Out-String -Width 160
