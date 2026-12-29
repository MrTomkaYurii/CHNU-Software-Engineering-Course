. "$PSScriptRoot\спільне.ps1"; Need-Cluster
$url = 'http://traefik.traefik'
function Set-Weight($green) {
    $patch = "[{`"op`":`"replace`",`"path`":`"/spec/rules/0/backendRefs/0/weight`",`"value`":$(100 - $green)},{`"op`":`"replace`",`"path`":`"/spec/rules/0/backendRefs/1/weight`",`"value`":$green}]"
    kubectl patch httproute shop --type json --patch-file (New-Item -Force "$temp\weight.json" -Value $patch).FullName | Out-Null; Start-Sleep 3
}
# Правило: якщо помилок у канарки понад 2 %, повернути все на стару версію.
function Release-Canary {
    foreach ($weight in 5, 25, 50, 100) {
        Set-Weight $weight
        $answers = Ask 400 $url shop.localhost
        $green = 0; $errors = 0
        foreach ($line in $answers) {
            $n, $version, $code = $line.Trim() -split '\s+'
            if ($version -eq '1.1') { $green += [int]$n; if ($code -ne '200') { $errors += [int]$n } }
        }
        $share = if ($green) { 100 * $errors / $green } else { 0 }
        'вага {0,3} %: канарці {1,3} із 400 запитів, з помилкою {2,3} ({3:0.0} %)' -f $weight, $green, $errors, $share
        if ($share -gt 2) { Set-Weight 0; Write-Host 'Понад 2 % помилок: повертаємо всіх на 1.0' -ForegroundColor Yellow; return }
    }
    Write-Host 'Версія 1.1 обслуговує всіх' -ForegroundColor Green
}
Title 'Справна версія 1.1'
Release-Canary
Title 'Версія 1.1 з вадою: кожен десятий запит падає'
Set-Weight 0
kubectl set env deploy/api-green Shop__FailRate=0.1 | Out-Null; kubectl rollout status deploy/api-green | Select-Object -Last 1; Start-Sleep 6
Release-Canary
kubectl set env deploy/api-green Shop__FailRate=0 | Out-Null
