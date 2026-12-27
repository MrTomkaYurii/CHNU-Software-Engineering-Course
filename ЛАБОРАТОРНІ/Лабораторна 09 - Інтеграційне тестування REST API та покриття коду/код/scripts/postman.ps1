<# Запускає застосунок на чистій базі, проганяє обидві колекції Newman, складає звіти й зупиняє застосунок.
   Код завершення не нуль, якщо хоч одна перевірка не пройшла. #>
param([int]$Port = 5081)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$base = "http://localhost:$Port"
$database = Join-Path ([IO.Path]::GetTempPath()) "shop-postman-$PID.db"
$failed = 0

dotnet build "$root/src/Shop.Api" -v quiet --nologo
if ($LASTEXITCODE) { throw 'Застосунок не збирається' }
$dll = (Get-ChildItem "$root/src/Shop.Api/bin/Debug" -Recurse -Filter Shop.Api.dll | Select-Object -First 1).FullName
$api = Start-Process dotnet -PassThru -WorkingDirectory "$root/src/Shop.Api" -ArgumentList @(
    "`"$dll`"", '--urls', $base, '--environment', 'Development', '--Database:ConnectionString', "`"Data Source=$database`"")
Push-Location "$root/postman"
try {
    for ($i = 0; ; $i++) {                                               # чекаємо, доки база готова
        if ($api.HasExited) { throw "Застосунок не запустився. Можливо, порт $Port зайнятий" }
        try { Invoke-WebRequest "$base/health/ready" -UseBasicParsing | Out-Null; break }
        catch { if ($i -ge 60) { throw 'Застосунок не відповів за 30 секунд' }; Start-Sleep -Milliseconds 500 }
    }
    if (-not (Test-Path node_modules)) { npm ci --no-audit --no-fund }

    $common = '-e', 'local.postman_environment.json', '--env-var', "baseUrl=$base", '-r', 'cli,htmlextra', '--reporter-htmlextra-skipHeaders', 'Authorization,X-Bank-Key', '--reporter-htmlextra-hideRequestBody', '6. Вхід касира', '--reporter-htmlextra-hideResponseBody', '6. Вхід касира'
    npx newman run shop.postman_collection.json @common --reporter-htmlextra-export newman/shop.html
    if ($LASTEXITCODE) { $failed++ }
    npx newman run phones.postman_collection.json -d phones.csv @common --reporter-htmlextra-export newman/phones.html
    if ($LASTEXITCODE) { $failed++ }
}
finally {
    Pop-Location
    if (-not $api.HasExited) { $api.Kill(); $api.WaitForExit() }
    Remove-Item "$database*" -Force -ErrorAction SilentlyContinue
}
exit $failed
