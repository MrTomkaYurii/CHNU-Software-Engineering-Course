<# Три звіти про покриття: лише модульні тести, лише інтеграційні, разом.
   ./scripts/coverage.ps1                          лише звіти
   ./scripts/coverage.ps1 -Lines 80 -Branches 60   ще й поріг: нижче — код завершення 1 #>
param([int]$Lines = 0, [int]$Branches = 0)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    # інакше у звіт потраплять старі прогони
    if (Test-Path coverage) { Remove-Item coverage -Recurse -Force }
    dotnet tool restore | Out-Null
    dotnet build -v quiet --nologo
    if ($LASTEXITCODE) { throw 'Рішення не збирається' }

    $what = '--settings', 'coverage.runsettings', '--collect', 'XPlat Code Coverage'
    foreach ($project in Get-ChildItem tests -Directory) {
        $kind = 'unit'
        if ($project.Name -like '*IntegrationTests') { $kind = 'integration' }
        $where = '--results-directory', "coverage/raw/$kind"
        dotnet test $project.FullName --no-build --nologo @what @where
        if ($LASTEXITCODE) { throw "Тести $($project.Name) не пройшли" }
    }

    foreach ($name in 'unit', 'integration', 'all') {
        $kind = $name
        if ($name -eq 'all') { $kind = '*' }
        $from = "-reports:coverage/raw/$kind/**/*.xml"
        $to = "-targetdir:coverage/$name", '-reporttypes:Html;TextSummary'
        dotnet reportgenerator $from $to '-verbosity:Warning'
        Write-Host "`n$name" -ForegroundColor Cyan
        Get-Content "coverage/$name/Summary.txt" | Select-String '(Line|Branch) cov' |
            ForEach-Object { $_.Line }
    }

    $min = 'minimumCoverageThresholds'
    $limits = "${min}:lineCoverage=$Lines", "${min}:branchCoverage=$Branches"
    $to = '-targetdir:coverage/threshold', '-reporttypes:TextSummary'
    dotnet reportgenerator '-reports:coverage/raw/**/*.xml' $to '-verbosity:Warning' $limits
    if ($LASTEXITCODE) {
        Write-Host 'Покриття нижче за поріг' -ForegroundColor Red
        exit 1
    }
}
finally { Pop-Location }
