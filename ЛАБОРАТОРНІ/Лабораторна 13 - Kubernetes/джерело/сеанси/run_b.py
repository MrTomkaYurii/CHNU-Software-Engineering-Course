# -*- coding: utf-8 -*-
"""Кроки 7–9. Після run_a.py, на тому самому кластері."""
from runner import session
W = 92
session('api', '''
> kubectl apply -f k8s/30-api.yaml
> kubectl -n shop get pods
> kubectl -n shop rollout status deployment/api
> kubectl -n shop get pods
''', width=W)
session('wide', '''
> kubectl -n shop get pods -o wide
''', width=140)
session('slices', '''
> kubectl -n shop get service
> kubectl -n shop get endpointslices
''', width=W)
session('smokepf', '''
! (kubectl -n shop port-forward svc/api 5095:80 >/dev/null 2>&1 &) ; sleep 2
> ./smoke.ps1 -Url http://localhost:5095
! pkill -f 'port-forward svc/api'
''', width=W)
session('traefik', '''
> kubectl apply -f cluster/traefik.yaml
> kubectl -n traefik rollout status deployment/traefik
> kubectl apply -f k8s/40-ingress.yaml
> kubectl -n shop get ingress
''', width=W)
session('smoke', '''
! sleep 3
> ./smoke.ps1 -Url http://localhost:5090
''', width=W)
session('nodb', '''
> kubectl -n shop scale statefulset/db --replicas=0
! sleep 14
> kubectl -n shop get pods
> kubectl -n shop describe endpointslices -l kubernetes.io/service-name=api | Select-String 'Addresses:|Ready:'
> curl.exe -s -o NUL -w '%{http_code}' http://localhost:5090/
''', width=W)
session('dbback', '''
> kubectl -n shop scale statefulset/db --replicas=1
> kubectl -n shop rollout status statefulset/db
! sleep 5
> kubectl -n shop get pods
> (Invoke-RestMethod 'http://localhost:5090/api/orders/Z-0001?phone=%2B380501234567').state
''', width=W)
session('kill', '''
> kubectl -n shop exec deployment/api -- kill 1
! sleep 4
> kubectl -n shop get pods
''', width=W)
session('config1', """
! sed -i 's/ASPNETCORE_ENVIRONMENT: Production /ASPNETCORE_ENVIRONMENT: Development/' k8s/10-config.yaml
> kubectl apply -f k8s/10-config.yaml
> kubectl -n shop exec deployment/api -- printenv ASPNETCORE_ENVIRONMENT
> kubectl -n shop rollout restart deployment/api
> kubectl -n shop rollout status deployment/api
> kubectl -n shop exec deployment/api -- printenv ASPNETCORE_ENVIRONMENT
! sleep 8
""", width=W)
session('scale', """
! sed -i 's/replicas: 2/replicas: 3/' k8s/30-api.yaml
> kubectl apply -f k8s/30-api.yaml
! kubectl -n shop rollout status deployment/api; sleep 8
""", width=W)
session('wide3', """
> kubectl -n shop get pods -o wide
""", width=140)
