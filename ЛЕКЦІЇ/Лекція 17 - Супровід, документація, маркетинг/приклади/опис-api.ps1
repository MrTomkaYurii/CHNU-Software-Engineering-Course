# Дослід 2. Опис API з коментарів у коді та застаріла адреса.
. "$PSScriptRoot/спільне.ps1"; Need dotnet '.NET SDK 10'
try {
    Start-App Receipts 5190; Start-App Shop.Api 5080
    $api = Invoke-RestMethod 'http://localhost:5080/openapi/v1.json'
    Title "OpenAPI $($api.openapi): адреси та їхній опис"
    foreach ($path in $api.paths.PSObject.Properties) { foreach ($op in $path.Value.PSObject.Properties) {
        '{0,-5} {1,-26} {2}{3}' -f $op.Name.ToUpper(), $path.Name, $op.Value.summary, $(if ($op.Value.deprecated) { '  [застаріла]' }) } }
    Title 'Опис замовлення дістався з коментарів ///'
    $api.components.schemas.NewOrder | ConvertTo-Json -Depth 5
    Title 'Стара адреса працює, але попереджає'
    Invoke-WebRequest -UseBasicParsing -Method Post 'http://localhost:5080/api/v2/orders' -ContentType 'application/json' -Body '{"shop":"North","goodsId":1,"quantity":2}' | Out-Null
    $old = Invoke-WebRequest -UseBasicParsing 'http://localhost:5080/api/v1/orders/1042'
    $old.Content; foreach ($h in 'Deprecation', 'Sunset', 'Link') { "${h}: $($old.Headers[$h])" }
}
finally { Stop-Apps }
