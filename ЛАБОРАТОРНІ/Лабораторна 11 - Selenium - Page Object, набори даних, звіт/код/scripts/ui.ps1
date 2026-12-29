<# Тести інтерфейсу й звіт про прогін. Усе складає в TestResults/ui.
   ./scripts/ui.ps1                                        без вікна, у Chrome
   ./scripts/ui.ps1 -Browser chrome,firefox                у двох браузерах по черзі
   ./scripts/ui.ps1 -Filter OrderTests -Headed             лише один клас і з вікном
   ./scripts/ui.ps1 -Filter StoreTests -Repeat 40 -Slow 300   шукати нестабільність #>
param(
    [ValidateSet('chrome', 'firefox', 'edge')][string[]]$Browser = 'chrome',
    [string]$Filter = '',
    [int]$Repeat = 1,          # скільки разів виконати тести, позначені Repeat.Runs
    [int]$Slow = 0,            # випадкова затримка відповідей API, до стількох мілісекунд
    [switch]$Headed)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot)
$before = @{}
foreach ($name in 'BROWSER', 'HEADED', 'REPEAT', 'SLOW') {
    $before[$name] = [Environment]::GetEnvironmentVariable($name)
}
try {
    $results = 'TestResults/ui'
    if (Test-Path $results) { Remove-Item $results -Recurse -Force }   # старі докази заплутають
    dotnet build tests/Shop.UiTests -v quiet --nologo
    if ($LASTEXITCODE) { throw 'Проєкт не збирається' }

    $env:HEADED = if ($Headed) { '1' } else { '' }
    $env:REPEAT = "$Repeat"
    $env:SLOW = "$Slow"
    $select = @()
    if ($Filter) { $select = '--filter', $Filter }

    $failed = @()
    foreach ($one in $Browser) {
        Write-Host "`n$one" -ForegroundColor Cyan
        $env:BROWSER = $one
        $log = '--logger', 'trx;LogFileName=results.trx', '--results-directory', "$results/$one"
        dotnet test tests/Shop.UiTests --no-build --nologo @select @log
        if ($LASTEXITCODE) { $failed += $one }
    }

    & "$PSScriptRoot/report.ps1" -Results $results
    if ($failed) {
        Write-Host "Є невдачі: $($failed -join ', ')" -ForegroundColor Red
        exit 1
    }
}
finally {
    foreach ($name in $before.Keys) {
        [Environment]::SetEnvironmentVariable($name, $before[$name])
    }
    Pop-Location
}
