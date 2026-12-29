# Навантаження: кілька покупців безперервно просять каталог, а сценарій рахує відповіді.
#   ./load.ps1                                    30 секунд на http://localhost:5090
#   ./load.ps1 -Seconds 60 -Url http://localhost:5091
#   ./load.ps1 -HostName biblioteka.localhost -Path /api/books      Ingress з окремим хостом
# Якщо Windows не дозволяє запускати сценарії:
#   powershell -ExecutionPolicy Bypass -File load.ps1
param([string]$Url = "http://localhost:5090", [string]$Path = "/api/catalog?storeId=1", [int]$Seconds = 30, [int]$Buyers = 8,
      [string]$HostName = "")
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Net.Http
[Net.ServicePointManager]::DefaultConnectionLimit = 100
$client = [Net.Http.HttpClient]::new()
$client.Timeout = [TimeSpan]::FromSeconds(5)
if ($HostName) { $client.DefaultRequestHeaders.Host = $HostName }     # назва, за якою Ingress вибирає правило
$client.DefaultRequestHeaders.ConnectionClose = $true        # щоразу нове з'єднання, як у різних покупців

$codes = @{}; $total = 0; $bad = 0; $second = 0; $badThisSecond = 0; $sentThisSecond = 0
$clock = [Diagnostics.Stopwatch]::StartNew()
$running = @(1..$Buyers | ForEach-Object { $client.GetAsync("$Url$Path") })
while ($running.Count) {
    $i = [Threading.Tasks.Task]::WaitAny([Threading.Tasks.Task[]]$running)
    $task = $running[$i]
    if ($task.IsCanceled) { $code = "немає відповіді за 5 с" }
    elseif ($task.IsFaulted) { $code = "з'єднання не встановлено" }
    else { $code = [string][int]$task.Result.StatusCode; $task.Result.Dispose() }
    $codes[$code] = 1 + $codes[$code]; $total++; $sentThisSecond++
    if ($code -ne "200") { $bad++; $badThisSecond++ }
    if ($clock.Elapsed.TotalSeconds -ge $second + 1) {
        if ($badThisSecond) { Write-Host ("{0,3} с: запитів {1}, невдалих {2}" -f ($second + 1), $sentThisSecond, $badThisSecond) }
        $second = [int][Math]::Floor($clock.Elapsed.TotalSeconds); $badThisSecond = 0; $sentThisSecond = 0
    }
    if ($clock.Elapsed.TotalSeconds -lt $Seconds) { Start-Sleep -Milliseconds 5; $running[$i] = $client.GetAsync("$Url$Path") }
    else { $running = @(for ($k = 0; $k -lt $running.Count; $k++) { if ($k -ne $i) { $running[$k] } }) }
}
Write-Host ("Запитів {0} за {1} с, невдалих {2}" -f $total, $Seconds, $bad)
foreach ($code in $codes.Keys | Sort-Object) { Write-Host ("  {0}: {1}" -f $code, $codes[$code]) }
