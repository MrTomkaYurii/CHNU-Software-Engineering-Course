. "$PSScriptRoot\спільне.ps1"; Need-Docker; Need terraform 'winget install Hashicorp.Terraform'
$env:TF_DATA_DIR = Join-Path $temp 'terraform'; $state = "-state=$(Join-Path $temp 'shop.tfstate')"
Set-Location infra
function Plan { terraform plan -input=false -no-color $state | Lines '^~ (memory|resource)|will be|^Plan|^No changes' }
function Apply { terraform apply -auto-approve -input=false -no-color $state | Lines 'Creation complete|Modifications complete|^Apply|^address' }
Title 'Підготовка: завантажити провайдер, указаний у файлі замка'
terraform init -input=false -no-color | Lines '^- Installed|initialized!'
Title '1. План: чого бракує'; Plan
Title '2. Застосувати'; Apply
Title '3. Ще раз: ідемпотентність'; Plan
Title '4. Хтось змінив памʼять руками. План показує дрейф'
docker update --memory 512m --memory-swap 1g tspp16-db | Out-Null; Plan
Title '5. Повернути до описаного'; Apply
Title '6. Прибрати'; terraform destroy -auto-approve -input=false -no-color $state | Lines 'Destruction complete|^Destroy complete'
