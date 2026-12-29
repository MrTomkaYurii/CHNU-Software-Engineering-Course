# Дослід 5. Перевірка документації: спершу справної, потім зіпсованої копії.
. "$PSScriptRoot/спільне.ps1"; Need dotnet '.NET SDK 10'
Title 'Документація кейсу'
dotnet run tools/links.cs '--' docs 2026-12-29; "код виходу $LASTEXITCODE"
Title 'Копія, де перейменували файл, змінили заголовок і забули про власника'
$copy = Join-Path $logs 'docs'
if (Test-Path $copy) { Remove-Item -Recurse -Force $copy }
Copy-Item -Recurse docs $copy
Rename-Item "$copy/пояснення/резерв.md" 'строк-резерву.md'
$utf8 = [Text.UTF8Encoding]::new($false)
$file = "$copy/інструкції/видати-замовлення.md"; [IO.File]::WriteAllText($file, [IO.File]::ReadAllText($file).Replace('## Покупець забув код', '## Коду немає'), $utf8)
$file = "$copy/довідник/стани.md"; [IO.File]::WriteAllText($file, [IO.File]::ReadAllText($file).Replace('власник: Андрій, розробка', '').Replace('2026-12-20', '2026-03-02'), $utf8)
dotnet run tools/links.cs '--' $copy 2026-12-29; "код виходу $LASTEXITCODE"
