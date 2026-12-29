. "$PSScriptRoot\спільне.ps1"; Need-Docker
docker rm -f tspp16-schema *> $null
docker run -d --name tspp16-schema -e POSTGRES_PASSWORD=dev-only-1 postgres:17-alpine | Out-Null
do { Start-Sleep 1; docker exec tspp16-schema psql -h localhost -U postgres -c 'select 1' *> $null } while ($LASTEXITCODE -ne 0)
function Run-File($file) { Get-Content "db\$file" -Raw -Encoding utf8 | docker exec -i tspp16-schema psql -U postgres -q -v ON_ERROR_STOP=1 }
function Try-Version($name, $column) {
    # Версія програми це її запити: записати замовлення й прочитати його та старе, перше.
    $sql = "insert into orders($column, sku) values ('+380991234567','CUP'); select count($column) from orders where id in (1, (select max(id) from orders));"
    $answer = docker exec tspp16-schema psql -U postgres -qtA -v ON_ERROR_STOP=1 -c $sql 2>&1 | ForEach-Object { "$_" }
    $text = if ($LASTEXITCODE -ne 0) { "ПАДАЄ: $(@($answer)[0])" } elseif (@($answer)[-1] -ne '2') { 'працює, але старе замовлення без телефону' } else { 'працює' }
    "  $name  $text"
}
function Both { Try-Version 'версія 1 (phone)         ' phone; Try-Version 'версія 2 (customer_phone)' customer_phone }
Title 'Початок';                       Run-File 0-start.sql; Both
Title 'Перейменування одним кроком';   Run-File bad-rename.sql; Both
Title 'Знову спочатку. 1. Розширити';  Run-File 0-start.sql; Run-File 1-expand.sql; Both
Title '2. Перенести';                  Run-File 2-migrate.sql; Both
Title '3. Звузити';                    Run-File 3-contract.sql; Both
docker rm -f tspp16-schema | Out-Null
