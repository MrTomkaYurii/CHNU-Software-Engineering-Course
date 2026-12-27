# Перевірка живого застосунку: замовлення проходить увесь шлях, від оформлення до видачі.
#   ./smoke.ps1                              адреса http://localhost:5080, ключ банку з файлу .env
#   ./smoke.ps1 -Url http://localhost:5081 -BankKey мій-ключ
# Якщо Windows не дозволяє запускати сценарії:
#   powershell -ExecutionPolicy Bypass -File smoke.ps1
param([string]$Url = "http://localhost:5080", [string]$BankKey = $env:BANK_CALLBACK_KEY)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

if (-not $BankKey -and (Test-Path .env)) {
    $BankKey = ((Get-Content .env) -match '^BANK_CALLBACK_KEY=') -replace '^BANK_CALLBACK_KEY=', '' | Select-Object -First 1
}

function Send($Method, $Path, $Body, $Headers = @{}) {
    $request = @{ Method = $Method; Uri = "$Url$Path"; Headers = $Headers; TimeoutSec = 15 }
    if ($Body) {
        $request.Body = $Body | ConvertTo-Json -Depth 5
        $request.ContentType = "application/json; charset=utf-8"
    }
    Invoke-RestMethod @request
}
function Say($Step, $Result) { Write-Host ("{0,-22} {1}" -f $Step, $Result) }

$phone = "+380501234567"
Say "Готовність" (Send Get "/health/ready")
Say "Каталог" "$((Send Get '/api/catalog?storeId=1').Count) товарів"

$placed = Send Post "/api/orders" @{
    storeId = 1; name = "Перевірка"; phone = $phone; email = "smoke@example.com"
    lines = @(@{ sku = "CHO-01"; quantity = 1 })
}
$number = $placed.orderNumber
$order = Send Get "/api/orders/${number}?phone=$([uri]::EscapeDataString($phone))"
Say "Оформлено" "$number, $($order.total) грн"

$paid = Send Post "/api/payments" @{
    orderNumber = $number; operationId = "smoke-$([guid]::NewGuid().ToString('N'))"
    amount = $order.total; approved = $true
} @{ "X-Bank-Key" = $BankKey }
Say "Оплата" $paid.outcome

$token = (Send Post "/api/auth/login" @{ login = "cashier1"; password = "Shop-2026" }).token
$cashier = @{ Authorization = "Bearer $token" }
Send Post "/api/store/orders/$number/ready" $null $cashier | Out-Null
$code = (Send Get "/api/orders/${number}?phone=$([uri]::EscapeDataString($phone))").pickupCode
Say "Зібрано" "код видачі $code"
Send Post "/api/store/orders/$number/issue" @{ code = $code } $cashier | Out-Null

$order = Send Get "/api/orders/${number}?phone=$([uri]::EscapeDataString($phone))"
Say "Стан" $order.state
if ($order.state -ne "Issued") { Write-Error "Замовлення мало стати виданим"; exit 1 }
Write-Host "Усе гаразд."
