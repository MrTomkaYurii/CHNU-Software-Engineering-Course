# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'генератор'))
import figlib as L; from figlib import *; L.OUT = os.path.join(H, '..', '..', 'рисунки')
import numpy as np
def mono(f, x, y, t, size=9.8, ha='left', color=INK, bold=False): o = f.text(x, y, t, size, bold, color, ha=ha); o.set_family('Consolas'); return o

# Ізоляція: хост бачить усе
f = F(16.5, 7.6); f.box(.2, .3, 16.1, 1.3, 'Ядро Linux: одне на всіх (6.6.87)', 'N', 11, True); f.box(.2, 1.9, 5.0, 5.4, '', 'n'); f.text(2.7, 6.9, 'Хост', 11, True)
mono(f, .5, 5.6, 'PID   процес\n…\n3756  sleep 300\n4120  dotnet app.dll\n…', 10); f.text(2.7, 2.6, 'бачить усі процеси\nпід справжніми номерами', 9.8, color=GR)
for x, n, p in ((5.7, 'Контейнер А', 'PID   процес\n1     sleep 300'), (11.1, 'Контейнер Б', 'PID   процес\n1     dotnet app.dll')):
    f.box(x, 1.9, 5.2, 5.4, '', 'b', dash=True); f.text(x + 2.6, 6.9, n, 11, True); mono(f, x + .3, 5.9, p, 10)
    f.text(x + 2.6, 3.5, 'своє: файли, процеси, мережа,\nназва комп’ютера, черги', 9.8, color=BLUE); f.text(x + 2.6, 2.4, 'ліміти: пам’ять, процесор', 9.8, color=OR)
f.save('izoliatsiia')

# Шлях docker run
f = F(16.8, 6.4); xs = (.2, 3.65, 7.1, 10.55, 14.0)
for x, (t, s, c) in zip(xs, (('docker', 'клієнт у терміналі', 'b'), ('dockerd', 'демон: образи,\nмережі, томи', 'b'), ('containerd', 'стежить за\nконтейнерами', 'g'), ('runc', 'створює простори\nімен і cgroups', 'g'), ('процес', 'ваша програма,\nPID 1', 'N'))):
    f.box(x, 2.6, 2.6, 1.3, t, c, 11, True); f.text(x + 1.3, 1.95, s, 9.4, color=GR, va='top')
for i, t in enumerate(('REST API', 'gRPC', 'OCI', 'exec')): f.arrow((xs[i] + 2.6, 3.25), (xs[i + 1], 3.25), INK, 1.5); f.text(xs[i] + 3.03, 4.15, t, 8.6, color=GR)
f.box(3.65, 5.0, 2.6, 1.0, 'реєстр образів', 'o', 10); f.arrow((4.95, 5.0), (4.95, 3.9), OR, 1.4, True); f.text(5.15, 4.7, 'якщо образу немає', 9, color=OR, ha='left')
f.text(12.0, 4.5, 'runc запускає процес і зникає', 9.4, color=GR); f.save('dockerrun')

# Стани контейнера
f = F(16, 6.4)
for x, y, t, c in ((.3, 3.4, 'created', 'n'), (5.6, 3.4, 'running', 'G'), (11.4, 3.4, 'exited', 'o'), (5.6, .3, 'paused', 'n')): f.box(x, y, 3.4, 1.4, t, c, 11, True)
f.arrow((3.7, 4.1), (5.6, 4.1), INK, 1.5); f.text(4.65, 4.4, 'start', 9.8); f.arrow((9.0, 4.35), (11.4, 4.35), INK, 1.5); f.text(10.2, 4.95, 'процес завершився,\nstop, kill, OOM', 9.4)
f.arrow((11.4, 3.75), (9.0, 3.75), BLUE, 1.5); f.text(10.2, 3.2, 'start або політика\nперезапуску', 9.4, color=BLUE); f.arrow((6.8, 3.4), (6.8, 1.7), INK, 1.3); f.text(6.6, 2.55, 'pause', 9.6, ha='right'); f.arrow((7.8, 1.7), (7.8, 3.4), INK, 1.3); f.text(8.0, 2.1, 'unpause', 9.6, ha='left')
f.path([(2.0, 4.8), (2.0, 5.8), (7.3, 5.8), (7.3, 4.8)], NAVY, 1.4); f.text(4.65, 6.05, 'docker run = create + start', 10, True, NAVY); f.arrow((13.1, 3.4), (13.1, 1.7), INK, 1.3); f.text(13.3, 2.6, 'rm', 9.8, ha='left'); f.text(13.1, 1.2, 'шар запису стерто', 9.8, color=OR)
f.save('stany')

# Кеш шарів
f = F(16.8, 8.0); f.text(4.1, 7.65, 'COPY . . спочатку', 11.2, True); f.text(12.7, 7.65, 'Спершу файли проєктів', 11.2, True)
def stack(x, rows):
    for i, (t, ok) in enumerate(rows): f.box(x, 6.2 - i * 1.15, 6.6, .95, t, 'g' if ok else 'o', 10); f.text(x + 6.75, 6.67 - i * 1.15, 'з кешу' if ok else 'знову', 9.4, color=GREEN if ok else OR, ha='left')
stack(.2, (('FROM sdk', 1), ('COPY . .', 0), ('dotnet restore + publish', 0))); stack(8.7, (('FROM sdk', 1), ('COPY *.csproj', 1), ('dotnet restore', 1), ('COPY src', 0), ('dotnet publish', 0)))
f.text(4.1, 2.4, 'змінився один рядок Program.cs:\nпакети завантажуються наново', 10, color=OR); f.text(12.7, .75, 'список пакетів той самий,\nзавантажувати нічого', 10, color=GREEN); f.save('kesh')

# Два етапи
f = F(16.5, 6.4); f.a.set_ylim(-.5, 6.1); f.box(.2, .4, 7.2, 5.6, '', 'n'); f.text(3.8, 5.6, 'Етап build: sdk:10.0', 11, True)
for i, t in enumerate(('компілятор, NuGet, MSBuild', 'початковий код', 'пакети', '/out: готова програма')): f.box(.7, 4.1 - i * 1.1, 6.2, .9, t, 'g' if i == 3 else 'o', 10.2, i == 3)
f.box(9.7, .4, 6.6, 5.6, '', 'b'); f.text(13, 5.6, 'Кінцевий: aspnet chiseled', 10.6, True)
for i, t in enumerate(('середовище виконання ASP.NET', 'мінімум Ubuntu: без sh, без apt', '/app: готова програма')): f.box(10.1, 3.7 - i * 1.3, 5.8, 1.05, t, 'g' if i == 2 else 'w', 10.2, i == 2)
f.arrow((6.9, 1.25), (10.1, 1.6), GREEN, 2.2); f.text(8.55, 2.3, 'COPY\n--from=build', 9.6, True, GREEN); f.text(3.8, -.35, '1,34 ГБ, лишається на машині збирання', 9.8, color=OR, va='bottom') ; f.text(13, -.35, '184 МБ, їде на сервер', 9.8, color=GREEN, va='bottom'); f.save('dvaetapy')

# Зберігання
f = F(16.5, 7.2); f.box(.2, 3.9, 16.1, 3.1, '', 'b', dash=True); f.text(8.25, 6.65, 'Контейнер', 11.2, True)
for x, t, s, c, b in ((.6, '/var/lib/postgresql', 'том\n(volume)', 'g', 'Тека Docker на хості:\nкерує Docker'), (6.0, '/src', 'прив’язаний каталог\n(bind mount)', 'o', 'Ваша тека, наприклад\nC:\\projects\\shop'), (11.4, '/tmp', 'tmpfs', 'n', 'Оперативна пам’ять:\nзникає разом із контейнером')):
    f.box(x, 4.3, 4.5, 1.1, '', 'w'); mono(f, x + 2.25, 4.85, t, 9.4, 'center'); f.box(x, .3, 4.5, 1.7, b, c, 10); f.arrow((x + 2.25, 4.3), (x + 2.25, 2.0), INK, 1.5); f.text(x + 2.45, 3.1, s, 10, True, ha='left')
f.text(8.25, 5.95, 'усе інше пишеться в тонкий шар і гине з контейнером', 9.8, color=GR); f.save('zberihannia')

# Міст
f = F(16.5, 7.6); f.box(.2, .3, 16.1, 7.0, '', 'n'); f.text(.6, 6.9, 'Хост', 11, True, ha='left'); f.box(3.3, 3.0, 10.4, .95, 'міст kramnytsia_default   172.20.0.0/16', 'B', 10.6, True)
for x, n, ip, p in ((3.3, 'api', '172.20.0.5', '8080'), (7.0, 'db', '172.20.0.2', '5432'), (10.7, 'broker', '172.20.0.3', '5672')): f.box(x, 4.7, 3.0, 1.8, f'{n}\n{ip}\nслухає {p}', 'b', 10.2); f.line([x + 1.5] * 2, [3.95, 4.7], BLUE, 1.5)
f.box(5.7, .7, 5.4, 1.35, 'DNS Docker 127.0.0.11\ndb → 172.20.0.2', 'g', 10); f.arrow((8.4, 3.0), (8.4, 2.05), GREEN, 1.3, True)
f.arrow((.0, 5.6), (3.3, 5.6), OR, 2); f.text(1.7, 5.95, 'localhost:8080', 9.4, True, OR); f.text(1.7, 5.2, 'ports: 8080:8080', 8.8, color=OR); f.text(15.0, 5.6, 'ззовні\nнедоступні', 9.6, color=GR); f.save('mist')

# Compose
f = F(16.5, 7.4)
for x, y, w, t, c in ((.2, 3.0, 2.6, 'покупець', 'n'), (4.4, 3.0, 3.4, 'api\nkramnytsia/\nshop-api:1.0', 'N'), (10.0, 5.2, 3.6, 'broker\nrabbitmq:4', 'o'), (10.0, .7, 3.6, 'db\npostgres:18', 'g'), (4.4, 5.8, 3.4, 'worker\nkramnytsia/\nshop-worker:1.0', 'N'), (4.4, .2, 3.4, 'adminer\nпрофіль tools', 'n')): f.box(x, y, w, 1.4, t, c, 10.4, True)
f.arrow((2.8, 3.7), (4.4, 3.7), OR, 1.6); f.text(3.6, 4.0, ':8080', 9.4, color=OR); f.arrow((7.8, 4.1), (10.0, 5.5), INK, 1.4); f.text(9.1, 4.2, 'номер\nзамовлення', 9, color=GR, ha='left'); f.arrow((7.8, 3.3), (10.0, 1.9), INK, 1.4); f.text(9.35, 2.95, 'SQL', 9.4, color=GR)
f.arrow((10.0, 6.3), (7.8, 6.6), INK, 1.4); f.text(8.9, 6.75, 'забирає', 9.4, color=GR); f.arrow((7.8, .9), (10.0, 1.1), INK, 1.2, True); f.box(14.6, .7, 1.8, 1.4, 'том\ndb-data', 'g', 9.8, dash=True); f.line([13.6, 14.6], [1.4, 1.4], GREEN, 1.6)
f.text(15.3, 5.9, 'старт після\nhealthcheck\nbroker і db', 9.6, color=GR); f.save('compose')

# Цикл узгодження
f = F(16, 6.4); f.box(.3, 3.7, 4.6, 1.9, 'Бажаний стан\nreplicas: 3', 'b', 11, True); f.box(11.1, 3.7, 4.6, 1.9, 'Справжній стан\nпрацює 2', 'o', 11, True); f.box(5.7, 3.7, 4.6, 1.9, 'Контролер\nпорівнює', 'N', 11, True); f.box(5.7, .4, 4.6, 1.5, 'Дія: створити 1 Pod', 'G', 11, True)
f.arrow((4.9, 4.65), (5.7, 4.65), INK, 1.6); f.arrow((11.1, 4.65), (10.3, 4.65), INK, 1.6); f.arrow((8.0, 3.7), (8.0, 1.9), INK, 1.6); f.text(8.2, 2.8, 'є різниця', 10, ha='left'); f.path([(10.3, 1.15), (13.4, 1.15), (13.4, 3.7)], INK, 1.6); f.text(13.6, 2.4, 'змінює світ', 10, ha='left'); f.text(2.6, 2.9, 'записує людина:\nkubectl apply', 10, color=GR); f.save('uzhodzhennia')

# Створення Pod: послідовність
f = F(17, 9.4); N = ('kubectl', 'API-сервер', 'etcd', 'контролери', 'планувальник', 'kubelet', 'containerd'); X = [1.2 + i * 2.42 for i in range(7)]
for x, n in zip(X, N): f.box(x - 1.17, 8.4, 2.34, .8, n, 'N' if n == 'API-сервер' else 'b', 9 if n == 'планувальник' else 9.8, n != 'планувальник'); f.line([x, x], [.2, 8.4], GR, .8, True, 1)
for y, a, b, t, d in ((7.8, 0, 1, 'Deployment', 0), (7.2, 1, 2, 'записати', 0), (6.5, 1, 3, 'новий Deployment', 1), (5.9, 3, 1, 'ReplicaSet, 3 Pod без вузла', 0), (5.1, 1, 4, 'є Pod без вузла', 1), (4.5, 4, 1, 'Pod 1 → worker2', 0), (3.7, 1, 5, 'є Pod для тебе', 1), (3.0, 5, 6, 'запустити', 0), (2.3, 6, 5, 'працює', 0), (1.6, 5, 1, 'стан Pod: Running, IP 10.244.2.3', 0), (.9, 1, 2, 'записати', 0)):
    f.arrow((X[a], y), (X[b], y), BLUE if d else INK, 1.4, bool(d)); f.text((X[a] + X[b]) / 2, y + .22, t, 9.2, color=BLUE if d else INK, bg='white')
f.save('stvorennia')

# Помилки під час оновлення
f = F(16, 5.6); X0, Y0 = 6.2, 1.0
for i, (t, v, c) in enumerate((('без проб і preStop', 26, OR), ('з пробами й preStop', 0, GREEN))):
    y = 3.3 - i * 1.6; f.text(6.0, y + .4, t, 10.8, ha='right'); f.a.barh(y + .4, max(v * .28, .06), .8, left=X0, color=c); f.text(X0 + v * .28 + .2, y + .4, f'{v} із 4000', 10.8, True, c, ha='left')
f.line([X0, X0], [1.0, 4.4], INK, 1.2); f.text(8.2, 4.95, 'Запити, що закінчилися помилкою під час оновлення 1.0 ↔ 1.1', 10.8, True); f.text(8.2, .4, '100 запитів за секунду, 40 секунд, три копії API', 9.8, color=GR); f.save('pomylky')

# PVC
f = F(16.5, 5.0)
for x, t, s, c in ((.2, 'Pod db-0', 'volumeMounts:\n/var/lib/postgresql', 'b'), (4.45, 'PVC data-db-0', '«мені треба 1 ГБ,\nодин вузол пише»', 'g'), (8.7, 'PV pvc-0d89…', '«ось 1 ГБ,\nось де він»', 'g'), (12.95, 'Диск', 'тека вузла, NFS,\nдиск хмари', 'n')): f.box(x, 2.6, 3.3, 1.2, t, c, 10.6, True); f.text(x + 1.65, 1.85, s, 9.8, color=GR)
for x, t in ((3.5, ''), (7.75, 'прив’язка'), (12.0, '')): f.arrow((x, 3.2), (x + .95, 3.2), INK, 1.5)
f.box(6.9, 4.1, 4.0, .85, 'StorageClass', 'o', 9.6); f.arrow((9.9, 4.15), (9.9, 3.8), OR, 1.4, True); f.text(11.1, 4.5, 'створює PV на вимогу', 9.6, color=OR, ha='left'); f.text(1.85, .5, 'пише розробник', 10, True, BLUE); f.text(6.1, .5, 'пише розробник', 10, True, BLUE); f.text(12.5, .5, 'дає кластер', 10, True, GR); f.save('pvc')

# Проби
f = F(16.5, 6.6); x0 = 3.0
for y, n, segs in ((4.9, 'startup', ((0, 2.2, 'o', 'питає кожні 2 с'),)), (3.4, 'readiness', ((2.2, 5.6, 'g', 'готовий'), (7.8, 2.4, 'o', 'база лежить'), (10.2, 3.0, 'g', 'готовий'))), (1.9, 'liveness', ((2.2, 11.0, 'g', 'живий: перезапуску немає'),))):
    f.text(2.8, y + .4, n, 11, True, ha='right')
    for a, w, c, t in segs: f.box(x0 + a, y, w, .85, t, c, 9.8)
f.arrow((x0, 1.3), (16.3, 1.3), INK, 1.3); f.text(16.3, .9, 'час', 9.8, ha='right')
for x, t in ((0, 'контейнер\nстартував'), (2.2, 'перша\nвідповідь'), (7.8, 'вилучено\nз Service'), (10.2, 'повернуто')): f.line([x0 + x] * 2, [1.3, 6.0], GR, .8, True, 1); f.text(x0 + x + .05, .65, t, 9.2, color=GR, ha='left')
f.text(9.6, 6.3, 'доки працює startup, інші дві мовчать', 9.8, color=GR); f.save('proby')

# HPA виміряне
f = F(16.5, 7.2); T = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130]; U = [3, 3, 6, 100, 100, 103, 72, 72, 87, 68, 68, 53, 45]; Rr = [2, 2, 2, 2, 2, 4, 4, 4, 4, 7, 7, 7, 7]; X, Y = 1.6, 1.2; sx, sy = .1, .046
f.arrow((X, Y), (X + 14, Y), INK, 1.3); f.arrow((X, Y), (X, Y + 5.4), INK, 1.3); f.a.plot([X + t * sx for t in T], [Y + u * sy for u in U], color=OR, lw=2.2, marker='o', ms=4); f.a.step([X + t * sx for t in T], [Y + r * .62 for r in Rr], where='post', color=NAVY, lw=2.4)
f.line([X, X + 13.4], [Y + 50 * sy] * 2, GREEN, 1.3, True); f.text(X + .1, Y + 50 * sy + .25, 'ціль 50 %', 9.8, True, GREEN, ha='left'); f.text(X + 6.4, Y + 103 * sy + .35, 'завантаження процесора, % від requests', 9.8, True, OR, ha='left'); f.text(X + 12.9, Y + 7 * .62 - .35, 'копій: 7', 10, True, NAVY); f.text(X + 6.6, Y + 4 * .62 + .3, '4', 10, True, NAVY); f.text(X + 1.9, Y + 2 * .62 + .3, 'копій: 2', 10, True, NAVY)
for t in (0, 30, 60, 90, 120): f.text(X + t * sx, Y - .3, str(t), 9.4)
f.text(X + 14, Y - .3, 'секунди', 9.8, ha='right'); f.text(X + 7, .3, '2 · 100/50 = 4;   4 · 87/50 = 6,96, угору 7', 10.4, True); f.save('hpa')

# RBAC
f = F(16.5, 4.8)
for x, w, t, c in ((.2, 3.4, 'Хто:\nкористувач trainee', 'b'), (4.7, 3.4, 'RoleBinding\ntrainee-viewer', 'n'), (9.2, 3.0, 'Role\nviewer', 'p')): f.box(x, 1.9, w, 1.5, t, c, 10.6, True)
f.arrow((4.7, 2.65), (3.6, 2.65), INK, 1.4); f.arrow((8.1, 2.65), (9.2, 2.65), INK, 1.4); f.arrow((12.2, 2.9), (13.0, 3.6), GREEN, 1.5); f.box(13.0, 2.9, 3.3, 1.6, 'pods, logs, events:\nget, list, watch', 'g', 9.8); f.box(13.0, .5, 3.3, 1.6, 'delete, secrets:\nне названо, отже\nзаборонено', 'o', 9.8); f.save('rbac')

# Helm
f = F(16.5, 6.6); f.box(.2, 3.5, 5.0, 2.8, '', 'b'); f.text(2.7, 5.95, 'chart: шаблон', 10.8, True); mono(f, .45, 4.7, 'replicas: {{ .Values.\n  api.replicas }}\nimage: kramnytsia/\n  shop-api:{{ … }}', 9)
f.box(.2, .3, 5.0, 2.8, '', 'o'); f.text(2.7, 2.75, 'values-prod.yaml', 10.8, True); mono(f, .45, 1.6, 'api:\n  replicas: 3', 9.4); f.box(6.7, 2.4, 2.6, 1.6, 'helm\nupgrade', 'N', 11, True); f.arrow((5.2, 4.6), (6.7, 3.6), INK, 1.5); f.arrow((5.2, 1.8), (6.7, 2.8), INK, 1.5)
f.box(10.8, 3.5, 5.5, 2.8, '', 'g'); f.text(13.55, 5.95, 'маніфести в кластері', 10.8, True); mono(f, 11.05, 4.8, 'replicas: 3\nimage: kramnytsia/\n  shop-api:1.0', 9.4); f.box(10.8, .3, 5.5, 2.8, '', 'n'); f.text(13.55, 2.75, 'історія випуску (release)', 10.8, True); mono(f, 11.05, 1.5, '2 superseded\n3 failed\n4 deployed: Rollback to 2', 9.4); f.arrow((9.3, 3.6), (10.8, 4.6), INK, 1.5); f.arrow((9.3, 2.8), (10.8, 1.8), INK, 1.5); f.save('helm')

# Об'єкти кейсу
f = F(17, 9.2); f.box(3.2, .2, 13.6, 8.8, '', 'n', dash=True); f.text(3.5, 8.65, 'простір імен shop', 10.4, True, GR, ha='left'); f.box(.1, 6.3, 2.4, 1.2, 'клієнт', 'n', 10.4)
def pods(x, y, n, t):
    for i in range(n): f.box(x + i * .22, y - i * .16, 2.6, 1.0, t if i == n - 1 else '', 'N', 9.6, True)
f.box(3.7, 6.3, 2.5, 1.2, 'Gateway\nHTTPRoute', 'o', 9.8, True); f.box(7.1, 6.3, 2.2, 1.2, 'Service\napi', 'b', 10, True); f.box(10.2, 5.7, 3.7, 2.8, '', 'g'); f.text(12.05, 8.15, 'Deployment api', 9.8, True); pods(10.45, 6.7, 3, 'Pod api'); f.box(14.4, 6.6, 2.2, 1.0, 'HPA', 'p', 10.4, True); f.arrow((14.4, 7.1), (13.9, 7.1), PU, 1.4)
f.arrow((2.5, 6.9), (3.7, 6.9), OR, 1.6); f.arrow((6.2, 6.9), (7.1, 6.9), INK, 1.4); f.arrow((9.3, 6.9), (10.2, 6.9), INK, 1.4)
f.box(3.7, 3.0, 2.5, 1.2, 'ConfigMap\nSecret', 'o', 9.8, True); f.path([(4.95, 4.2), (4.95, 4.9), (11.2, 4.9), (11.2, 5.7)], OR, 1.2, True); f.text(6.2, 5.15, 'змінні середовища', 9.2, color=OR)
f.box(7.1, 3.0, 2.2, 1.2, 'Service\nbroker', 'b', 10, True); f.box(10.2, 2.7, 3.7, 1.7, '', 'g'); f.text(12.05, 4.1, 'Deployment broker', 9.4, True); pods(10.75, 2.9, 1, 'Pod broker'); f.arrow((9.3, 3.6), (10.2, 3.6), INK, 1.4); f.path([(12.6, 5.7), (12.6, 4.65), (8.2, 4.65), (8.2, 4.2)], INK, 1.2)
f.box(7.1, .7, 2.2, 1.2, 'Service\ndb', 'b', 10, True); f.box(10.2, .5, 3.7, 1.7, '', 'g'); f.text(12.05, 1.9, 'StatefulSet db', 9.4, True); pods(10.75, .7, 1, 'Pod db-0'); f.arrow((9.3, 1.3), (10.2, 1.3), INK, 1.4); f.box(14.5, .8, 2.1, 1.0, 'PVC 1 ГБ', 'n', 9.8, True); f.line([13.9, 14.5], [1.3, 1.3], INK, 1.3)
f.box(3.7, .6, 2.6, 1.6, 'Deployment\nworker × 2', 'g', 9.8, True); f.arrow((6.3, 1.3), (7.1, 1.3), INK, 1.3); f.path([(6.0, 2.2), (6.0, 2.55), (6.75, 2.55), (6.75, 3.4), (7.1, 3.4)], INK, 1.2); f.text(15.5, 3.6, 'NetworkPolicy:\nдо db лише\napi і worker', 9.4, color=PU); f.save('obiekty')

# Дерево діагностики
f = F(17, 9.6); f.box(6.2, 8.4, 4.6, 1.0, 'kubectl get pods', 'N', 11, True)
rows = (('Pending', 'describe pod', 'немає ресурсів,\nтому або мітки', 'n'), ('ImagePullBackOff', 'describe pod', 'назва, тег,\nдоступ до реєстру', 'o'), ('CrashLoopBackOff', 'logs --previous', 'виняток на старті,\nконфігурація, OOM', 'o'), ('Running 0/1', 'describe pod,\nlogs', 'проба відмовляє:\nбаза, порт, шлях', 'b'), ('Running 1/1,\nале не відповідає', 'get endpointslices,\ndescribe svc', 'селектор, targetPort,\nмережева політика', 'b'))
for i, (a, b, c, col) in enumerate(rows):
    x = .1 + i * 3.4; f.box(x, 6.0, 3.25, 1.3, a, col, 9.8, i not in (1, 2)); f.arrow((8.5, 8.4), (x + 1.6, 7.3), INK, 1.2); f.box(x, 3.5, 3.2, 1.3, b, 'w', 9.6); f.arrow((x + 1.6, 6.0), (x + 1.6, 4.8), INK, 1.3); f.text(x + 1.6, 2.4, c, 9.6); f.arrow((x + 1.6, 3.5), (x + 1.6, 2.95), INK, 1.1)
f.text(8.5, .9, 'Перше слово завжди має describe: унизу, у Events, кластер сам каже, що йому завадило.', 9.6, False, NAVY); f.save('diahnostyka')
print('BAD', L.BAD) if L.BAD else print('figs ok')
