# -*- coding: utf-8 -*-
"""Кроки 4–7: образ застосунку, томи й мережа вручну. Тека /tspp/shop містить застосунок лабораторної 8 без bin і obj."""
import os, shutil, sys
from runner import session
K = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', 'код')
S = '/tspp/shop'
def naive():
    open(S + '/Dockerfile', 'w').write('''FROM mcr.microsoft.com/dotnet/sdk:10.0
WORKDIR /src
COPY . .
RUN dotnet publish src/Shop.Api -c Release -o /app
WORKDIR /app
ENTRYPOINT ["dotnet", "Shop.Api.dll"]
''')
P = {}
P['naive2'] = lambda: (naive(), session('naive2', '''! sed -i 's|</main>|</main><!-- проба -->|' src/Shop.Api/wwwroot/index.html
>> docker build -t shop-api:naive . ~ Building|RUN|COPY
''', width=100))
P['naive'] = lambda: (naive(), session('naive', '''
> docker build -t shop-api:naive .
> docker images shop-api
> docker run -d --name shop -p 5080:8080 -e ASPNETCORE_ENVIRONMENT=Development shop-api:naive
! sleep 5
> (Invoke-RestMethod http://localhost:5080/api/catalog).Count
> docker exec shop id
> docker exec shop ls /src/src
> docker rm -f shop
''', width=100))
def two():
    for f in ('Dockerfile', '.dockerignore', 'smoke.ps1'): shutil.copy(os.path.join(K, f), S)
T = '''! sed -i "s|</main>.*|</main><!-- $(date +%s) -->|" src/Shop.Api/wwwroot/index.html'''
P['multi'] = lambda: (two(), session('multi', '''
> docker build -t shop-api:1.0 .
> docker images shop-api
''', width=100), session('cache', T + '''
> docker build -t shop-api:1.0 .
''', width=100), session('history', '''
> docker history shop-api:1.0 --format 'table {{.Size}}\\t{{.CreatedBy}}'
''', width=100))
P['run1'] = lambda: session('run1', '''
> docker run --rm shop-api:1.0
''', width=112)
P['run2'] = lambda: (session('run2', '''
> docker run -d --name shop -p 5080:8080 -e Jwt__Key=try-only-try-only-try-only-try-only-2026 shop-api:1.0
! sleep 3
> docker ps -a --format 'table {{.Names}}\\t{{.Status}}\\t{{.Ports}}'
>> docker logs shop ~ ^(PS|Unhandled|fail|   at Shop)
> docker rm shop
''', width=126), session('run3', '''
> docker run -d --name shop -p 5080:8080 -e Jwt__Key=try-only-try-only-try-only-try-only-2026 -e "Database__ConnectionString=Data Source=/tmp/shop.db" shop-api:1.0
! sleep 6
> docker ps --format 'table {{.Names}}\\t{{.Status}}\\t{{.Ports}}'
> docker inspect shop --format '{{.State.Health.Status}}, {{len .State.Health.Log}} checks'
> docker exec shop id
> docker exec shop ps
> docker stop shop
> docker rm shop
''', width=126))
P['net'] = lambda: (session('net1', '''
> docker network create shop-net
> docker volume create shop-data
> docker run -d --name db --network shop-net -v shop-data:/var/lib/postgresql -e POSTGRES_DB=shop -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=try-only postgres:18-alpine
! sleep 4
> docker logs db --tail 2
''', width=126), session('net2', '''
> docker run -d --name shop --network shop-net -p 5080:8080 -e Database__Provider=Postgres -e "Database__ConnectionString=Host=db;Database=shop;Username=shop;Password=try-only" -e Jwt__Key=try-only-try-only-try-only-try-only-2026 -e Bank__CallbackKey=try-bank shop-api:1.0
! sleep 6
> docker ps --format 'table {{.Names}}\\t{{.Status}}\\t{{.Ports}}'
> ./smoke.ps1 -BankKey try-bank
> docker exec shop nslookup db
> docker network inspect shop-net --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
''', width=126), session('net3', '''
> docker rm -f shop db
> docker run -d --name db --network shop-net -v shop-data:/var/lib/postgresql -e POSTGRES_PASSWORD=try-only postgres:18-alpine
! sleep 3
! docker run -d --name shop --network shop-net -p 5080:8080 -e Database__Provider=Postgres -e "Database__ConnectionString=Host=db;Database=shop;Username=shop;Password=try-only" -e Jwt__Key=try-only-try-only-try-only-try-only-2026 -e Bank__CallbackKey=try-bank shop-api:1.0
! sleep 5
> (Invoke-RestMethod "http://localhost:5080/api/orders/Z-0001?phone=%2B380501234567").state
> docker volume ls
> docker rm -f shop
''', width=126), session('net4', '''
> docker run -d --name shop --network shop-net -e Database__Provider=Postgres -e "Database__ConnectionString=Host=localhost;Database=shop;Username=shop;Password=try-only" -e Jwt__Key=try-only-try-only-try-only-try-only-2026 shop-api:1.0
! sleep 3
>> docker logs shop ~ refused|Failed to connect
> docker rm -f shop db
> docker network rm shop-net
> docker volume rm shop-data
''', width=126))
if __name__ == '__main__':
    for k in sys.argv[1:] or P: P[k]()
