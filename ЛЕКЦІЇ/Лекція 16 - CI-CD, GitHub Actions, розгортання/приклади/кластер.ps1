. "$PSScriptRoot\спільне.ps1"; Need-Docker
Need kind 'winget install Kubernetes.kind'; Need helm 'winget install Helm.Helm'; Need kubectl 'разом із Docker Desktop'
if ((docker info --format '{{.CgroupVersion}}') -ne '2') { Write-Host 'Docker працює на cgroup v1, а Kubernetes 1.35 і новіші його не підтримують. Оновіть WSL: wsl --update' -ForegroundColor Yellow }
if ((kind get clusters 2>$null) -notcontains $cluster) { Title 'Створюємо кластер'; kind create cluster --config strategies\kind.yaml --wait 90s }
Title 'Образи'
docker build -q -t kramnytsia/shop-api:1.0 -t kramnytsia/shop-api:1.1 .
docker build -q --build-arg PROJECT=Shop.Worker -t kramnytsia/shop-worker:1.0 .
kind load docker-image -n $cluster kramnytsia/shop-api:1.0 kramnytsia/shop-api:1.1 kramnytsia/shop-worker:1.0 2>&1 | Out-Null
Title 'Крамниця, дві версії API та вхід'
kubectl apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml 2>&1 | Out-Null
helm upgrade --install traefik traefik --repo https://traefik.github.io/charts --version 43.4.0 -n traefik --create-namespace -f strategies\traefik.values.yaml --wait --timeout 180s 2>$null | Lines '^STATUS'
helm upgrade --install shop chart --set registry=kramnytsia/ --wait --timeout 240s | Lines '^STATUS'
kubectl apply -f strategies\colors.yaml -f strategies\live.yaml -f strategies\canary.yaml
kubectl run asker --image=curlimages/curl:8.17.0 --command '--' sleep 100000 2>&1 | Out-Null
kubectl rollout status deploy/api-blue; kubectl rollout status deploy/api-green
kubectl wait --for=condition=Ready pod/asker --timeout=90s
