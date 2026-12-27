# -*- coding: utf-8 -*-
"""Кроки 8–12: Compose, поведінка в разі збою, нова версія, місцевий реєстр, прибирання."""
import os, shutil, sys
from runner import session
K = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', 'код'); S = '/tspp/shop'
def env(pw='nadiinyi-parol-2026', tag='1.0'):
    open(S + '/.env', 'w').write(f'DB_PASSWORD={pw}\nJWT_KEY=lyshe-dlia-moho-noutbuka-lyshe-dlia-moho\nBANK_CALLBACK_KEY=mii-kliuch-banku\n\nSHOP_ENVIRONMENT=Development\nSHOP_PORT=5080\nSHOP_TAG={tag}\n')
def files():
    for f in ('Dockerfile', '.dockerignore', 'smoke.ps1', 'compose.yaml', '.env.example'): shutil.copy(os.path.join(K, f), S)
PS = "docker compose ps --format 'table {{.Name}}\\t{{.Status}}\\t{{.Ports}}'"
P = {}
P['noenv'] = lambda: (files(), os.path.exists(S + '/.env') and os.remove(S + '/.env'), session('noenv', '''
> docker compose up -d
''', width=112))
P['up'] = lambda: (files(), env(), session('up', '''
! docker compose down -v
> docker compose config --services
> docker compose up -d --wait
> docker compose ps
''', width=134), session('smoke', '''
> ./smoke.ps1
> docker compose logs api --tail 6
''', width=112))
P['stop'] = lambda: session('stop', f'''
> docker compose stop db
! sleep 40
> {PS}
> (Invoke-WebRequest http://localhost:5080/health/live -UseBasicParsing).StatusCode
> (Invoke-WebRequest http://localhost:5080/health/ready -UseBasicParsing).StatusCode
> docker compose start db --wait
! sleep 12
> {PS}
''', width=112)
P['down'] = lambda: (session('down', '''
> docker compose down
> docker volume ls
> docker compose up -d --wait
> (Invoke-RestMethod "http://localhost:5080/api/orders/Z-0001?phone=%2B380501234567").state
''', width=112), env('inshyi-parol-2026'), session('pass', f'''
> docker compose up -d
! sleep 9
> {PS}
>> docker compose logs api --tail 40 ~ 28P01
''', width=112), env(), session('downv', f'''
! docker compose up -d --wait
> docker compose down -v
> docker compose up -d --wait
> (Invoke-RestMethod "http://localhost:5080/api/orders/Z-0001?phone=%2B380501234567").state
''', width=112))
P['v11'] = lambda: (env(tag='1.0'), session('v11', f'''
! docker compose down -v; docker compose up -d --wait; pwsh -c ./smoke.ps1
! sed -i 's|<strong>Система замовлень</strong>|<strong>Система замовлень 1.1</strong>|' src/Shop.Api/wwwroot/index.html
! sed -i 's/SHOP_TAG=1.0/SHOP_TAG=1.1/' .env
> docker compose up -d --build --wait
> docker images shop-api
> (Invoke-WebRequest http://localhost:5080 -UseBasicParsing).Content -match 'замовлень 1.1'
''', width=112), env(tag='1.0'), session('rollback', '''
> docker compose up -d --wait
> (Invoke-WebRequest http://localhost:5080 -UseBasicParsing).Content -match 'замовлень 1.1'
> ./smoke.ps1
! sed -i 's|Система замовлень 1.1|Система замовлень|' src/Shop.Api/wwwroot/index.html
''', width=112))
P['registry'] = lambda: session('registry', '''
> docker run -d --name registry -p 5001:5000 registry:3
! sleep 2
> docker tag shop-api:1.0 localhost:5001/shop-api:1.0
> docker push localhost:5001/shop-api:1.0
> docker rmi localhost:5001/shop-api:1.0
> docker pull localhost:5001/shop-api:1.0
> docker rmi localhost:5001/shop-api:1.0
> docker rm -f registry
''', width=112)
P['prune'] = lambda: session('prune', '''
> docker system df
> docker rmi shop-api:naive
>> docker builder prune -f ~ Total
> docker system df
> docker volume ls
''', width=100)
if __name__ == '__main__':
    for k in sys.argv[1:] or P: P[k]()
