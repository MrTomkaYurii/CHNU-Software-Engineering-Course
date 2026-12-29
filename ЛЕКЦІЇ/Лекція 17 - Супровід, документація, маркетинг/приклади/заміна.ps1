# Дослід 3. Strangler Fig: посередник поступово переводить адреси зі старої системи на нову.
. "$PSScriptRoot/спільне.ps1"; Need dotnet '.NET SDK 10'
$routes = Join-Path $logs 'routes.json'
$asks = @(@('GET', '/catalog'), @('GET', '/api/v2/orders/1'), @('POST', '/api/v2/orders'), @('GET', '/reports/day'))
function Use-Step($n) { Copy-Item "src/Gateway/steps/$n.json" $routes -Force; Start-Sleep 2 }
function Show($n) {
    $line = "крок $n  "
    foreach ($ask in $asks) {
        $body = if ($ask[0] -eq 'POST') { '{"shop":"North","goodsId":1,"quantity":1}' } else { $null }
        $request = New-Object Net.Http.HttpRequestMessage (New-Object Net.Http.HttpMethod $ask[0]), "http://localhost:5070$($ask[1])"
        if ($body) { $request.Content = New-Object Net.Http.StringContent $body, ([Text.Encoding]::UTF8), 'application/json' }
        $answer = $http.SendAsync($request).Result
        $line += ' {0,-22} {1,-5}' -f "$($ask[0]) $($ask[1])", ($answer.Headers.GetValues('X-Served-By') -join ',')
    }
    $line
}
Add-Type -AssemblyName System.Net.Http
$http = New-Object Net.Http.HttpClient
try {
    Use-Step 0
    Start-App OldShop 5060; Start-App Receipts 5190; Start-App Shop.Api 5080; Start-App Gateway 5070 @("--routes=`"$routes`"")
    Title 'Хто відповідає на ту саму адресу'
    foreach ($n in 0..3) { Use-Step $n; Show $n }
    Title 'Відкат: повертаємо файл кроку 1, програм не перезапускаємо'
    Use-Step 1; Show 1
}
finally { Stop-Apps }
Title 'Звірка залишків після перенесення: стара система, нова система'
dotnet run tools/reconcile.cs '--' data/залишки-стара.csv data/залишки-нова.csv; "код виходу $LASTEXITCODE"
