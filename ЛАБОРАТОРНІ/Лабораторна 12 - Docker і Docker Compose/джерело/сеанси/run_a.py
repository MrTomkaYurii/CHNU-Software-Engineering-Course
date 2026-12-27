# -*- coding: utf-8 -*-
"""Кроки 1–3: перші команди. Потрібен порожній Docker: жодного образу й контейнера."""
from runner import session
D = '/tspp/docker-lab'
session('version', '''
> docker version --format 'Client {{.Client.Version}}   Server {{.Server.Version}} {{.Server.Os}}/{{.Server.Arch}}'
> docker compose version
''', D)
session('hello', '''
> docker run hello-world
''', D)
session('hello2', '''
> docker images hello-world
> docker ps
> docker ps -a
''', D, 118)
session('tags', '''
! docker pull -q alpine:3.23 && docker pull -q alpine:3.24
> docker images alpine
> docker tag alpine:3.24 my-alpine:test
> docker images my-alpine
> docker inspect my-alpine:test --format '{{.Os}}/{{.Architecture}}  {{.Config.Cmd}}  {{.RepoTags}}'
''', D, 100)
session('web', '''
! docker pull -q nginx:alpine
> docker run -d --name web -p 8088:80 nginx:alpine
> docker ps --format 'table {{.Names}}\\t{{.Image}}\\t{{.Status}}\\t{{.Ports}}'
> (Invoke-WebRequest http://localhost:8088 -UseBasicParsing).StatusCode
> docker logs web --tail 1
''', D, 240)
session('exec', '''
> docker exec web hostname
> docker exec web head -2 /etc/os-release
> docker exec web ps
''', D, 100)
session('layer', '''
> Set-Content page.html '<h1>TSPP, lab 12</h1>'
> docker cp page.html web:/usr/share/nginx/html/index.html
> (Invoke-WebRequest http://localhost:8088 -UseBasicParsing).Content
> docker stop web
> docker start web
> (Invoke-WebRequest http://localhost:8088 -UseBasicParsing).Content
> docker rm -f web
> docker run -d --name web -p 8088:80 nginx:alpine
> (Invoke-WebRequest http://localhost:8088 -UseBasicParsing).Content -match 'TSPP'
''', D, 100)
session('port', '''
> docker run -d --name web2 -p 8088:80 nginx:alpine
> docker ps -a --format 'table {{.Names}}\\t{{.Status}}\\t{{.Ports}}'
> docker rm -f web web2
''', D, 320)
