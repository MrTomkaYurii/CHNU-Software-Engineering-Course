. "$PSScriptRoot\спільне.ps1"; Need-Cluster
Title 'Видаляємо Pod: контролер створює новий'
$pod = Shop get pod -l app=api -o name | Select-Object -First 1
Shop delete $pod --wait=false
1..4 | ForEach-Object { Start-Sleep 1; Shop get pods -l app=api --no-headers; '' }
Title 'Чотири хворі Pod: Pending, CrashLoopBackOff, CreateContainerConfigError, OOMKilled'
Shop apply -f k8s\99-хворі.yaml; Start-Sleep 45
Shop get pods -l demo=sick
Shop describe pod sick-big | Select-String 'FailedScheduling'
Shop logs sick-crash | Select-Object -First 2
Shop describe pod sick-config | Select-String 'Error: ' | Select-Object -First 1
Shop describe pod sick-oom | Select-String 'OOMKilled|Exit Code' | Select-Object -First 2
Shop delete pod -l demo=sick --now
Title 'База лежить: API не готовий, але не перезапускається'
Shop scale sts/db --replicas=0; Start-Sleep 20; Shop get pods -l app=api
Shop scale sts/db --replicas=1; Start-Sleep 20; Shop get pods -l app=api
Title 'Хто що може'
foreach ($a in 'list pods', 'get pods/log', 'delete pods', 'get secrets') { "{0,-14} {1}" -f $a, (kubectl auth can-i $a.Split(' ')[0] $a.Split(' ')[1] -n shop --as trainee 2>$null) }
