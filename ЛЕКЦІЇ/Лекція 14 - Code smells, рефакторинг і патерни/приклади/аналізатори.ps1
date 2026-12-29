# Копіює кроки в тимчасову теку, вмикає всі правила аналізаторів .NET і рахує попередження для кроків 00 і 09.
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$dst = Join-Path ([IO.Path]::GetTempPath()) 'tspp-lecture14\аналіз'
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'код\src\Steps') $dst -Recurse -Force
Set-Content (Join-Path $dst '.editorconfig') "root = true`n[*.cs]`ndotnet_diagnostic.CA1502.severity = warning`n"
Set-Content (Join-Path $dst 'CodeMetricsConfig.txt') 'CA1502(Method): 15'
Set-Content (Join-Path $dst 'Steps\Steps.csproj') '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0</TargetFramework><RollForward>LatestMajor</RollForward><Nullable>enable</Nullable><ImplicitUsings>enable</ImplicitUsings><EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild><AnalysisMode>All</AnalysisMode></PropertyGroup><ItemGroup><AdditionalFiles Include="../CodeMetricsConfig.txt" /></ItemGroup></Project>'
$out = dotnet build (Join-Path $dst 'Steps') --no-incremental | Select-String '\\(00|09)\\(\w+\.cs\(\d+,\d+\)): warning (\w+): (.+?) \(http' | ForEach-Object { [pscustomobject]@{ Крок = $_.Matches[0].Groups[1].Value; Місце = $_.Matches[0].Groups[2].Value; Правило = $_.Matches[0].Groups[3].Value; Текст = $_.Matches[0].Groups[4].Value } } | Sort-Object Крок, Місце, Правило -Unique
$out | Group-Object Крок, Правило -NoElement | Sort-Object Count -Descending | Format-Table -AutoSize
$out | Group-Object Крок -NoElement | Format-Table -AutoSize
$out | Where-Object Правило -eq 'CA1502' | Format-List
