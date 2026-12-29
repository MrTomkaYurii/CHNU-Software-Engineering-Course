. "$PSScriptRoot\спільне.ps1"; Need-Cluster
function Switch-To($color) {
    kubectl patch service live --type merge --patch-file (New-Item -Force "$temp\color.json" -Value "{`"spec`":{`"selector`":{`"app`":`"shop`",`"color`":`"$color`"}}}").FullName | Out-Null
}
Switch-To blue; Start-Sleep 2
Title 'Працює синя версія; зелену перевіряємо за її власною адресою, покупці її не бачать'
Ask 20 http://live/; Ask 20 http://api-green/
Title 'Перемикаємо під навантаженням (600 запитів), а потім назад'
$job = Start-Job -ArgumentList $env:KUBECONFIG { param($k) $env:KUBECONFIG = $k
    kubectl exec asker '--' sh -c "for i in `$(seq 600); do curl -s -o /dev/null -m 2 -w '%header{x-version} %{http_code}\n' http://live/; sleep 0.02; done | uniq -c" }
Start-Sleep 6
$clock = [Diagnostics.Stopwatch]::StartNew(); Switch-To green; "на зелену: {0:0.00} с" -f $clock.Elapsed.TotalSeconds
Start-Sleep 5
$clock.Restart(); Switch-To blue; "відкат на синю: {0:0.00} с" -f $clock.Elapsed.TotalSeconds
$job | Wait-Job | Receive-Job; Remove-Job $job
