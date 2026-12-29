<# Кілька прогонів тестів інтерфейсу поспіль. Зупиняється на першому, що впав.
   ./scripts/repeat.ps1                                      десять разів тести замовлення
   ./scripts/repeat.ps1 -Times 20 -Filter IssueTests         двадцять разів інший клас #>
param([int]$Times = 10, [string]$Filter = 'OrderTests')
$ErrorActionPreference = 'Stop'
$env:DOTNET_CLI_UI_LANGUAGE = 'en'                       # слово «Passed» однакове на кожному комп'ютері
$project = Join-Path (Split-Path $PSScriptRoot) 'tests/Shop.UiTests'

dotnet build $project -v quiet --nologo
if ($LASTEXITCODE) { throw 'Проєкт не збирається' }

for ($i = 1; $i -le $Times; $i++) {
    $clock = [Diagnostics.Stopwatch]::StartNew()
    $log = dotnet test $project --no-build --nologo --filter "FullyQualifiedName~$Filter" 2>&1
    $code = $LASTEXITCODE
    $total = $log | Select-String 'Passed!|Failed!' | Select-Object -Last 1
    if ($code -or -not $total) {                          # впав або нічого не запустилося
        $log | ForEach-Object { "$_" }
        Write-Host "Прогін $i із ${Times}: невдача" -ForegroundColor Red
        exit 1
    }
    $passed = if ("$total" -match 'Passed:\s+(\d+)') { $Matches[1] }
    'Прогін {0,2}: пройшло {1}, {2:n1} с' -f $i, $passed, $clock.Elapsed.TotalSeconds
}
Write-Host "Усі $Times прогонів зелені" -ForegroundColor Green
