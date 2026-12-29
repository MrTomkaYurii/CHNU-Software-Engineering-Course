. "$PSScriptRoot\спільне.ps1"; Need-Cluster
function Update-UnderLoad($name, $image) {
    Start-Load $name 40s; Start-Sleep 4
    Shop set image deploy/api "api=$image" | Out-Null
    kubectl -n shop rollout status deploy/api | Select-Object -Last 1
    Stop-Load $name
}
Shop apply -f k8s\40-api.yaml | Out-Null; kubectl -n shop rollout status deploy/api | Out-Null
Title 'Оновлення 1.0 -> 1.1 із пробами та паузою перед зупинкою'
Update-UnderLoad good kramnytsia/shop-api:1.1
Title 'Те саме без проб і паузи'
$path = '/spec/template/spec/containers/0'
$patch = "[{'op':'remove','path':'$path/startupProbe'},{'op':'remove','path':'$path/readinessProbe'},{'op':'remove','path':'$path/lifecycle'}]" -replace "'", '"'
$file = Join-Path $temp 'patch.json'; [IO.File]::WriteAllText($file, $patch)
Shop patch deploy api --type=json --patch-file $file | Out-Null; kubectl -n shop rollout status deploy/api | Out-Null; Start-Sleep 5
Update-UnderLoad bad kramnytsia/shop-api:1.0
Title 'Версія, якої не існує: старі копії працюють далі'
Shop apply -f k8s\40-api.yaml | Out-Null; kubectl -n shop rollout status deploy/api | Out-Null
Shop set image deploy/api api=kramnytsia/shop-api:9.9; Start-Sleep 20
Shop get pods -l app=api
Shop rollout undo deploy/api | Select-Object -Last 1
kubectl -n shop rollout status deploy/api
