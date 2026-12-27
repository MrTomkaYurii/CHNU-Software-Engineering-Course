<# Три звіти про покриття: лише модульні тести, лише інтеграційні, разом.
   ./scripts/coverage.ps1                         лише звіти
   ./scripts/coverage.ps1 -Lines 80 -Branches 60  ще й поріг: якщо нижче, код завершення не нуль #>
param([int]$Lines = 0, [int]$Branches = 0)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    if (Test-Path coverage) { Remove-Item coverage -Recurse -Force }     # інакше у звіт потраплять старі прогони
    dotnet tool restore | Out-Null
    dotnet build -v quiet --nologo
    if ($LASTEXITCODE) { throw 'Рішення не збирається' }

    foreach ($project in Get-ChildItem tests -Directory) {
        $kind = if ($project.Name -like '*IntegrationTests') { 'integration' } else { 'unit' }
        dotnet test $project.FullName --no-build --nologo --settings coverage.runsettings --collect 'XPlat Code Coverage' --results-directory "coverage/raw/$kind"
        if ($LASTEXITCODE) { throw "Тести $($project.Name) не пройшли" }
    }

    foreach ($kind in 'unit', 'integration', '*') {
        $name = if ($kind -eq '*') { 'all' } else { $kind }
        dotnet reportgenerator "-reports:coverage/raw/$kind/**/*.xml" "-targetdir:coverage/$name" '-reporttypes:Html;TextSummary' '-verbosity:Warning'
        Write-Host "`n$name" -ForegroundColor Cyan
        Select-String 'Line coverage|Branch coverage' "coverage/$name/Summary.txt" | ForEach-Object { $_.Line }
    }

    dotnet reportgenerator '-reports:coverage/raw/**/*.xml' '-targetdir:coverage/threshold' '-reporttypes:TextSummary' '-verbosity:Warning' "minimumCoverageThresholds:lineCoverage=$Lines" "minimumCoverageThresholds:branchCoverage=$Branches"
    if ($LASTEXITCODE) { Write-Host 'Покриття нижче за поріг' -ForegroundColor Red; exit 1 }
}
finally { Pop-Location }
