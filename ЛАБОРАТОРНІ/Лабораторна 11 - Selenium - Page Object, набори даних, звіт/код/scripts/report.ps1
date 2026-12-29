<# Складає TestResults/ui/report.html з файлів results.trx усіх браузерів і збережених доказів.
   Звіт відповідає на три запитання: що зламалося, де саме і чим це підтверджено. #>
param([string]$Results = 'TestResults/ui')
$ErrorActionPreference = 'Stop'
function Html($text) { [Net.WebUtility]::HtmlEncode("$text") }

$runs = foreach ($file in Get-ChildItem $Results -Recurse -Filter *.trx) {
    $browser = $file.Directory.Name
    foreach ($r in ([xml](Get-Content $file -Raw -Encoding UTF8)).TestRun.Results.UnitTestResult) {
        if ($r.outcome -eq 'NotExecuted') { continue }                  # пропущені й досліди
        $steps = "$($r.Output.StdOut)"
        [pscustomobject]@{
            Test     = $r.testName -replace '^Shop\.UiTests\.|\(_: \d+\)$', ''   # повтори разом
            Browser  = $browser
            Passed   = $r.outcome -eq 'Passed'
            Started  = "$($r.startTime)"
            Seconds  = [TimeSpan]::Parse($r.duration).TotalSeconds
            Message  = "$($r.Output.ErrorInfo.Message)"
            Place    = if ("$($r.Output.ErrorInfo.StackTrace)" -match '(\w+Tests\.cs):line (\d+)') {
                           "$($Matches[1]), рядок $($Matches[2])" }
            Steps    = $steps
            Version  = if ($steps -match 'Браузер: (.+)') { $Matches[1].Trim() }
            Evidence = if ($steps -match 'Докази: (.+)') { $Matches[1].Trim() }
        }
    }
}
if (-not $runs) { throw "У теці $Results немає результатів: жоден тест не виконано" }

$browsers = @($runs.Browser | Sort-Object -Unique)
$bad = @($runs | Where-Object { -not $_.Passed })
$html = New-Object Text.StringBuilder
function Add($line) { [void]$html.AppendLine($line) }

Add @'
<!doctype html><html lang="uk"><head><meta charset="utf-8"><title>Звіт про тести інтерфейсу</title><style>
body{font:15px/1.5 "Segoe UI",Arial,sans-serif;max-width:1080px;margin:24px auto;padding:0 16px;color:#1B2430}
table{border-collapse:collapse;width:100%}th,td{border:1px solid #cfd5dc;padding:5px 9px;text-align:left}
th{background:#eef1f4}.ok{color:#1d6b3a}.bad{color:#b3261e;font-weight:600}
article{border:1px solid #cfd5dc;border-left:5px solid #b3261e;border-radius:4px;padding:4px 16px 14px;margin:18px 0}
pre{background:#f6f7f9;padding:10px;white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.45 Consolas,monospace}
img{max-width:100%;border:1px solid #cfd5dc}</style></head><body><h1>Звіт про тести інтерфейсу</h1>
'@
$kind = if ($bad) { 'bad' } else { 'ok' }
Add ("<p>{0:dd.MM.yyyy HH:mm}. Виконано {1}, <span class='{2}'>невдач {3}</span>, разом {4:n0} с.</p><ul>" -f
    (Get-Date), @($runs).Count, $kind, $bad.Count, ($runs | Measure-Object Seconds -Sum).Sum)
foreach ($v in $runs.Version | Where-Object { $_ } | Sort-Object -Unique) { Add "<li>$(Html $v)</li>" }
Add '</ul>'

$shown = @($bad | Group-Object Test, Browser | ForEach-Object { $_.Group | Select-Object -First 3 })
foreach ($r in $shown) {
    Add "<article><h2>$(Html $r.Test)</h2><p>Браузер: $($r.Browser). Місце: $(Html $r.Place)</p>"
    Add "<h3>Що сталося</h3><pre>$(Html $r.Message)</pre><h3>Кроки</h3><pre>$(Html $r.Steps)</pre>"
    if ($r.Evidence) {
        $folder = [Uri]::EscapeUriString($r.Evidence)
        Add "<p><a href='$folder/page.html'>Розмітка сторінки</a>"
        if (Test-Path -LiteralPath "$Results/$($r.Evidence)/console.txt") {
            Add " · <a href='$folder/console.txt'>консоль браузера</a>"
        }
        Add "</p><img src='$folder/screenshot.png' alt='Екран у мить падіння'>"
    }
    Add '</article>'
}

if ($shown.Count -lt $bad.Count) { Add '<p>Для кожного тесту показано перші три падіння.</p>' }
Add '<h2>Усі тести</h2><table><tr><th>Тест</th>'
foreach ($b in $browsers) { Add "<th>$b</th>" }
Add '</tr>'
foreach ($group in $runs | Group-Object Test | Sort-Object Name) {
    Add "<tr><td>$(Html $group.Name)</td>"
    foreach ($b in $browsers) {
        $mine = @($group.Group | Where-Object Browser -eq $b | Sort-Object Started)
        $lost = @($mine | Where-Object { -not $_.Passed }).Count
        $first = if ($lost -and $mine[0].Passed -eq $false) { ', зокрема найперший' }
        $time = ($mine | Measure-Object Seconds -Average).Average
        if (-not $mine) { Add '<td></td>' }
        elseif ($mine.Count -gt 1) {
            $kind = if ($lost) { 'bad' } else { 'ok' }
            Add ("<td class='{0}'>упав {1} із {2}{4}, по {3:n1} с</td>" -f
                $kind, $lost, $mine.Count, $time, $first)
        }
        elseif ($lost) { Add ("<td class='bad'>упав, {0:n1} с</td>" -f $time) }
        else { Add ("<td class='ok'>пройшов, {0:n1} с</td>" -f $time) }
    }
    Add '</tr>'
}
Add '</table></body></html>'

$path = Join-Path (Resolve-Path $Results) 'report.html'
[IO.File]::WriteAllText($path, $html.ToString(), (New-Object Text.UTF8Encoding $true))
Write-Host "Звіт: $Results/report.html"
