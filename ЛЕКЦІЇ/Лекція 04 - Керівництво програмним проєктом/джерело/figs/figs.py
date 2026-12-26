# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', '..', '_збірка'))
import figlib as L; from figlib import *; L.OUT = os.path.join(H, '..', '..', 'рисунки')
def ax(f, r):
    f.a.remove(); a = f.f.add_axes(r); f.texts = []
    for k in ('top', 'right'): a.spines[k].set_visible(False)
    return a

# портфель
f = F(16, 8.4); f.box(.1, .1, 15.8, 8.2, '', 'n'); f.text(8, 7.85, 'Портфель мережі магазинів: стратегічні цілі та бюджет року', 11.5, True, NAVY)
f.box(.5, .5, 10.2, 6.9, '', 'b'); f.text(5.6, 6.95, 'Програма «Продажі онлайн»', 11.5, True, BLUE)
for i, (t, s) in enumerate((('Проєкт 1', 'Система замовлень'), ('Проєкт 2', 'Служба доставки'), ('Проєкт 3', 'Картка постійного клієнта'))):
    f.box(.9, 4.75 - i * 1.6, 6.0, 1.35, f'{t}\n{s}', 'w', 10.5)
f.box(7.3, 1.55, 3.0, 4.55, 'Спільна вигода: третина виторгу через сайт', 'g', 10.5)
f.box(11.1, 4.0, 4.4, 3.4, 'Окремий проєкт\nНові каси', 'w', 10.5); f.box(11.1, .5, 4.4, 3.1, 'Операційна діяльність\nРобота 12 магазинів', 'o', 10.5); f.save('portfel')

# трикутник
f = F(15, 7.8); P = [(7.5, 7.0), (2.6, 1.2), (12.4, 1.2)]; f.poly(P, 'b')
f.text(7.5, 7.45, 'ЗМІСТ', 13, True, NAVY); f.text(2.3, .7, 'СТРОК', 13, True, NAVY); f.text(12.7, .7, 'ВАРТІСТЬ', 13, True, NAVY)
f.box(5.7, 2.2, 3.6, 1.4, 'ЯКІСТЬ', 'O', 13, True); f.text(1.9, 4.7, 'що робимо\nі чого не робимо', 10, color=GR); f.text(12.9, 4.7, 'люди, техніка,\nпослуги', 10, color=GR); f.text(7.5, .7, 'коли потрібен результат', 10, color=GR); f.save('trykutnyk')

# колесо
f = F(15.6, 15.6); cx = cy = 7.8; N = [('Інтеграція', 'статут, план', 'N'), ('Зміст', 'WBS', 'b'), ('Строки', 'графік', 'b'), ('Вартість', 'бюджет', 'b'), ('Якість', 'план якості', 'b'), ('Ресурси', 'команда, RACI', 'g'), ('Комунікації', 'план зустрічей', 'g'), ('Ризики', 'реєстр ризиків', 'o'), ('Закупівлі', 'договори', 'o'), ('Зацікавлені\nсторони', 'реєстр сторін', 'g')]
for i, (n, d, c) in enumerate(N):
    a0 = 90 - i * 36 + 18; a1 = a0 - 36; q = np.radians(np.linspace(a0, a1, 30)); R, r = 7.6, 2.5
    pts = [(cx + R * np.cos(z), cy + R * np.sin(z)) for z in q] + [(cx + r * np.cos(z), cy + r * np.sin(z)) for z in q[::-1]]
    m = np.radians((a0 + a1) / 2); f.poly(pts, c); X, Y = cx + 5.45 * np.cos(m), cy + 5.45 * np.sin(m); tc = 'white' if c == 'N' else INK
    f.text(X, Y + .35, n, 11.5, True, tc); f.text(X, Y - .5, d, 10, False, tc)
f.text(cx, cy, 'Проєкт', 15, True, NAVY); f.save('koleso')

# фази
f = F(17, 7.2); T = [('Ініціація', 'статут', 'p'), ('Планування', 'WBS, графік, бюджет', 'b'), ('Виконання', 'інкременти продукту', 'g'), ('Закриття', 'акт, уроки', 'n')]
for i, (n, d, c) in enumerate(T):
    x = .3 + i * 4.3; f.box(x, 3.3, 3.2, 1.9, '', c); f.text(x + 1.6, 4.65, n, 12, True); f.text(x + 1.6, 3.8, d, 9.5, wrap=3.0)
    if i < 3: f.arrow((x + 3.2, 4.25), (x + 4.3, 4.25), NAVY, 2); f.a.add_patch(Polygon([(x + 3.75, 5.75), (x + 4.05, 6.1), (x + 3.75, 6.45), (x + 3.45, 6.1)], fc=OR, ec=OR, zorder=4)); f.line([x + 3.75] * 2, [4.4, 5.75], OR, 1.2, True)
f.text(8.4, 6.85, 'точка рішення: продовжити, змінити чи зупинити', 10.5, True, OR)
f.box(.3, .9, 16.1, 1.3, 'Моніторинг і контроль: порівнюємо з базовим планом, керуємо змінами та ризиками', 'o', 10, True)
for x in (1.9, 6.2, 10.5, 14.8): f.arrow((x, 2.2), (x, 3.3), OR, 1.3, style='<|-|>')
f.save('fazy')

# зусилля
f = F(15.5, 7.6); a = ax(f, [.06, .14, .92, .8]); x = np.linspace(0, 10, 400)
for m, s, h, t, c, tx, ty in ((.7, .7, 30, 'Ініціація', PU, .75, 34), (2.8, 1.5, 55, 'Планування', BLUE, 2.5, 59), (6, 1.9, 92, 'Виконання', GREEN, 6, 96), (5.2, 3.6, 24, 'Контроль', OR, 1.05, 12), (9.1, .75, 32, 'Закриття', GR, 9.15, 36)):
    y = h * np.exp(-((x - m) / s) ** 2 / 2 * 1.4); a.plot(x, y, color=c, lw=2.4); a.fill_between(x, y, color=c, alpha=.12); a.text(tx, ty, t, color=c, fontsize=11, fontweight='bold', ha='center') if t != 'Контроль' else a.text(6.3, 12, t, color=c, fontsize=11, fontweight='bold', ha='center')
a.set_xlim(0, 10); a.set_ylim(0, 106); a.set_xticks([]); a.set_yticks([]); a.set_xlabel('початок                              час проєкту                              кінець', fontsize=10.5); a.set_ylabel('Рівень зусиль', fontsize=10.5); f.save('zusyllia')

# Такман
f = F(16, 7.6); a = ax(f, [.06, .06, .93, .9]); X = [0, 1, 2, 3, 4, 5]; from numpy import interp
xs = np.linspace(0, 5, 300); kn = [(0, 40), (.5, 46), (1.0, 40), (1.5, 25), (2, 34), (2.5, 55), (3, 68), (3.5, 85), (4, 92), (4.5, 88), (5, 70)]
ys = np.interp(xs, *zip(*kn)); ys = np.convolve(np.pad(ys, 20, 'edge'), np.ones(41) / 41, 'valid')
for i, (t, s, c) in enumerate((('Формування', 'ввічливість,\nневизначеність', LP), ('Шторм', 'суперечки про\nролі та способи', LO), ('Нормування', 'спільні\nправила', LB), ('Виконання', 'робота на\nрезультат', LG), ('Розставання', 'підсумки,\nперехід далі', LGR))):
    a.axvspan(i, i + 1, color=c); a.text(i + .5, 118, t, ha='center', fontsize=11, fontweight='bold', color=NAVY); a.text(i + .5, 8, s, ha='center', fontsize=9.5)
a.plot(xs, ys, color=NAVY, lw=3); a.set_xlim(0, 5); a.set_ylim(0, 128); a.set_xticks([]); a.set_yticks([]); a.set_ylabel('Результативність', fontsize=10.5); f.save('takman')

# канали
f = F(16, 5.6)
for k, (n, c) in enumerate(((3, 3), (5, 10), (10, 45))):
    x0 = 2.7 + k * 5.3; p = [(x0 + 1.9 * np.cos(np.pi / 2 + 2 * np.pi * i / n), 3.35 + 1.9 * np.sin(np.pi / 2 + 2 * np.pi * i / n)) for i in range(n)]
    for i in range(n):
        for j in range(i): f.line([p[i][0], p[j][0]], [p[i][1], p[j][1]], BLUE, .9)
    for q in p: f.a.add_patch(Circle(q, .2, fc=OR, ec='white', zorder=5))
    f.text(x0, .7, f'{n} ' + ('особи: 3 канали' if n == 3 else 'осіб: %d каналів' % c), 11.5, True, NAVY)
f.save('kanaly')

# Брукс
f = F(15, 7.4); a = ax(f, [.1, .17, .87, .78]); n = np.linspace(1, 20, 200); T0 = 60
a.plot(n, T0 / n, color=GR, lw=1.8, ls='--'); y = T0 / n + .055 * n * (n - 1) / 2; a.plot(n, y, color=NAVY, lw=2.8); m = n[np.argmin(y)]
a.plot([m], [y.min()], 'o', color=OR, ms=9); a.annotate('найкоротший строк', (m, y.min()), (9.5, 24), fontsize=11, fontweight='bold', color=OR, arrowprops=dict(arrowstyle='-|>', color=OR))
a.set_xticks([1, 5, 10, 15, 20]); a.text(19.6, 17, 'зі спілкуванням', fontsize=10.5, color=NAVY, ha='right'); a.text(19.8, 4.6, 'без спілкування', fontsize=10.5, color=GR, ha='right'); a.set_xlim(1, 20); a.set_ylim(0, 45); a.set_xlabel('Кількість людей', fontsize=10.5); a.set_ylabel('Строк, місяців', fontsize=10.5); f.save('bruks')

# WBS
f = F(17, 9.6); f.box(5.7, 8.3, 5.6, 1.1, 'Система замовлень', 'N', 12, True)
G = [('1 Керування', ['1.1 План', '1.2 Контроль', '1.3 Звіти']), ('2 Каталог і кошик', ['2.1 Каталог', '2.2 Пошук', '2.3 Кошик']), ('3 Оформлення та оплата', ['3.1 Оформлення', '3.2 Оплата', '3.3 Повернення']), ('4 Доставка', ['4.1 Самовивіз', '4.2 Кур\'єр', '4.3 Статуси']), ('5 Кабінет менеджера', ['5.1 Ціни', '5.2 Залишки', '5.3 Звіт']), ('6 Впрова-\nдження', ['6.1 Дані', '6.2 Навчання', '6.3 Пілот'])]
f.line([8.5, 8.5], [8.3, 7.8], NAVY); f.line([1.45, 15.55], [7.8, 7.8], NAVY)
for i, (t, s) in enumerate(G):
    x = .1 + i * 2.82; f.line([x + 1.35] * 2, [7.8, 7.3], NAVY); f.box(x, 5.7, 2.7, 1.6, t, 'B', 10.5, True); f.line([x + .15] * 2, [5.7, 1.05], GR)
    for j, q in enumerate(s): f.box(x + .35, 4.2 - j * 1.55, 2.35, 1.15, q, 'b', 9.5, pad=.03); f.line([x + .15, x + .35], [4.77 - j * 1.55] * 2, GR)
f.save('wbskeis')

# залежності
f = F(16, 8.2); D = [('Закінчення → початок (FS)', 'код кошика', 'перевірка кошика'), ('Початок → початок (SS)', 'написання тексту', 'переклад тексту'), ('Закінчення → закінчення (FF)', 'розробка', 'документування'), ('Початок → закінчення (SF)', 'нова каса працює', 'робота старої каси')]
for k, (t, p, q) in enumerate(D):
    x0 = .3 + (k % 2) * 8; y0 = 4.5 - (k // 2) * 4.2; f.text(x0 + 3.7, y0 + 3.2, t, 11, True, NAVY)
    xa, xb = [(.1, 3.9), (.1, 1.5), (.1, .1 + 0), (3.9, .1)][k]; wa, wb = [(3.3, 3.4), (3.6, 4.6), (4.9, 4.9), (3.4, 3.3)][k]
    if k == 2: xb = .1 + 1.0; wa = 4.9; wb = 3.9
    f.box(x0 + xa, y0 + 1.7, wa, .85, p, 'b', 10, pad=.03); f.box(x0 + xb, y0 + .3, wb, .85, q, 'g', 10, pad=.03)
    if k == 0: f.path([(x0 + xa + wa, y0 + 2.1), (x0 + 5.6, y0 + 2.1), (x0 + 5.6, y0 + 1.15)], OR, 1.8)
    if k == 1: f.path([(x0 + .5, y0 + 1.7), (x0 + .5, y0 + .72), (x0 + xb, y0 + .72)], OR, 1.8)
    if k == 2: f.path([(x0 + 5.0, y0 + 2.1), (x0 + 5.7, y0 + 2.1), (x0 + 5.7, y0 + .72), (x0 + 5.0, y0 + .72)], OR, 1.8)
    if k == 3: f.path([(x0 + 4.4, y0 + 1.7), (x0 + 4.4, y0 + .72), (x0 + 3.4, y0 + .72)], OR, 1.8)
f.save('zalezh')

# мережа
f = F(17, 9.8); W = {'A': ('Вимоги', 10, 0, 0), 'B': ('Архітектура', 5, 10, 10), 'C': ('Каталог', 15, 15, 15), 'D': ('Оплата', 20, 15, 20), 'E': ('Доставка', 10, 30, 30), 'F': ('Кабінет', 12, 15, 28), 'G': ('Тестування', 10, 40, 40), 'H': ('Навчання', 5, 27, 45), 'I': ('Пілот', 10, 50, 50)}
XY = {'A': (.1, 5.0), 'B': (3.0, 5.0), 'C': (6.0, 7.6), 'D': (6.0, 4.4), 'F': (6.0, 1.2), 'E': (9.0, 7.6), 'G': (11.25, 5.0), 'H': (11.25, 1.2), 'I': (14.45, 5.0)}; cr = 'ABCEGI'; bw, bh = 2.5, 2.0
for k, (x, y) in XY.items():
    n, d, es, ls = W[k]; c = 'o' if k in cr else 'b'; f.box(x, y, bw, bh, '', c, r=.05)
    for yy in (.62, 1.38): f.line([x, x + bw], [y + yy] * 2, GR, .7)
    f.line([x + .83] * 2, [y + 1.38, y + 2], GR, .7); f.line([x + 1.67] * 2, [y + 1.38, y + 2], GR, .7); f.line([x + .83] * 2, [y, y + .62], GR, .7); f.line([x + 1.67] * 2, [y, y + .62], GR, .7)
    f.text(x + bw / 2, y + 1.0, f'{k} {n}', 9, True)
    for i, v in enumerate((es, d, es + d)): f.text(x + .42 + i * .83, y + 1.69, str(v), 9.5)
    for i, v in enumerate((ls, ls - es, ls + d)): f.text(x + .42 + i * .83, y + .31, str(v), 9.5, i == 1, OR if (i == 1 and v == 0) else INK)
def lk(a, b, col=GR):
    (x, y), (X, Y) = XY[a], XY[b]; c = OR if a in cr and b in cr else GR; f.path([(x + bw, y + 1), (x + bw + .25, y + 1), (x + bw + .25, Y + 1), (X, Y + 1)] if abs(y - Y) > .1 else [(x + bw, y + 1), (X, Y + 1)], c, 2.2 if c == OR else 1.3)
for a, b in ('AB', 'BC', 'BD', 'BF', 'CE', 'FH', 'GI', 'HI'): lk(a, b)
f.path([(11.5, 8.6), (12.2, 8.6), (12.2, 7.0)], OR, 2.2); f.path([(8.5, 5.4), (10.6, 5.4), (10.6, 5.7), (11.25, 5.7)], GR); f.path([(8.75, 2.2), (10.85, 2.2), (10.85, 5.3), (11.25, 5.3)], GR)
f.box(.1, 1.2, 4.6, 2.4, '', 'n', r=.05)
for yy in (2.0, 2.8): f.line([.1, 4.7], [yy] * 2, GR, .7)
for xx in (1.63, 3.17):
    f.line([xx] * 2, [2.8, 3.6], GR, .7); f.line([xx] * 2, [1.2, 2.0], GR, .7)
f.text(2.4, 2.4, 'код і назва', 9.5, True)
for i, v in enumerate(('ES', 'дні', 'EF')): f.text(.87 + i * 1.53, 3.2, v, 9.5)
for i, v in enumerate(('LS', 'резерв', 'LF')): f.text(.87 + i * 1.53, 1.6, v, 9.5)
f.text(.15, .75, 'помаранчеве: критичний шлях', 9.5, color=OR, ha='left'); f.save('merezha')

# PERT розподіл
f = F(14, 6); a = ax(f, [.05, .2, .92, .76]); o, m, p = 12, 18, 36; al, be = 1 + 4 * (m - o) / (p - o), 1 + 4 * (p - m) / (p - o); x = np.linspace(o, p, 300); u = (x - o) / (p - o); y = u ** (al - 1) * (1 - u) ** (be - 1); y = y / y.max() * 100
a.fill_between(x, y, color=LB); a.plot(x, y, color=BLUE, lw=2.4)
for v, t, c in ((12, 'O = 12', GR), (18, 'M = 18', BLUE), (20, 'очікувана 20', OR), (36, 'P = 36', GR)):
    h = float(np.interp(v, x, y)); a.plot([v, v], [0, h], color=c, lw=1.6, ls='--'); a.text(v + {20: .25, 18: -.25, 12: -.3, 36: 0}[v], {12: 8, 18: 106, 20: 101, 36: 8}[v], t, ha={12: 'right', 18: 'right', 20: 'left', 36: 'right'}[v], color=c, fontsize=11, fontweight='bold')
a.set_xlim(8, 37); a.set_xticks(range(12, 37, 4)); a.set_ylim(0, 122); a.set_yticks([]); a.set_xlabel('Тривалість роботи D «Оплата», днів', fontsize=10.5); f.save('pertbeta')

# Монте-Карло
import random; random.seed(4)
def bp(o, m, p): return o + (p - o) * random.betavariate(1 + 4 * (m - o) / (p - o), 1 + 4 * (p - m) / (p - o))
Q = dict(A=(8, 10, 12), B=(4, 5, 6), C=(9, 15, 21), D=(12, 18, 36), E=(6, 9, 18), F=(8, 12, 16), G=(5, 10, 15), H=(4, 5, 6), I=(8, 10, 12)); R = []
for _ in range(20000):
    d = {q: bp(*Q[q]) for q in Q}; b = d['A'] + d['B']; g = max(b + d['C'] + d['E'], b + d['D'], b + d['F']) + d['G']; R.append(max(g, b + d['F'] + d['H']) + d['I'])
R = np.array(R); f = F(15, 7.4); a = ax(f, [.09, .17, .8, .77]); h, e = np.histogram(R, np.arange(48, 76, 1)); a.bar(e[:-1] + .5, h / 200, .92, color=[LG if q < 60 else LO for q in e[:-1]], ec='white')
b = a.twinx(); s = np.sort(R); b.plot(s, np.arange(len(s)) / len(s) * 100, color=NAVY, lw=2.4); b.set_ylim(0, 104); b.set_ylabel('Імовірність встигнути, %', fontsize=10.5, color=NAVY); b.spines['top'].set_visible(False)
for v, t, xy in ((60, '60 днів: 45 %', (49, 60)), (64, '64 дні: 82 %', (50.5, 90))):
    pr = (R <= v).mean() * 100; b.plot([v], [pr], 'o', color=OR, ms=7); b.annotate(t, (v, pr), xy, fontsize=11, fontweight='bold', color=OR, arrowprops=dict(arrowstyle='-|>', color=OR))
    print(v, round(pr, 1))
a.set_xlim(48, 75); a.set_xlabel('Тривалість проєкту, днів', fontsize=10.5); a.set_ylabel('Частка прогонів, %', fontsize=10.5); f.save('montekarlo')

# стискання
f = F(15, 7.2); a = ax(f, [.12, .17, .86, .78]); d = np.arange(50, 61); di = np.array([700, 682, 664, 646, 638, 630, 622, 616, 610, 605, 600]); ind = 10 * d
a.plot(d, di, color=BLUE, lw=2.2, marker='o'); a.plot(d, ind, color=GREEN, lw=2.2, marker='o'); a.plot(d, di + ind, color=NAVY, lw=2.8, marker='o'); a.plot([53], [1176], 'o', color=OR, ms=12, zorder=5)
a.text(56.5, 1105, 'разом', color=NAVY, fontsize=11, fontweight='bold'); a.text(57, 655, 'прямі витрати', color=BLUE, fontsize=11); a.text(56.6, 500, 'накладні: 10 на день', color=GREEN, fontsize=11); a.annotate('найдешевше: 53 дні', (53, 1176), (50.6, 960), fontsize=11, fontweight='bold', color=OR, arrowprops=dict(arrowstyle='-|>', color=OR))
a.set_ylim(400, 1280); a.set_xlabel('Тривалість проєкту, днів', fontsize=10.5); a.set_ylabel('тис. грн', fontsize=10.5); f.save('stysk')

# Гант
f = F(16.5, 8.4); a = ax(f, [.2, .13, .78, .83]); r = [('A Вимоги', 0, 10, 0), ('B Архітектура', 10, 5, 0), ('C Каталог, кошик', 15, 15, 0), ('D Оплата', 15, 20, 5), ('F Кабінет', 15, 12, 13), ('E Доставка', 30, 10, 0), ('H Навчання', 27, 5, 18), ('G Тестування', 40, 10, 0), ('I Пілот', 50, 10, 0)]
for i, (t, s, d, z) in enumerate(r):
    a.barh(-i, d, left=s, color=BLUE if z else OR, height=.55, zorder=3)
    if z: a.barh(-i, z, left=s + d, color='white', ec=GR, hatch='///', height=.3, zorder=2, lw=.6)
for x, y, t in ((15, .75, 'архітектура'), (40, .75, 'код готовий'), (60, .75, 'запуск')): a.plot([x], [y], 'D', color=NAVY, ms=8, zorder=5); a.text(x - 1.2, y, t, ha='right', va='center', fontsize=9.5, color=NAVY) if x != 15 else a.text(x + 1.2, y, t, ha='left', va='center', fontsize=9.5, color=NAVY)
a.set_yticks([-i for i in range(9)]); a.set_yticklabels([q[0] for q in r], fontsize=10); a.set_ylim(-8.6, 1.3); a.set_xlim(0, 62); a.set_xticks(range(0, 61, 5)); a.grid(axis='x', color='#DDD', lw=.6); a.set_axisbelow(True); a.set_xlabel('Робочий день (помаранчеве: критичний шлях, штрихування: резерв)', fontsize=10); f.save('hantkeis')

# ресурс
f = F(16.5, 6.8); f.a.remove(); f.texts = []
for k, (t, S) in enumerate((('До вирівнювання', [('C', 15, 30, 2), ('D', 15, 35, 1), ('F', 15, 27, 1), ('E', 30, 40, 1)]), ('Після: F починають на 30-й день', [('C', 15, 30, 2), ('D', 15, 35, 1), ('E', 30, 40, 1), ('F', 30, 42, 1)]))):
    a = f.f.add_axes([.06 + k * .5, .18, .43, .68]); a.set_title(t, fontsize=11.5, fontweight='bold'); base = np.zeros(45)
    for (n, s, e, q), c in zip(S, (BLUE, GREEN, PU, '#C99A2E')):
        c = dict(C=BLUE, D=GREEN, F=PU, E='#C99A2E')[n]; z = np.zeros(45); z[s:e] = q; a.bar(np.arange(45) + .5, z, 1.0, bottom=base, color=c); a.text((s + e) / 2, base[(s + e) // 2] + q / 2, n, color='white', fontsize=12, fontweight='bold', ha='center', va='center'); base += z
    a.axhline(3, color=OR, lw=2.2, ls='--'); a.text(43.8, 3.12, 'є 3', color=OR, fontsize=10.5, fontweight='bold', ha='right'); a.set_xlim(13, 44); a.set_ylim(0, 4.6); a.set_xlabel('робочий день', fontsize=10); a.set_yticks(range(5))
    for q in ('top', 'right'): a.spines[q].set_visible(False)
    if k == 0: a.set_ylabel('розробників', fontsize=10)
f.save('resurs')

# конус
f = F(16, 8); a = ax(f, [.1, .2, .88, .76]); X = [0, 1, 2, 3, 4, 5]; up = [4, 2, 1.5, 1.25, 1.1, 1]; lo = [.25, .5, .67, .8, .9, 1]
a.fill_between(X, lo, up, color=LB); a.plot(X, up, color=BLUE, lw=2.5, marker='o'); a.plot(X, lo, color=BLUE, lw=2.5, marker='o'); a.axhline(1, color=GR, lw=1, ls='--'); a.set_yscale('log'); a.set_yticks([.25, .5, 1, 2, 4]); a.set_yticklabels(['0,25', '0,5', '1', '2', '4']); a.minorticks_off()
for x, u, l in zip(X[:4], up, lo): a.text(x + .06, u * 1.13, f'×{str(u).replace(".", ",")}', fontsize=10, color=NAVY, fontweight='bold', ha='left'); a.text(x + .06, l / 1.17, f'×{str(l).replace(".", ",")}', fontsize=10, color=NAVY, fontweight='bold', va='top')
a.set_xticks(X); a.set_xticklabels(['Початкова\nідея', 'Затверджене\nбачення', 'Вимоги\nзібрано', 'Інтерфейс\nспроєктовано', 'Проєкт\nзавершено', 'Продукт\nготовий'], fontsize=9.5); a.set_xlim(-.1, 5.3); a.set_ylim(.15, 5.6); a.set_ylabel('Відношення факту до оцінки', fontsize=10.5); f.save('konus')

# FP межа
f = F(16, 8.6); f.box(5.0, .6, 6.6, 7.4, '', 'b', dash=True, lw=1.8); f.text(8.3, 7.55, 'межа застосунку', 10.5, True, BLUE); f.box(6.5, 5.4, 3.6, 1.5, 'Обробка', 'w', 12, True); f.box(5.8, 1.2, 5.0, 2.0, 'ILF: внутрішні файли\nтовари, замовлення', 'G', 11, True); f.arrow((8.3, 3.2), (8.3, 5.4), GREEN, 1.8, style='<|-|>')
f.box(.2, 4.4, 2.4, 2.6, 'Користувач', 'n', 11, True); f.box(13.4, 1.2, 2.5, 2.6, 'Інша система', 'n', 11, True); f.box(13.4, 5.0, 2.5, 2.0, 'EIF: картки клієнтів', 'O', 10.5, True)
for y, t, d, c in ((6.7, 'EI: оформити', 1, BLUE), (5.85, 'EQ: каталог', 0, PU), (5.0, 'EO: підтвердження', 0, OR)): f.arrow((2.6, y) if d else (6.5, y if y > 5.4 else 5.5), (6.5, y) if d else (2.6, y), c, 1.8); 
f.text(3.8, 7.05, 'EI', 12, True, BLUE); f.text(3.8, 6.2, 'EQ', 12, True, PU); f.text(3.8, 4.75, 'EO', 12, True, OR); f.arrow((13.4, 6.1), (10.1, 6.1), OR, 1.8); f.arrow((10.1, 5.6), (13.4, 3.4), OR, 1.8); f.text(12.35, 4.65, 'EO', 12, True, OR, bg='white')
f.text(1.4, 3.6, 'EI: ввести дані\nEQ: показати\nEO: обчислити\nй показати', 10, color=GR, va='top'); f.save('fpmezha')

# COCOMO
f = F(15, 7.6); a = ax(f, [.12, .17, .84, .78]); x = np.linspace(1, 100, 200)
for n, A, B, c in (('вбудований', 3.6, 1.2, OR), ('напівнезалежний', 3, 1.12, PU), ('органічний', 2.4, 1.05, GREEN)): y = A * x ** B; a.plot(x, y, color=c, lw=2.6); a.text(99, y[-1] + (12 if n != 'органічний' else -75), n, color=c, fontsize=11, fontweight='bold', ha='right', va='bottom' if n != 'органічний' else 'top'); a.plot([20], [A * 20 ** B], 'o', color=c, ms=6)
a.axvline(20, color=GR, lw=1, ls='--'); a.text(21, 700, '20 тис. рядків:\n56, 86 і 131 людино-місяць', fontsize=10.5, color=NAVY); a.set_xlim(0, 100); a.set_ylim(0, 1000); a.set_xlabel('Розмір, тисяч рядків', fontsize=10.5); a.set_ylabel('Зусилля, людино-місяців', fontsize=10.5); f.save('cocomo')

# матриця ризиків
f = F(14, 9.6); x0, y0, w, h = 3.0, 1.7, 2.1, 1.45; RK = {(5, 4): 'R1', (3, 5): 'R2', (4, 4): 'R3', (3, 4): 'R4', (4, 3): 'R5', (2, 5): 'R6', (3, 3): 'R7', (4, 2): 'R8', (2, 3): 'R9', (1, 5): 'R10'}
for p in range(1, 6):
    for i in range(1, 6):
        s = p * i; c = '#F1B7A0' if s >= 15 else '#FBE3B5' if s >= 8 else '#CDE8D6'; f.a.add_patch(Rectangle((x0 + (i - 1) * w, y0 + (p - 1) * h), w, h, fc=c, ec='white', lw=2, zorder=1)); f.text(x0 + i * w - .3, y0 + p * h - .25, str(s), 8.5, color=GR)
        if (p, i) in RK: f.text(x0 + (i - .5) * w, y0 + (p - .5) * h - .05, RK[p, i], 13, True, NAVY)
for p, t in enumerate(('майже\nнеможливо', 'малоймо-\nвірно', 'можливо', 'ймовірно', 'майже\nнапевно'), 1): f.text(1.9, y0 + (p - .5) * h, f'{p}  {t}', 9.5)
for i, t in enumerate(('мізерний', 'малий', 'помірний', 'великий', 'руйнівний'), 1): f.text(x0 + (i - .5) * w, 1.3, f'{i}  {t}', 9.5)
f.text(8.2, .6, 'ВПЛИВ', 11.5, True, NAVY); f.text(.4, 5.3, 'ІМОВІРНІСТЬ', 11.5, True, NAVY, rot=90); f.save('matryzia')

# risk burndown
f = F(14.5, 6.6); a = ax(f, [.13, .19, .85, .76]); s = np.arange(0, 7); v = np.array([22.8, 17.6, 14.0, 15.5, 8.2, 4.1, 1.5]); a.bar(s, v, .6, color=[BLUE if i != 3 else OR for i in s]); a.plot(s, np.linspace(22.8, 0, 7), color=GR, ls='--', lw=1.6)
for i, q in zip(s, v): a.text(i, q + .6, str(q).replace('.', ','), ha='center', fontsize=10, fontweight='bold', bbox=dict(fc='white', ec='none', pad=.8), zorder=6)
a.text(3.45, 17.2, 'виявлено новий ризик', color=OR, fontsize=10.5, fontweight='bold'); a.set_ylim(0, 27); a.set_xlabel('Кінець спринту', fontsize=10.5); a.set_ylabel('Сума очікуваних\nвтрат, днів', fontsize=10.5); f.save('ryzykburn')

# EVM
f = F(16, 9); a = ax(f, [.11, .14, .87, .82]); t = np.linspace(0, 60, 121); S = lambda q: 1200 * (3 * (q / 60) ** 2 - 2 * (q / 60) ** 3); t1 = t[t <= 30]; g = 3 * (t1 / 60) ** 2 - 2 * (t1 / 60) ** 3
a.plot(t, S(t), color=BLUE, lw=2.6); a.plot(t1, 560 * g / .5, color=OR, lw=2.6); a.plot(t1, 480 * g / .5, color=GREEN, lw=2.6)
tt = np.linspace(30, 75, 60); u = (tt - 30) / 45; a.plot(tt, 560 + 840 * (1.35 * u - .35 * u ** 3), color=OR, lw=1.8, ls='--'); a.axvline(30, color=GR, lw=1, ls='--'); a.axhline(1200, xmax=.8, color=BLUE, lw=.8, ls=':')
for y, s, c, yy in ((600, 'PV = 600', BLUE, 690), (560, 'AC = 560', OR, 560), (480, 'EV = 480', GREEN, 430)): a.plot([30], [y], 'o', color=c, ms=7); a.annotate(s, (30, y), (33.5, yy - 60 if s[0] == 'P' else yy - 100), color=c, fontsize=11.5, fontweight='bold', arrowprops=dict(arrowstyle='-', color=c)) if s[0] != 'P' else a.annotate(s, (30, y), (15, 700), color=c, fontsize=11.5, fontweight='bold', arrowprops=dict(arrowstyle='-', color=c))
a.text(2, 1215, 'BAC = 1200', color=BLUE, fontsize=11, fontweight='bold'); a.text(66, 1430, 'EAC = 1400', color=OR, fontsize=11, fontweight='bold'); a.text(29.4, 1330, 'контрольна дата', fontsize=10, color=GR, ha='right'); a.set_xlim(0, 80); a.set_ylim(0, 1500); a.set_xlabel('Робочий день', fontsize=10.5); a.set_ylabel('Наростаючим підсумком, тис. грн', fontsize=10.5); f.save('evm')

# зміни
f = F(17, 6.4)
for i, (t, c) in enumerate((('Запит на зміну', 'n'), ('Аналіз впливу', 'b'))): f.box(.1 + i * 3.1, 3.6, 2.5, 1.5, t, c, 11, True)
f.text(4.45, 3.1, 'строк, гроші,\nякість, ризики', 9.5, color=GR); f.diamond(8.5, 4.35, 3.6, 2.4, 'Рішення ради зі змін', 'o', 10); f.arrow((2.6, 4.35), (3.2, 4.35)); f.arrow((5.7, 4.35), (6.7, 4.35)); f.arrow((10.3, 4.35), (11.1, 4.35)); f.text(10.65, 4.75, 'так', 10, True, GREEN)
f.box(11.1, 3.6, 2.7, 1.5, 'Новий базовий план', 'g', 10.5, True); f.arrow((13.8, 4.35), (14.3, 4.35)); f.box(14.3, 3.6, 2.6, 1.5, 'Реалізація та перевірка', 'g', 10.5, True, pad=.05); f.arrow((8.5, 3.15), (8.5, 1.7)); f.text(8.95, 2.45, 'ні', 10, True, OR); f.box(6.7, .4, 3.6, 1.3, 'Записати причину, повідомити автора', 'n', 10); f.path([(7.55, 4.95), (7.55, 6.0), (4.45, 6.0), (4.45, 5.1)], OR, 1.3, True); f.text(6.0, 5.65, 'потрібні подробиці', 9.5, color=OR); f.save('zminy')

# вартість якості
f = F(14.5, 7); a = ax(f, [.08, .14, .9, .8]); x = np.linspace(.04, .97, 200); c1 = 9 + 14 * x / (1.12 - x); c2 = 105 * (1 - x) ** 1.25; a.plot(x, c1, color=BLUE, lw=2.3); a.plot(x, c2, color=OR, lw=2.3); a.plot(x, c1 + c2, color=NAVY, lw=2.9); m = np.argmin(c1 + c2); a.plot(x[m], (c1 + c2)[m], 'o', color=GREEN, ms=10)
a.annotate('найменша сума', (x[m], (c1 + c2)[m]), (.52, 96), color=GREEN, fontsize=11, fontweight='bold', arrowprops=dict(arrowstyle='-|>', color=GREEN)); a.text(.1, 78, 'втрати від дефектів', color=OR, fontsize=10.5, rotation=0) if 0 else a.text(.30, 53, 'втрати від дефектів', color=OR, fontsize=10.5, ha='right'); a.text(.08, 18, 'запобігання й перевірка', color=BLUE, fontsize=10.5); a.text(.2, 108, 'разом', color=NAVY, fontsize=11, fontweight='bold')
a.set_ylim(0, 135); a.set_xlim(0, 1); a.set_xticks([]); a.set_yticks([]); a.set_xlabel('Рівень якості →', fontsize=10.5); a.set_ylabel('Вартість', fontsize=10.5); f.save('vartyakosti')

# дорожня карта
f = F(17, 7.6)
for i, (t, c, Z) in enumerate((('ЗАРАЗ', 'G', ('Купити онлайн без дзвінка', 'частка замовлень без оператора 50 %', 'кошик, оплата, самовивіз')), ('ДАЛІ', 'B', ('Повертатися частіше', 'повторні покупки 30 %', 'історія, знижки, повернення')), ('ПОТІМ', 'P', ('Відкрити магазини інших міст', 'два нові міста', 'склади, нові служби доставки')))):
    x = .1 + i * 5.65; f.box(x, 6.3, 5.4, 1.1, t, c, 13, True); 
    for j, (h, z) in enumerate(zip(('Ціль', 'Показник', 'Можливі рішення'), Z)): f.box(x, 4.35 - j * 1.95, 5.4, 1.75, '', 'gbp'[i]); f.text(x + .2, 5.8 - j * 1.95, h, 9.5, True, GR, ha='left'); f.text(x + 2.7, 5.05 - j * 1.95, z, 10.5, wrap=5.0)
f.save('dorozhnia')

# оргструктури
f = F(16.5, 7.4)
for k, t in enumerate(('Функціональна', 'Матрична', 'Проєктна')):
    x = .1 + k * 5.55; f.text(x + 2.6, 7.05, t, 12, True, NAVY); f.box(x + 1.6, 5.6, 2.0, .9, 'Директор', 'N', 10, True, pad=.03)
    hd = ('Розроб-\nка', 'Тести', 'Бухгал-\nтерія') if k < 2 else ('Проєкт 1', 'Проєкт 2', 'Проєкт 3')
    for i, h in enumerate(hd):
        X = x + .6 + i * 1.6 if k == 1 else x + .05 + i * 1.75; w = 1.5 if k == 1 else 1.65; c = 'B' if k < 2 else 'O'
        f.line([X + w / 2] * 2, [5.15, 4.9], NAVY); f.box(X, 3.9, w, 1.0, h, c, 9, True, pad=.02)
        f.line([X + w / 2] * 2, [3.9, .8], BLUE if k < 2 else OR, 1.4)
        for j in range(3): f.a.add_patch(Circle((X + w / 2, 3.1 - j * 1.05), .22, fc='white', ec=BLUE if k < 2 else OR, lw=1.8, zorder=5))
    f.line([x + 2.6] * 2, [5.6, 5.15], NAVY); f.line([x + (.6 + .75 if k == 1 else .87), x + (.6 + 3.2 + .75 if k == 1 else 4.38)], [5.15] * 2, NAVY)
    if k == 1:
        for j in range(3): f.line([x + .55, x + 5.0], [3.1 - j * 1.05] * 2, OR, 1.4, True); f.text(x + .28, 3.1 - j * 1.05, f'П{j+1}', 9.5, True, OR)
f.save('orhstruktury')

# конфлікт
f = F(12.5, 8.6); f.arrow((1.4, 1.2), (12.3, 1.2), NAVY, 1.8); f.arrow((1.4, 1.2), (1.4, 8.4), NAVY, 1.8); f.text(6.9, .5, 'Зважаю на інтереси іншого →', 10.5); f.text(.6, 4.8, 'Відстоюю своє →', 10.5, rot=90)
for x, y, t, c in ((1.8, 6.4, 'Суперництво', 'o'), (8.6, 6.4, 'Співпраця', 'g'), (5.2, 4.05, 'Компроміс', 'b'), (1.8, 1.7, 'Уникання', 'n'), (8.6, 1.7, 'Пристосування', 'p')): f.box(x, y, 3.3, 1.6, t, c, 11.5, True)
f.save('konflikt')

# дерево рішень
f = F(16.5, 7.4); f.box(.1, 3.0, 2.5, 1.4, 'Модуль доставки', 'N', 10.5, True)
for y, t, c, e, A in ((5.4, 'Писати самим', 'o', 'EMV = 122', (('60 %', 'вчасно', '90'), ('40 %', 'затягнеться', '170'))), (2.0, 'Купити готовий', 'g', 'EMV = 115', (('90 %', 'підійде', '110'), ('10 %', 'доробка', '160')))):
    f.arrow((2.6, 3.7), (4.0, y), NAVY, 1.6); f.box(4.0, y - .6, 3.4, 1.2, t, c, 11, True); f.text(5.7, y - 1.0, e, 11.5, True, OR if c == 'o' else GREEN); f.arrow((7.4, y), (8.5, y), GR); f.a.add_patch(Circle((8.75, y), .25, fc='white', ec=NAVY, lw=1.8, zorder=5))
    for s, (p, n, v) in zip((.75, -.75), A): f.line([9.0, 10.4], [y, y + s], GR, 1.4); f.text(9.45, y + s * 1.05, p, 10, True, NAVY); f.box(10.4, y + s - .45, 3.4, .9, n, 'w', 10); f.text(15.1, y + s, v + ' тис.', 11, True)
f.save('derevorishen')

# Ішікава
f = F(17, 8.2); f.arrow((.3, 4.1), (13.4, 4.1), NAVY, 3); f.box(13.4, 3.2, 3.5, 1.8, 'Оплата запізнюється', 'O', 11.5, True)
for i, (t, s) in enumerate((('Люди', ('один знавець', 'немає заміни')), ('Процес', ('заявка пізно', 'немає тригера')), ('Банк', ('юристи 14 днів', 'черга заявок')))):
    x = 4.3 + i * 4.1; f.line([x - 1.5, x], [7.2, 4.1], NAVY, 1.8); f.box(x - 3.0, 7.2, 3.0, .8, t, 'B', 10.5, True)
    for j, q in enumerate(s): yy = 6.3 - j * 1.15; xx = x - 1.5 + (7.2 - yy) / 3.1 * 1.5; f.line([xx - .25, xx], [yy, yy], GR, 1.2); f.text(xx - .32, yy, q, 9, ha='right')
for i, (t, s) in enumerate((('Вимоги', ('повернення неясні', 'немає помилок')), ('Засоби', ('тест без карток', 'стара бібліотека')), ('Середовище', ('немає сертифіката', 'повільний доступ')))):
    x = 4.3 + i * 4.1; f.line([x - 1.5, x], [1.0, 4.1], NAVY, 1.8); f.box(x - 3.0, .2, 3.0, .8, t, 'B', 10.5, True)
    for j, q in enumerate(s): yy = 1.9 + j * 1.15; xx = x - 1.5 + (yy - 1.0) / 3.1 * 1.5; f.line([xx - .25, xx], [yy, yy], GR, 1.2); f.text(xx - .32, yy, q, 9, ha='right')
f.save('ishikava')

for b in L.BAD: print('!', b)
