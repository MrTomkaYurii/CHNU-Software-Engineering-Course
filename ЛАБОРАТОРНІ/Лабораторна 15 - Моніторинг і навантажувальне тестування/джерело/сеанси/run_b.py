# -*- coding: utf-8 -*-
"""Решта сеансів: запуск, метрики, журнал, дані, сповіщення. python run_b.py [частина…]
У Linux команда curl.exe має бути посиланням на curl."""
import os, shutil, subprocess, sys
from runner import session, drop
K = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', 'код'); S = os.environ.get('SHOP', '/tspp/shop')
WARM = '! for i in $(seq 1 12); do curl -s -o /dev/null "http://localhost:5080/api/catalog?storeId=1"; done; sleep 6'
ONE = '> 1..30 | ForEach-Object { curl.exe -s -o page.json -w "%{time_total}`n" "http://localhost:5080/api/catalog?storeId=1" } | Select-Object -Last 5'
P = {}
P['up'] = lambda: session('up', '''
> docker compose up -d --build --wait
''', width=100) or session('up', '''
> docker compose ps --format "table {{.Service}}\\t{{.Status}}\\t{{.Ports}}"
''', width=110)
P['metrics'] = lambda: session('metrics', WARM + '''
> docker compose exec api wget -qO- http://127.0.0.1:9464/metrics | Select-String 'api/catalog.*le="(1|2|5)"'
> curl.exe -I http://localhost:5080/metrics
''', width=420)
P['logs'] = lambda: session('logs', '''
! pwsh ./smoke.ps1
> docker compose logs api --no-log-prefix --tail 1
> docker compose logs api --no-log-prefix --tail 1 | ConvertFrom-Json | Select-Object LogLevel, Category, Message | Format-List
''', width=1500) or session('privacy', '''
> docker compose logs api | Select-String "501234567", "smoke@example.com"
''')
P['one6'] = lambda: session('one6', ONE)
P['goods'] = lambda: session('goods', '> docker compose exec db psql -U shop -f /data/goods.sql')
P['one4000'] = lambda: session('one4000', ONE)
P['first'] = lambda: session('first', '> docker compose run --rm -e NAME=first -e USERS=5 -e RAMP=5 -e DURATION=30 k6 run load.js')
P['stats'] = lambda: session('stats', '> docker stats --no-stream --format "table {{.Name}}\\t{{.CPUPerc}}\\t{{.MemUsage}}"')
P['errors'] = lambda: session('errors', '''
> $log = docker compose logs api --no-log-prefix --since 15m | Where-Object { $_ -like '{*' } | ForEach-Object { $_ | ConvertFrom-Json }
> $log | Group-Object LogLevel, Category | Sort-Object Count -Descending | Select-Object -First 4 Count, Name
> $log | Where-Object Exception | ForEach-Object { ($_.Exception -split "`n")[0] } | Group-Object | Select-Object Count, Name
''', width=128, keep=True)
P['promtool'] = lambda: session('promtool', '> docker compose exec prometheus promtool test rules /etc/prometheus/tests.yml')
STATE = '> (irm http://localhost:9090/api/v1/alerts).data.alerts | ForEach-Object { "$($_.labels.alertname) $($_.state)" }'
P['down'] = lambda: session('down', f'''
> docker compose stop api; Get-Date -Format "HH:mm:ss"
! sleep 12
# через 15 секунд
{STATE}
! sleep 42
# через хвилину
{STATE}
> (irm http://localhost:8025/api/v1/messages).messages | Select-Object -First 1 Subject, @{{ n = "Час"; e = {{ ([datetime]$_.Created).ToLocalTime().ToString("HH:mm:ss") }} }}
''', width=110)
if __name__ == '__main__':
    for x in sys.argv[1:] or P: P[x]()
