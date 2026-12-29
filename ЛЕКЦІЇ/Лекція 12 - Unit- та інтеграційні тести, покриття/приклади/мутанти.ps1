# Stryker не працює з кирилицею в шляху та з рушієм VSTest, тому готуємо копію в тимчасовій теці.
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot 'код'
$dst = Join-Path ([IO.Path]::GetTempPath()) 'tspp-lecture12-mut'
if (Test-Path -LiteralPath $dst) { Remove-Item -LiteralPath $dst -Recurse -Force }
New-Item -ItemType Directory $dst | Out-Null
Copy-Item -Path (Join-Path $src 'src'), (Join-Path $src 'tests'), (Join-Path $src '.config') -Destination $dst -Recurse
$unit = Join-Path $dst 'tests\Orders.UnitTests'
Remove-Item -LiteralPath (Join-Path $unit 'Lessons') -Recurse -Force

$props = [IO.File]::ReadAllText((Join-Path $src 'Directory.Build.props')) -replace '(?m)^\s*<(LectureTemp|BaseIntermediateOutputPath|BaseOutputPath)>.*\r?\n', ''
[IO.File]::WriteAllText((Join-Path $dst 'Directory.Build.props'), $props)
$proj = Join-Path $unit 'Orders.UnitTests.csproj'
$text = [IO.File]::ReadAllText($proj) -replace '(?m)^.*(Microsoft\.NET\.Test\.Sdk|xunit\.runner\.visualstudio|coverlet\.collector).*\r?\n', '' -replace 'xunit\.v3\.mtp-off', 'xunit.v3'
[IO.File]::WriteAllText($proj, $text)
[IO.File]::WriteAllText((Join-Path $dst 'global.json'), '{"test":{"runner":"Microsoft.Testing.Platform"}}')
[IO.File]::WriteAllText((Join-Path $unit 'stryker-config.json'), '{"stryker-config":{"project":"Orders.Bll.csproj","test-runner":"mtp","reporters":["html","progress","json"],"thresholds":{"high":90,"low":75,"break":0}}}')

Set-Location -LiteralPath $unit
dotnet tool restore | Out-Null
dotnet stryker -O (Join-Path $dst 'report') @args
$html = Join-Path $dst 'report\reports\mutation-report.html'
if ((Test-Path $html) -and -not $env:NO_OPEN) { Start-Process $html }
