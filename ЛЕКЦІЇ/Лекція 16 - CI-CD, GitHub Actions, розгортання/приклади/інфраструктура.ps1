. "$PSScriptRoot\спільне.ps1"; Need-Docker; Need terraform 'winget install Hashicorp.Terraform'
$env:TF_DATA_DIR = Join-Path $temp 'terraform'; $state = "-state=$temp\shop.tfstate"
Set-Location infra
function Plan { terraform plan -input=false -no-color $state @args | Select-String -CaseSensitive '^\s+~ (memory|resource)|will be|^Plan|No changes' | ForEach-Object { "  $($_.Line.Trim())" } }
Title 'Підготовка'; terraform init -input=false -no-color "-lockfile=readonly" 2>$null | Select-String 'Installed|initialized!'
if ($LASTEXITCODE -ne 0) { terraform init -input=false -no-color | Select-String 'Installed|initialized!' }
Title '1. План: чого бракує'; Plan | Select-String 'will be|Plan:'
Title '2. Застосувати'; terraform apply -auto-approve -input=false -no-color $state | Select-String -CaseSensitive 'Creation complete|^Apply|^address'
Title '3. Ще раз: ідемпотентність'; Plan
Title '4. Хтось змінив пам''ять руками. План показує дрейф'; docker update --memory 512m --memory-swap 1g tspp16-db | Out-Null; Plan
Title '5. Повернути до описаного'; terraform apply -auto-approve -input=false -no-color $state | Select-String 'Modifications|Apply'
Title '6. Прибрати'; terraform destroy -auto-approve -input=false -no-color $state | Select-String 'Destroy complete'
