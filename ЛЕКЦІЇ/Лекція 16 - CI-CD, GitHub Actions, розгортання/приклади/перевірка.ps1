. "$PSScriptRoot\спільне.ps1"; Need dotnet '.NET SDK 10'; Need-Docker
# Ті самі кроки, що в .github/workflows/ci.yml. Конвеєр не має робити нічого, чого не можна повторити на своєму комп'ютері.
$reports = Join-Path $temp 'reports'; if (Test-Path $reports) { Remove-Item $reports -Recurse }
function Step($name, [scriptblock]$action) {
    Title $name; $clock = [Diagnostics.Stopwatch]::StartNew(); & $action
    if ($LASTEXITCODE -ne 0) { Write-Host "Зупинка: $name" -ForegroundColor Red; exit 1 }
    '{0:0.0} с' -f $clock.Elapsed.TotalSeconds
}
Step 'Пакети' { dotnet restore Shop.slnx --locked-mode -v q }
Step 'Оформлення' { dotnet format Shop.slnx --verify-no-changes --no-restore }
Step 'Збірка' { dotnet build Shop.slnx -c Release --no-restore -v q --nologo }
Step 'Тести' { dotnet test Shop.slnx -c Release --no-build --nologo -v q --collect 'XPlat Code Coverage' --results-directory $reports | Select-String 'Passed!|Failed' }
Step 'Покриття' {
    dotnet tool restore | Out-Null
    dotnet reportgenerator "-reports:$reports/**/coverage.cobertura.xml" "-targetdir:$reports/coverage" '-reporttypes:TextSummary' '-assemblyfilters:+Shop.*;-*Tests' minimumCoverageThresholds:lineCoverage=80 | Select-String 'below'
    Get-Content "$reports/coverage/Summary.txt" | Select-String 'Line coverage|Branch coverage'
}
Step 'Файли конвеєра' { docker run --rm -v "${PWD}:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false .github/workflows/ci.yml; if ($LASTEXITCODE -eq 0) { 'помилок немає' } }
