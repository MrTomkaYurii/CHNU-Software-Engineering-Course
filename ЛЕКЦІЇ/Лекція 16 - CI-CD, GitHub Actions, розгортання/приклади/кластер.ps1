. "$PSScriptRoot\спільне.ps1"; Need-Docker
Need kind 'winget install Kubernetes.kind'; Need helm 'winget install Helm.Helm'; Need kubectl 'разом із Docker Desktop'
if ((kind get clusters 2>$null) -notcontains $cluster) { Title 'Створюємо кластер'; kind create cluster --config strategies\kind.yaml --wait 90s }
Title 'Образи'
docker build -q -t shop-api:1.0 -t shop-api:1.1 .
docker build -q --build-arg PROJECT=Shop.Worker -t shop-worker:1.0 .
kind load docker-image -n $cluster shop-api:1.0 shop-api:1.1 shop-worker:1.0 2>&1 | Out-Null
Title 'Крамниця, дві версії API та вхід'
kubectl apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml 2>&1 | Out-Null
helm upgrade --install traefik traefik --repo https://traefik.github.io/charts --version 43.4.0 -n traefik --create-namespace -f strategies\traefik.values.yaml --wait --timeout 180s 2>$null | Select-String STATUS
helm upgrade --install shop chart --wait --timeout 240s | Select-String STATUS
kubectl apply -f strategies\colors.yaml -f strategies\live.yaml -f strategies\canary.yaml
kubectl run asker --image=curlimages/curl:8.17.0 --command '--' sleep 100000 2>&1 | Out-Null
kubectl rollout status deploy/api-blue; kubectl rollout status deploy/api-green
kubectl wait --for=condition=Ready pod/asker --timeout=90s
