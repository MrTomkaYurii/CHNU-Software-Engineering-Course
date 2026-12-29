# Дослід 7. Індекс супроводжуваності OrderManager до й після рефакторингу з лекції 14.
. "$PSScriptRoot/спільне.ps1"; Need dotnet '.NET SDK 10'
$steps = Get-ChildItem (Join-Path $PSScriptRoot '../..') -Directory -Filter 'Лекція 14*' | ForEach-Object { Join-Path $_.FullName 'приклади/код/src/Steps' }
if (-not $steps) { Write-Host 'Поруч немає теки лекції 14: потрібен увесь репозиторій курсу.' -ForegroundColor Yellow; exit 1 }
dotnet run tools/maintainability.cs '--' "$steps/00" "$steps/09"
