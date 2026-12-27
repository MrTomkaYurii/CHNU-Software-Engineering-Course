. "$PSScriptRoot\спільне.ps1"; Need-Docker
Need kind 'winget install Kubernetes.kind'; Need helm 'winget install Helm.Helm'; Need kubectl 'разом із Docker Desktop'
if ((kind get clusters 2>$null) -notcontains $cluster) { Title 'Створюємо кластер із трьох вузлів'; kind create cluster --config k8s\kind.yaml }
kubectl wait --for=condition=Ready nodes --all --timeout=120s
Title 'Збираємо образи й передаємо вузлам'
docker build -q -t shop-api:1.0 -t shop-api:1.1 .
docker build -q --build-arg PROJECT=Shop.Worker -t shop-worker:1.0 .
kind load docker-image -n $cluster shop-api:1.0 shop-api:1.1 shop-worker:1.0 2>&1 | Out-Null
Title 'Застосовуємо маніфести'
kubectl apply -f k8s\00-простір.yaml
foreach ($f in '10-налаштування', '20-база', '30-брокер', '40-api', '50-обробник', '80-доступ', '85-захист') { Shop apply -f "k8s\$f.yaml" }
kubectl apply -f k8s\metrics-server.yaml | Out-Null
Title 'Вхід: Gateway API і Traefik'
kubectl apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml 2>&1 | Out-Null
helm upgrade --install traefik traefik --repo https://traefik.github.io/charts --version 43.4.0 -n traefik --create-namespace -f k8s\traefik.values.yaml --wait --timeout 180s 2>$null | Select-String STATUS
Shop apply -f 'k8s\70-вхід.yaml'
kubectl -n shop rollout status deploy/api --timeout=240s
Shop get 'pods,svc,pvc' -o wide
Title 'Запит ззовні'
Start-Sleep 8
curl.exe -s -H 'Host: shop.localhost' http://localhost:9080/api/catalog
"`nУ браузері: http://shop.localhost:9080/api/catalog"
"Свої команди kubectl: спершу  `$env:KUBECONFIG = '$env:KUBECONFIG'"
