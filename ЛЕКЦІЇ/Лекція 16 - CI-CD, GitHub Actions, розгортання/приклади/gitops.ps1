. "$PSScriptRoot\спільне.ps1"; Need-Cluster
kubectl get namespace argocd *> $null
if ($LASTEXITCODE -ne 0) {
    Title 'Установлюємо Argo CD (лише ядро)'
    kubectl create namespace argocd
    kubectl apply -n argocd --server-side -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/manifests/core-install.yaml 2>&1 | Out-Null
    kubectl -n argocd rollout status deploy/argocd-repo-server --timeout=240s | Select-Object -Last 1
    kubectl -n argocd rollout status statefulset/argocd-application-controller --timeout=240s | Select-Object -Last 1
}
function Status { kubectl -n argocd get application shop --no-headers -o custom-columns='SYNC:.status.sync.status,HEALTH:.status.health.status,REV:.status.sync.revision' }
Title 'Кажемо йому, де лежить опис'; kubectl apply -f gitops\settings.yaml -f gitops\application.yaml
for ($i = 0; $i -lt 60 -and "$(Status)" -notmatch 'Synced\s+Healthy'; $i++) { Start-Sleep 4 }
Status; kubectl -n shop-gitops get deploy
Title 'Змінюємо кластер руками: пʼять копій замість однієї, і видаляємо Service'
kubectl -n shop-gitops scale deploy/api --replicas 5; kubectl -n shop-gitops delete service api
$clock = [Diagnostics.Stopwatch]::StartNew()
do { Start-Sleep -Milliseconds 700; $n = kubectl -n shop-gitops get deploy api -o jsonpath='{.spec.replicas}'; kubectl -n shop-gitops get service api *> $null; $ok = $LASTEXITCODE -eq 0 } until (($n -eq '1' -and $ok) -or $clock.Elapsed.TotalSeconds -gt 60)
'через {0:0.0} с копій знову {1}, Service на місці: {2}' -f $clock.Elapsed.TotalSeconds, $n, $ok
