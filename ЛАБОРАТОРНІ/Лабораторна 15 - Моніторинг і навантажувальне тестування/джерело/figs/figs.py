# -*- coding: utf-8 -*-
"""Схеми лабораторної 15. python figs.py  (спільна бібліотека: ЛЕКЦІЇ/_збірка/figlib.py)"""
import sys, os
H = os.path.dirname(os.path.realpath(__file__)); R = os.path.join(H, *['..'] * 4)
sys.path.insert(0, os.path.join(R, 'ЛЕКЦІЇ', '_збірка'))
import figlib as L; from figlib import *
plt.rcParams['font.family'] = ['Arial', 'Liberation Sans']; L.OUT = os.path.join(H, '..', '..', 'рисунки'); os.makedirs(L.OUT, exist_ok=True)
RED = '#B3261E'; MONO = ['Liberation Mono']
def mono(o): o.set_family(MONO); return o
def pl(f, pts, col, lw, dash=False): f.line([p[0] for p in pts], [p[1] for p in pts], col, lw, dash)
def head(f, x, y, t, col=NAVY, size=10.5, **k): return f.text(x, y, t, size, True, col, **k)

# 1 маршрут
f = F(17, 8.4)
G = [('Бачити', 'B', 'b', [('1', 'Застосунок\nі матеріали'), ('2', 'Метрики\nв коді'), ('3', 'Prometheus,\nGrafana')]),
     ('Розуміти', 'G', 'g', [('4', 'Журнал\nJSON'), ('5', 'Запити\nPromQL'), ('6', 'Чотири\nсигнали')]),
     ('Міряти', 'O', 'o', [('7', 'Дані як\nу роботі'), ('8', 'Перший\nсценарій k6'), ('9', '200 покупців,\nНФВ-1')]),
     ('Діяти', 'P', 'p', [('10', 'Звузити\nколо'), ('11', 'Стрес\nі стрибок'), ('12', 'Сповіщення')])]
for i, (t, C1, c2, S) in enumerate(G):
    x0 = .1 + (i % 2) * 8.5; y0 = 4.35 - (i // 2) * 4.25
    f.box(x0, y0, 8.3, 3.95, '', c2, r=.1); head(f, x0 + 4.15, y0 + 3.55, t)
    for k, (n, s) in enumerate(S):
        x = x0 + .2 + k * 2.68; f.box(x, y0 + .3, 2.5, 2.75, '', C1); f.text(x + 1.25, y0 + 2.6, 'Крок ' + n, 9.5, False, 'white'); f.text(x + 1.25, y0 + 1.45, s, 10, True, 'white', wrap=2.4)
        if k < 2: f.arrow((x + 2.5, y0 + 1.7), (x + 2.68, y0 + 1.7), NAVY, 1.2, ms=7)
f.save('marshrut')

# 2 один запит, три види даних
f = F(17, 8.0)
f.box(.1, 6.55, 16.8, 1.25, 'Покупець відкрив каталог о 10:15:42, відповідь прийшла за 3,1 с', 'n', 11, True)
A = [('Метрика', 'B', 'b', 'Кошик «до 5 с»: 811 → 812\nКошик «до 2 с»: 640 → 640', 'Повільних відповідей\nбільшає: 21 %'),
     ('Журнал', 'G', 'g', '10:15:45 Warning\nПовільний запит\nGetCatalogQuery: 3080 мс\nTraceId: 5d72…c85b', 'Саме цей запит,\nсаме о цій порі'),
     ('Траса', 'P', 'p', '', 'Час згаяно на запиті\nдо бази')]
for i, (t, C1, c2, s, e) in enumerate(A):
    x = .1 + i * 5.65; f.box(x, .1, 5.5, 6.1, '', c2, r=.1); f.box(x + .15, 5.3, 5.2, .75, t, C1, 11, True); f.arrow((x + 2.75, 6.55), (x + 2.75, 6.22), NAVY, 1.4)
    f.box(x + .15, 1.75, 5.2, 3.4, '', 'w')
    if s: mono(f.text(x + 2.75, 3.45, s, 8.6))
    else:
        for k, (n, a, w) in enumerate((('GET /api/catalog', 0, 4.8), ('SQL залишки', .1, .35), ('SQL товари', .5, .6), ('SQL …', 1.15, 3.2))):
            y = 4.35 - k * .72; f.box(x + .35 + a, y, w, .3, '', 'P' if k == 3 else 'n'); f.text(x + .35 + a, y + .47, n, 8.2, ha='left')
    f.text(x + 2.75, .95, e, 10, True)
f.save('trydani')

# 3 шлях метрики
f = F(17, 8.6)
f.box(4.55, .1, 12.35, 8.4, '', 'n', r=.1); f.text(4.85, 8.1, 'Compose на вашому комп\'ютері', 10.5, True, ha='left')
f.box(.1, 5.3, 3.4, 1.7, 'k6: покупці,\nзапускаєте ви', 'O', 10.5, True); f.box(.1, .7, 3.4, 1.7, 'Ви у браузері', 'w', 10.5, True)
f.box(5.0, 5.0, 3.7, 2.3, '', 'B'); f.text(6.85, 6.65, 'api', 12, True, 'white'); f.text(6.85, 5.95, '8080: магазин', 9.6, color='white'); f.text(6.85, 5.45, '9464: /metrics', 9.6, color='white')
f.box(13.0, 5.3, 3.5, 1.7, 'db', 'G', 12, True)
f.box(8.9, 2.55, 3.6, 1.7, '', 'P'); f.text(10.7, 3.72, 'Prometheus', 11.5, True, 'white'); f.text(10.7, 3.08, 'числа + правила', 9.5, color='white')
f.box(5.0, .7, 3.6, 1.7, 'Grafana', 'b', 11.5, True); f.box(13.0, 2.55, 3.5, 1.7, 'Alertmanager', 'o', 11, True); f.box(13.0, .45, 3.5, 1.3, 'Mailpit: пошта', 'w', 10.5, True)
f.arrow((3.5, 6.15), (5.0, 6.15), OR, 2); f.text(4.25, 6.55, 'сторінки', 9, True, OR, bg='white'); f.arrow((8.7, 6.15), (13.0, 6.15), NAVY, 1.6); f.text(10.85, 6.5, 'SQL', 9.5, True)
f.arrow((9.9, 4.25), (8.05, 5.0), PU, 2); f.text(10.5, 4.72, 'читає що 5 с', 9.2, True, PU)
f.arrow((8.0, 2.4), (9.2, 2.55), BLUE, 1.6); f.text(10.05, 1.95, 'питає PromQL', 9.2, True, BLUE); f.arrow((12.5, 3.4), (13.0, 3.4), OR, 1.8); f.arrow((14.75, 2.55), (14.75, 1.75), OR, 1.8); f.text(15.75, 2.15, 'лист', 9.2, True, OR)
f.arrow((3.5, 1.55), (5.0, 1.55), NAVY, 1.6); f.save('shliakh')

# 4 кошики
f = F(17, 6.6)
B = [('0,1', 6), ('0,25', 28), ('0,5', 55), ('1', 79), ('2', 91), ('5', 98), ('10', 100)]
pl(f, [(.8, 1.2), (16.6, 1.2)], NAVY, 1.4)
for i, (t, n) in enumerate(B):
    x = 1.2 + i * 2.2; h = n / 100 * 4.5; f.box(x, 1.2, 1.6, h, '', 'O' if t == '2' else 'b', r=.02); f.text(x + .8, 1.2 + h + (.28 if t != '2' else -.32), str(n), 10.5, True, 'white' if t == '2' else INK); f.text(x + .8, .82, 'до ' + t + ' с', 10, t == '2')
pl(f, [(.8, 1.2 + 4.5 * .95), (16.6, 1.2 + 4.5 * .95)], RED, 1.4, True); f.text(2.6, 5.85, '95-й запит зі ста', 10, True, RED)
f.text(8.5, .28, 'НФВ-1: до 2 с уклався 91 запит зі ста. Треба 95, отже, не виконано', 10.5, True); f.save('koshyky')

# 5 дві моделі
f = F(17, 6.8)
for x0, t, s, c in ((.1, 'Замкнена: 200 покупців', 'новий запит лише після відповіді', 'b'), (8.6, 'Відкрита: 20 нових за секунду', 'приходять, хоч би що', 'o')):
    f.box(x0, .1, 8.3, 6.6, '', c, r=.1); head(f, x0 + 4.15, 6.25, t, size=11); f.text(x0 + 4.15, 5.75, s, 9.8, color=GR)
    pl(f, [(x0 + .8, 1.2), (x0 + 7.9, 1.2)], NAVY, 1.2); pl(f, [(x0 + .8, 1.2), (x0 + .8, 5.2)], NAVY, 1.2); f.text(x0 + 4.3, .75, 'сервер дедалі повільніший', 9.5, color=GR); f.text(x0 + 1.0, 5.2, 'черга', 9.5, True, OR, ha='left')
import math
pl(f, [(.9 + k * .1, 1.2 + 2.6 * (1 - math.exp(-k / 18))) for k in range(70)], OR, 2.4); pl(f, [(.9 + k * .1, 1.2 + 2.0 * math.exp(-k / 20)) for k in range(70)], BLUE, 2.0)
pl(f, [(9.4 + k * .1, 1.25 + .0008 * k ** 2) for k in range(70)], OR, 2.4); pl(f, [(9.4, 3.2), (16.4, 3.2)], BLUE, 2.0)
f.text(5.2, 4.1, 'не більша за 200', 9.5, True, OR); f.text(5.4, 1.95, 'новий потік спадає', 9.5, True, BLUE); f.text(12.0, 3.55, 'новий потік сталий', 9.5, True, BLUE); f.text(13.6, 4.6, 'росте без межі', 9.5, True, OR)
f.save('modeli')

# 6 звузити коло
f = F(17, 6.4)
S = [('«Магазин\nповільний»', 'скарга', 'n'), ('Яка адреса?', 'графік «Потік»,\nзапит за http_route', 'b'), ('Який ресурс?', 'графік «Насиченість»,\ndocker stats', 'b'), ('Чим він\nзайнятий?', 'лічильник запитів\nбази, журнал, траса', 'o'), ('Який рядок\nкоду?', 'метод, що породив\nцей запит', 'O')]
for i, (t, s, c) in enumerate(S):
    x = .1 + i * 3.42; h = 4.9 - i * .75; y = 1.4 + (4.9 - h) / 2; f.box(x, y, 2.95, h, '', c, r=.08); f.text(x + 1.475, 4.25, t, 10.8, True, 'white' if c == 'O' else INK, wrap=2.9); f.text(x + 1.475, 3.2, s, 8.6 if i == 4 else 9.2, color='white' if c == 'O' else GR, wrap=2.9)
    if i < 4: f.arrow((x + 2.95, 3.85), (x + 3.42, 3.85), NAVY, 1.8, ms=10)
f.box(3.52, .1, 6.37, .95, 'Крок 10', 'b', 10.5, True); f.box(10.36, .1, 6.37, .95, 'Завдання 3', 'o', 10.5, True); f.save('zvuzyty')

print('зауваження:', L.BAD)
