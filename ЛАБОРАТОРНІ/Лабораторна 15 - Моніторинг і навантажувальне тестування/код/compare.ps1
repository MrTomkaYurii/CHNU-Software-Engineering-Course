# Порівнює прогони k6: читає файли з теки results і друкує їх поруч.
#   ./compare.ps1                       усі прогони звичайного навантаження
#   ./compare.ps1 before-*, after-*     лише названі; можна з зірочкою
# Якщо Windows не дозволяє запускати сценарії:
#   powershell -ExecutionPolicy Bypass -File compare.ps1
param([Parameter(ValueFromRemainingArguments)][string[]]$Names = @("*"))
$ErrorActionPreference = "Stop"
$files = foreach ($name in $Names) { Get-ChildItem "results/$($name.Trim(',')).json" -ErrorAction SilentlyContinue }
$runs = @($files | Sort-Object LastWriteTime -Unique | ForEach-Object { [IO.File]::ReadAllText($_.FullName) | ConvertFrom-Json } | Where-Object { $_.kind -eq "load" })
if (-not $runs) { Write-Host "У теці results немає прогонів load.js з такою назвою"; exit 1 }
function Seconds($ms) { "{0:0.00}" -f ($ms / 1000) }
$runs | ForEach-Object {
    [pscustomobject]@{
        "Прогін" = $_.name; "Покупців" = $_.users; "Секунд" = $_.seconds
        "Сторінок/с" = "{0:0.0}" -f $_.perSecond
        "Половина, с" = Seconds $_.med; "95 %, с" = Seconds $_.p95
        "Помилок, %" = "{0:0.0}" -f (100 * $_.failed)
        "НФВ-1" = $(if ($_.ok) { "так" } else { "НІ" })
    }
} | Format-Table -AutoSize | Out-String -Width 120
