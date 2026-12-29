# -*- coding: utf-8 -*-
"""Схеми лабораторної 13. python figs.py  (спільна бібліотека: ЛЕКЦІЇ/_збірка/figlib.py)"""
import sys, os
H = os.path.dirname(os.path.realpath(__file__)); R = os.path.join(H, *['..'] * 4)
sys.path.insert(0, os.path.join(R, 'ЛЕКЦІЇ', '_збірка'))
import figlib as L; from figlib import *
plt.rcParams['font.family'] = ['Arial', 'Liberation Sans']; L.OUT = os.path.join(H, '..', '..', 'рисунки'); os.makedirs(L.OUT, exist_ok=True)
MONO = ['Liberation Mono']
def mono(o): o.set_family(MONO); return o
def head(f, x, y, t, col=NAVY, size=10.5, **k): return f.text(x, y, t, size, True, col, **k)

# 1 маршрут
f = F(17, 8.4)
G = [('Кластер', 'B', 'b', [('1', 'Інструменти'), ('2', 'Три вузли'), ('3', 'Перший Pod,\nDeployment')]),
     ('Застосунок', 'O', 'o', [('4', 'Образ,\nпростір імен'), ('5', 'ConfigMap,\nSecret'), ('6', 'База даних\nз томом')]),
     ('Доступ і життя', 'G', 'g', [('7', 'Застосунок,\nпроби'), ('8', 'Вхід ззовні:\nIngress'), ('9', 'Поломки, які\nлікує кластер')]),
     ('Зміни', 'P', 'p', [('10', 'Більше копій'), ('11', 'Нова версія,\nвідкіт'), ('12', 'Прибирання')])]
for i, (t, C1, c2, S) in enumerate(G):
    x0 = .1 + (i % 2) * 8.5; y0 = 4.35 - (i // 2) * 4.25
    f.box(x0, y0, 8.3, 3.95, '', c2, r=.1); head(f, x0 + 4.15, y0 + 3.55, t)
    for k, (n, s) in enumerate(S):
        x = x0 + .2 + k * 2.68; f.box(x, y0 + .3, 2.5, 2.75, '', C1); f.text(x + 1.25, y0 + 2.6, 'Крок ' + n, 9.5, False, 'white'); f.text(x + 1.25, y0 + 1.45, s, 9.6, True, 'white')
        if k < 2: f.arrow((x + 2.5, y0 + 1.7), (x + 2.68, y0 + 1.7), NAVY, 1.2, ms=7)
f.save('marshrut')

# 2 кластер і шлях запиту
f = F(17, 10.2)
f.box(.1, .1, 16.8, 10.0, '', 'n', r=.1); f.text(.4, 9.7, 'Ваш комп\'ютер, Docker', 10.5, True, ha='left')
f.box(.4, 7.0, 3.1, 1.6, 'Браузер\nlocalhost:5090', 'w', 10.5, True)
f.box(5.7, 6.5, 10.9, 2.8, '', 'b', dash=True); f.text(6.0, 8.95, 'Вузол tspp-control-plane', 10, True, BLUE, ha='left')
f.box(6.0, 6.85, 2.6, 1.55, 'Порт 30080', 'B', 10, True); f.box(9.0, 6.85, 7.3, 1.55, 'apiserver, etcd, scheduler,\ncontroller-manager', 'w', 9.8)
f.arrow((3.5, 7.65), (6.0, 7.65), NAVY, 2); f.text(4.6, 8.1, '5090 : 30080', 9, True, NAVY)
for x, n in ((.4, 'Вузол tspp-worker'), (8.6, 'Вузол tspp-worker2')): f.box(x, .4, 8.0, 5.1, '', 'g', dash=True); f.text(x + 7.75, 5.12, n, 10, True, GREEN, ha='right')
f.box(.7, 2.75, 3.1, 1.75, 'Traefik\n(Ingress)', 'P', 10.5, True); f.box(4.9, 2.75, 3.2, 1.75, 'api\nпорт 8080', 'B', 10.5, True); f.box(8.9, 2.75, 3.2, 1.75, 'api\nпорт 8080', 'B', 10.5, True); f.box(13.2, 2.75, 3.1, 1.75, 'db-0\nпорт 5432', 'G', 10.5, True)
f.box(13.2, .65, 3.1, 1.1, 'Том data-db-0', 'O', 10, True); f.arrow((14.75, 2.75), (14.75, 1.75), OR, 1.8, style='<|-|>')
f.arrow((6.6, 6.85), (2.3, 4.5), PU, 2); f.arrow((3.8, 3.6), (4.9, 3.6), NAVY, 2); f.path([(2.25, 2.75), (2.25, 1.9), (10.5, 1.9), (10.5, 2.75)], NAVY, 1.6) if hasattr(f, 'path') else None
f.arrow((12.1, 3.6), (13.2, 3.6), GREEN, 1.8); f.text(12.65, 4.0, 'db', 9.5, True, GREEN)
f.text(4.5, 1.15, 'Адреси готових копій дає Service api', 9.8, True, NAVY); f.save('klaster')

# 3 мітки
f = F(16, 7.0)
f.box(.2, 4.6, 4.6, 1.9, 'Service api\nселектор: app = api', 'P', 10.5, True); f.box(5.8, 4.6, 5.0, 1.9, 'Deployment api\n«має бути 2 копії»\nселектор: app = api', 'B', 10, True); f.box(11.6, 4.6, 4.2, 1.9, 'Service db\nселектор: app = db', 'P', 10.5, True)
for x, n, l, c in ((.6, 'Pod api, копія 1', 'app = api', 'b'), (5.8, 'Pod api, копія 2', 'app = api', 'b'), (11.6, 'Pod db-0', 'app = db', 'g')):
    f.box(x, .4, 4.2, 1.9, '', c); f.text(x + 2.1, 1.75, n, 10, True); f.box(x + .8, .62, 2.6, .62, l, 'w', 9.5, True)
f.arrow((2.2, 4.6), (2.2, 2.3), PU, 1.7); f.arrow((3.8, 4.6), (6.6, 2.3), PU, 1.7); f.arrow((7.2, 4.6), (4.0, 2.3), BLUE, 1.7); f.arrow((8.6, 4.6), (8.6, 2.3), BLUE, 1.7); f.arrow((13.7, 4.6), (13.7, 2.3), PU, 1.7); f.save('mitky')

# 4 проби
f = F(17, 7.0)
C = [('startup', 'Чи вже запустилася?', 'O', 'Чекати.\nРешта проб мовчить', '/health/live'), ('readiness', 'Чи можна надсилати\nзапити?', 'B', 'Прибрати з Service.\nКонтейнер живе далі', '/health/ready\n(питає й базу)'), ('liveness', 'Чи не зависла\nназавжди?', 'P', 'Перезапустити\nконтейнер', '/health/live\n(лише процес)')]
for t, y in (('Проба', 6.25), ('Запитання', 4.9), ('У нас питає', 3.1), ('Якщо «ні»', 1.2)): f.text(.15, y, t, 10, True, ha='left')
for i, (n, q, c, no, u) in enumerate(C):
    x = 2.6 + i * 4.85; f.box(x, 5.85, 4.6, .85, n, c, 11.5, True); f.box(x, 4.1, 4.6, 1.55, q, 'w', 10.3); f.box(x, 2.3, 4.6, 1.6, '', 'n'); mono(f.text(x + 2.3, 3.1, u, 9.3, True, NAVY)); f.box(x, .3, 4.6, 1.8, no, c.lower(), 10.5, True)
f.save('proby')

# 5 поступове оновлення
f = F(17, 6.4)
K = [('Було', [('1.0', 'b'), ('1.0', 'b')]), ('Створено третю', [('1.0', 'b'), ('1.0', 'b'), ('1.1', 'w')]), ('Нова готова,\nстару прибирають', [('1.0', 'b'), ('1.0', 'x'), ('1.1', 'G')]), ('Стало', [('1.1', 'G'), ('1.1', 'G')])]
for i, (t, P) in enumerate(K):
    x = .1 + i * 4.27; f.box(x, .9, 3.95, 5.3, '', 'n', r=.1); f.text(x + 1.97, 5.55, t, 10, True, NAVY)
    for k, (v, c) in enumerate(P):
        y = 3.75 - k * 1.25; s = {'w': 'готується', 'x': 'завершується'}.get(c, 'готова'); f.box(x + .25, y, 3.45, 1.05, f'{v}  {s}', {'x': 'o', 'w': 'w'}.get(c, c), 10, c == 'G', dash=c in 'xw')
    f.text(x + 1.97, .45, 'готових: 2', 10, True, GREEN)
    if i < 3: f.arrow((x + 3.95, 3.5), (x + 4.27, 3.5), NAVY, 1.4, ms=8)
f.save('onovlennia')

# 6 діагностика
f = F(17, 10.6)
f.box(5.4, 9.55, 6.2, .95, 'kubectl get pods', 'N', 11, True)
D = [('Pending', 'Немає місця\nабо тому', 'describe pod\nget pvc', 'o'), ('ErrImagePull,\nImagePullBackOff', 'Образу немає\nза цією адресою', 'describe pod', 'o'), ('Init:0/1', 'Чекає на\nпопередній крок', 'logs -c назва-init', 'o'), ('Росте\nRESTARTS', 'Падає сам або\nйого вбиває liveness', 'describe pod\nlogs --previous', 'r' if 'r' in getattr(L, 'C', {}) else 'p'), ('Running 0/1', 'Не проходить\nготовність', 'describe pod\nlogs', 'b'), ('Running 1/1,\nале не працює', 'Служба дивиться\nне туди', 'get endpointslices\ndescribe service', 'g')]
w = 2.7; X = [.1 + i * 2.83 for i in range(6)]
f.arrow((8.5, 9.55), (8.5, 9.05), NAVY, 1.4, style='-'); f.arrow((X[0] + w / 2, 9.05), (X[5] + w / 2, 9.05), NAVY, 1.4, style='-')
for x, (a, b, c, k) in zip(X, D):
    f.arrow((x + w / 2, 9.05), (x + w / 2, 8.45), NAVY, 1.4, ms=9); f.box(x, 6.75, w, 1.7, a, k, 8.6, True); f.arrow((x + w / 2, 6.75), (x + w / 2, 6.25), NAVY, 1.2, ms=8); f.box(x, 4.55, w, 1.7, b, 'w', 8.8); f.arrow((x + w / 2, 4.55), (x + w / 2, 4.05), NAVY, 1.2, ms=8); f.box(x, 2.45, w, 1.6, '', 'n'); mono(f.text(x + w / 2, 3.25, c, 6.9, True, NAVY))
f.box(.1, .2, 16.8, 1.75, 'Хворіти може не та частина, що скаржиться: дивіться на всі Pod простору, а не лише на один.\nЗнайшли причину: виправте файл, застосуйте його й доведіть, що працює.', 'g', 10); f.save('diahnostyka')

# місця для знімків
def place(n, what, see, h=6.2):
    f = F(16, h); f.box(.15, .15, 15.7, h - .3, '', 'n', dash=True, r=.1); f.text(8, h - .85, f'МІСЦЕ ДЛЯ ЗНІМКА {n}', 13, True, NAVY); f.text(8, h - 1.75, what, 11, True); f.text(8, (h - 2.2) / 2 + .1, see, 10.5, color=GR); f.save(f'znimok{n}')
place(1, 'Docker Desktop: розділ Containers', 'Видно: три контейнери tspp-control-plane, tspp-worker,\ntspp-worker2, усі працюють; порти 5090–5093 і 5443\nбіля tspp-control-plane.')
place(2, 'Браузер: http://localhost:5090', 'Видно: адресу з портом 5090 і каталог «Системи замовлень».')
print('\n'.join(L.BAD) or 'рисунки без зауважень')
