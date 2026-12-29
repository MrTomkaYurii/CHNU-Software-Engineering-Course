# Дослід 1. Справжній інцидент за п'ять хвилин: чужа служба сповільнилася, а ми чекаємо без межі.
. "$PSScriptRoot/спільне.ps1"; Need dotnet '.NET SDK 10'; Need-Docker
$compose = @('compose', '-f', 'monitoring/compose.yaml')
function Post($url) { (Invoke-WebRequest -UseBasicParsing -Method Post $url).Content.Trim() }
function Say($text) { Write-Host ('{0:HH:mm:ss}  {1}' -f (Get-Date), $text) }
function Alerts {
    $answer = Invoke-RestMethod 'http://localhost:9090/api/v1/alerts'
    foreach ($a in $answer.data.alerts) { '{0} {1}' -f $a.labels.alertname, $a.state }
}
try {
    Title 'Запускаємо крамницю, службу чеків і прилади'
    Start-App Receipts 5190; Start-App Shop.Api 5080
    docker @compose up -d 2> $null
    Write-Host 'Панель: http://localhost:3000   Траси: http://localhost:16686   Сповіщення: http://localhost:9090/alerts'
    Start-Sleep 10
    Title 'Покупці: 10 замовлень і 20 переглядів каталогу за секунду'
    docker @compose --profile load run -d --rm --name tspp-k6 k6 | Out-Null
    $seen = ''
    $plan = @{ 60 = { Say "служба чеків сповільнилася: $(Post 'http://localhost:5190/delay/8000')" }
               180 = { Say "чергова вмикає прапорець: $(Post 'http://localhost:5080/ops/receipts/Queue')" }
               230 = { Say "служба чеків полагоджена: $(Post 'http://localhost:5190/delay/80')" } }
    Say 'покупці прийшли'
    for ($second = 0; $second -lt 300; $second++) {
        if ($plan.ContainsKey($second)) { & $plan[$second] }
        if ($second % 5 -eq 0) { $now = (Alerts) -join ', '; if ($now -ne $seen) { Say "сповіщення: $(if ($now) { $now } else { 'немає' })"; $seen = $now } }
        Start-Sleep 1
    }
    Title 'Останнє замовлення в журналі. За його TraceId знайдіть трасу в Jaeger'
    Get-Content (Join-Path $logs 'Shop.Api.log') -Encoding UTF8 | Where-Object { $_ -match 'Оформлено' } | Select-Object -Last 1
    Read-Host 'Панель і траси ще працюють. Натисніть Enter, щоб усе зупинити' | Out-Null
}
finally { Stop-Apps; docker rm -f tspp-k6 *> $null; docker @compose down *> $null }
