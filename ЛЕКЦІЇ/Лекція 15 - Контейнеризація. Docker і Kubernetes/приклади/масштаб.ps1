. "$PSScriptRoot\спільне.ps1"; Need-Cluster
Shop apply -f k8s\60-масштаб.yaml; Start-Sleep 25
Title 'Навантаження на дві хвилини: дев''ять запитів на секунду, кожен займає процесор на 20 мс'
Start-Load load 120s 'http://api/work?ms=20' 9 3
$clock = [Diagnostics.Stopwatch]::StartNew()
while ($clock.Elapsed.TotalSeconds -lt 240) { Start-Sleep 12; "{0,4:0} с  {1}" -f $clock.Elapsed.TotalSeconds, (Shop get hpa api --no-headers) }
Stop-Load load
Shop delete -f k8s\60-масштаб.yaml
