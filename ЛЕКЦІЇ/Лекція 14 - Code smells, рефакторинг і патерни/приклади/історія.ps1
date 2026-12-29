# Створює в тимчасовій теці справжній git-репозиторій: один крок рефакторингу дорівнює одному коміту.
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$src = Join-Path $PSScriptRoot 'код\src\Steps'
$dst = Join-Path ([IO.Path]::GetTempPath()) 'tspp-lecture14\історія'
if (Test-Path $dst) { Remove-Item $dst -Recurse -Force -Confirm:$false }
New-Item -ItemType Directory $dst | Out-Null
$names = @('Початковий код: клас-комбайн', 'Прибрати мертвий код, дати імена і сталі', 'Виділити методи, захисні вирази', 'Об''єкт-параметр та об''єкти-значення',
  'Перенести обчислення до Order і OrderLine', 'Доставка: switch -> Strategy', 'Знижки: перелік правил', 'Статуси: рядок -> State, сповіщення через подію', 'Поділити клас, залежності через конструктор', 'Документи: Template Method')
git -C $dst init -q
for ($i = 0; $i -lt $names.Count; $i++) {
  Get-ChildItem $dst -Filter *.cs | Remove-Item -Confirm:$false
  foreach ($f in Get-ChildItem (Join-Path $src ('{0:00}' -f $i)) -Filter *.cs) {
    $t = [IO.File]::ReadAllText($f.FullName) -replace 'Step\d\d', 'Shop'
    [IO.File]::WriteAllText((Join-Path $dst $f.Name), $t)
  }
  git -C $dst add -A
  git -C $dst -c user.name=student -c user.email=student@example.com -c core.autocrlf=false commit -q -m $names[$i]
}
git -C $dst -c core.quotepath=off log --reverse --stat --format='%n%h %s'
Write-Host "`nРепозиторій: $dst"
