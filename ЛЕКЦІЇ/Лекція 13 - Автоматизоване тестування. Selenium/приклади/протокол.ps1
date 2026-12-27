# Розмова з браузером без жодної бібліотеки: лише HTTP і JSON за стандартом W3C WebDriver.
# Потрібні: запущений Grid (запустити.cmd, пункт 6) і крамниця (пункт 1).
param([string]$Grid = 'http://localhost:4444', [string]$Site = 'http://127.0.0.1:5600')
[Console]::OutputEncoding = [Text.Encoding]::UTF8
[Net.ServicePointManager]::Expect100Continue = $false      # Grid відмовляється пересилати заголовок Expect
function Send-Command($Method, $Path, $Body) {
    $p = @{ Method = $Method; Uri = "$Grid$Path"; ContentType = 'application/json; charset=utf-8'; UseBasicParsing = $true }
    if ($null -ne $Body) { $p.Body = $Body }
    Write-Host "`n$Method $Path" -ForegroundColor Cyan; if ($Body) { Write-Host "  $Body" }
    try { $text = (Invoke-WebRequest @p).Content }
    catch { $r = $_.Exception.Response; $text = $_.ErrorDetails.Message; Write-Host "  HTTP $([int]$r.StatusCode)" -ForegroundColor Yellow }
    if ($text -is [byte[]]) { $text = [Text.Encoding]::UTF8.GetString($text) }
    $value = ($text | ConvertFrom-Json).value
    if ($value.error) { Write-Host "  $($value.error): $(($value.message -split "`n")[0])" } else { $s = if ($null -eq $value) { 'null' } else { $value | ConvertTo-Json -Compress -Depth 3 }; Write-Host "  $($s.Substring(0, [Math]::Min(160, $s.Length)))" }
    $value
}
$session = Send-Command POST '/session' '{"capabilities":{"alwaysMatch":{"browserName":"chrome","goog:chromeOptions":{"args":["--headless=new"]}}}}'
$s = "/session/$($session.sessionId)"
try {
    $null = Send-Command POST "$s/url" "{`"url`":`"$Site/`"}"
    $null = Send-Command POST "$s/element" '{"using":"css selector","value":"[data-testid=add-TEA]"}'      # товари ще не завантажилися
    Start-Sleep -Seconds 1
    $e = Send-Command POST "$s/element" '{"using":"css selector","value":"[data-testid=add-TEA]"}'
    $id = $e.'element-6066-11e4-a52e-4f735466cecf'
    $null = Send-Command POST "$s/element/$id/click" '{}'
    $null = Send-Command GET "$s/title"
}
finally { $null = Send-Command DELETE $s }
