#!/usr/bin/env bash
# Димовий тест: чи відповідає саме потрібна версія і чи проходить справжнє замовлення.
#   ./smoke.sh ПРОСТІР ВЕРСІЯ
set -euo pipefail
namespace=$1 version=$2 port=${3:-8080}
kubectl -n "$namespace" port-forward svc/api "$port:80" > /dev/null &
trap 'kill $!' EXIT
url="http://localhost:$port"
answer=$(curl -sf --retry 10 --retry-connrefused --retry-delay 1 "$url/")
grep -q "\"version\":\"$version\"" <<< "$answer" || { echo "::error::Очікували $version, відповідає: $answer"; exit 1; }
id=$(curl -sf "$url/orders" --json '{"phone":"+380501112233","sku":"TEA","quantity":2}' | jq .id)
for _ in $(seq 20); do
  status=$(curl -sf "$url/orders/$id" | jq -r .status)
  if [ "$status" = "зібрано" ]; then echo "версія $version, замовлення $id: $status"; exit 0; fi
  sleep 1
done
echo "::error::Замовлення $id так і не зібрано, стан: $status"; exit 1
