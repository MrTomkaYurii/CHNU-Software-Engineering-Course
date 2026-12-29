# -*- coding: utf-8 -*-
"""Кроки 1–6. Потрібні: Docker, порожній kind, зібрані образи shop-api:1.0 і 1.1, у /tspp/shop рішення й файли з теки «код»."""
from runner import session, drop
session('version', '''
> kind version
> kubectl version --client
''', width=92)
session('create', '''
! kind delete cluster --name tspp >/dev/null 2>&1; true
> kind create cluster --config cluster/cluster.yaml
''', width=92); drop('create', 'cgroup v1 is', 'ease upgrade')      # попередження лише цього середовища
session('nodes', '''
! kubectl wait --for=condition=Ready nodes --all --timeout=60s; kubectl wait -A --for=condition=Ready pods --all --timeout=60s
> kubectl config current-context
> kubectl get nodes
> docker ps --format 'table {{.Names}}\\t{{.Image}}\\t{{.Status}}'
''', width=92)
session('system', '''
> kubectl get pods -A
''', width=110)
session('pod', '''
> kubectl run web --image=nginx:alpine
! kubectl wait --for=condition=Ready pod/web --timeout=60s
> kubectl get pods
> kubectl exec web -- hostname
> kubectl logs web --tail 1
''', width=92)
session('podevents', '''
>> kubectl describe pod web ~ PS>|^Events|Type  |Normal
''', width=130)
session('forward', '''
! (kubectl port-forward pod/web 8088:80 >/dev/null 2>&1 &) ; sleep 2
> (Invoke-WebRequest http://localhost:8088 -UseBasicParsing).StatusCode
! pkill -f 'port-forward pod/web'
''', width=92)
session('poddel', '''
> kubectl delete pod web
> kubectl get pods
''', width=92)
session('deploy', '''
> kubectl create deployment web --image=nginx:alpine --replicas=2
! kubectl rollout status deployment/web --timeout=60s
> kubectl get deployment,replicaset,pod
> kubectl delete (kubectl get pods -o name | Select-Object -First 1)
> kubectl get pods
> kubectl delete deployment web
''', width=92)
session('load', '''
> kind load docker-image shop-api:1.0 --name tspp
''', width=92)
session('ns', '''
> kubectl apply -f k8s/00-namespace.yaml
> kubectl -n shop run web --image=nginx:alpine
''', width=92)
session('secret', '''
> kubectl -n shop create secret generic shop-secret --from-env-file=.env
> kubectl apply -f k8s/10-config.yaml
> kubectl -n shop get configmap,secret
''', width=92)
session('base64', '''
> kubectl -n shop get secret shop-secret -o jsonpath='{.data.DB_PASSWORD}'
> [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String((kubectl -n shop get secret shop-secret -o jsonpath='{.data.DB_PASSWORD}')))
''', width=150)
session('db', '''
> kubectl apply -f k8s/20-db.yaml
> kubectl -n shop rollout status statefulset/db
> kubectl -n shop get pods
''', width=92)
session('pvc', '''
> kubectl -n shop get pvc
''', width=170)
