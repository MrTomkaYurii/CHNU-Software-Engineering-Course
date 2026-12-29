# -*- coding: utf-8 -*-
"""Кроки 10–12. Після run_b.py, на тому самому кластері; кластер наприкінці видаляється."""
from runner import session
W = 92
session('wide3', '''
> kubectl -n shop get pods -o wide
''', width=140)
session('load11', '''
> kind load docker-image shop-api:1.1 --name tspp
''', width=W)
session('update', '''
! (sleep 6; cd /tspp/shop; sed -i 's/shop-api:1.0/shop-api:1.1/' k8s/30-api.yaml; kubectl apply -f k8s/30-api.yaml >/dev/null; sleep 5; kubectl -n shop get pods -l app=api > /tmp/mid.txt) >/dev/null 2>&1 &
> ./load.ps1 -Seconds 35
''', width=W)
session('mid', '''
> Get-Content /tmp/mid.txt
''', width=W)
# /tmp/mid.txt є виводом «kubectl -n shop get pods -l app=api» посеред оновлення
for e in ('txt', 'ansi'):
    p = f'{__file__.rpartition("/")[0] or "."}/mid.{e}'; t = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(t.replace('Get-Content /tmp/mid.txt', 'kubectl -n shop get pods -l app=api'))
session('history', '''
> kubectl -n shop get replicaset
> kubectl -n shop rollout history deployment/api
''', width=W)
session('bad', '''
> kubectl -n shop set image deployment/api api=shop-api:9.9
! sleep 5
> kubectl -n shop get pods -l app=api
> kubectl -n shop rollout status deployment/api --timeout=5s
> (Invoke-RestMethod http://localhost:5090/health/ready)
> kubectl -n shop rollout undo deployment/api
> kubectl -n shop rollout status deployment/api
> kubectl -n shop get pods -l app=api
''', width=W)
session('events', '''
! sleep 1
> kubectl -n shop get events --field-selector reason=Failed --sort-by=.lastTimestamp
''', width=150)
session('mem', '''
> docker stats --no-stream --format 'table {{.Name}}\\t{{.MemUsage}}\\t{{.CPUPerc}}'
''', width=W)
session('stop', '''
> kind get clusters
> kind delete cluster --name tspp
> kind get clusters
> docker ps
> docker images --format 'table {{.Repository}}:{{.Tag}}\\t{{.Size}}' shop-api
''', width=W)
