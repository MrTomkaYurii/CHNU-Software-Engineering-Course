# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', '..', '_збірка'))
import figlib as L; from figlib import *; L.OUT = os.path.join(H, '..', '..', 'рисунки')

# 1 шари продукту
f = F(16, 8.6)
for x, y, w, h, c, t in [(0.2, .2, 15.6, 8.2, 'n', 'Програмний продукт'), (1.2, .5, 11.4, 6.9, 'b', 'Програмне забезпечення'), (2.2, .8, 6.6, 5.4, 'g', 'Комплекс програм')]:
    f.box(x, y, w, h, '', c); f.text(x + .3, y + h - .42, t, 11, True, ha='left')
f.box(3.1, 1.2, 4.8, 3.6, 'Програма:\nінструкції, що виконують алгоритм', 'N', 11)
for i, t in enumerate(['Дані та\nналаштування', 'Процедури\nвикористання', 'Технічна\nдокументація']): f.box(9.2, 4.55 - i * 1.65, 3.1, 1.4, t, 'w', 10)
for i, t in enumerate(['Гарантії\nякості', 'Супровід,\nоновлення', 'Навчання', 'Ліцензія,\nціна, реклама']): f.box(12.85, 5.95 - i * 1.72, 2.75, 1.45, t, 'w', 10)
f.save('shary')

# 2 класифікація
f = F(16, 8.8); f.box(5, 7.6, 6, 1, 'Програмне забезпечення', 'N', 11, True)
cols = [('Системне', 'b', ['Операційні системи', 'Драйвери пристроїв', 'Утиліти, антивіруси', 'Середовища виконання']), ('Прикладне', 'g', ['Корпоративні системи', 'Вебзастосунки', 'Мобільні застосунки', 'Ігри, офісні програми']), ('Інструментальне', 'o', ['Компілятори, IDE', 'Системи контролю версій', 'Засоби тестування', 'CASE-засоби']), ('Вбудоване', 'p', ['Прошивки приладів', 'Блоки керування авто', 'Медична техніка', 'Пристрої IoT'])]
for i, (t, c, it) in enumerate(cols):
    x = .2 + i * 3.95; f.path([(8, 7.6), (8, 7.05), (x + 1.85, 7.05), (x + 1.85, 6.5)]); f.box(x, 5.6, 3.7, .9, t, c.upper(), 11, True)
    for j, k in enumerate(it): f.box(x, 4.35 - j * 1.35, 3.7, 1.15, k, c, 10)
f.save('vydy')

# 3 часова шкала
f = F(17, 9.6); f.arrow((.3, 4.8), (16.8, 4.8), NAVY, 2.5)
ev = [(1951, '1956', 'Бенінгтон: стадійна модель SAGE', 'n'), (0, '1968', 'НАТО, Гарміш: «програмна інженерія»', 'o'), (0, '1970', 'Ройс: каскад і його критика', 'b'), (0, '1975', 'Базілі, Тернер: ітеративне покращення', 'g'), (0, '1986–1988', 'Боем: спіральна модель', 'p'), (0, '1990-ті', 'V-модель, RUP; ISO/IEC 12207:1995', 'b'), (0, '2001', 'Маніфест гнучкої розробки', 'g'), (0, '2009', 'DevOps: зближення розробки й експлуатації', 'o'), (0, '2026', 'Нова редакція ISO/IEC/IEEE 12207', 'n')]
for i, (_, y, t, c) in enumerate(ev):
    x = 1.35 + i * 1.77; up = i % 2 == 0; f.a.add_patch(Circle((x, 4.8), .14, fc='white', ec=NAVY, lw=2, zorder=5))
    b = 6.1 if up else 1.2; f.line([x, x], [4.94 if up else 4.66, b if up else b + 2.3], GR, 1)
    f.box(x - 1.5 if 0 < i < 8 else (x - 1.25 if i == 0 else x - 1.75), b, 3.0, 2.3, t, c, 10); f.text(x, 5.45 if False else (4.3 if up else 5.3), y, 10, True, NAVY)
f.save('chas')

# 4 декомпозиція
f = F(16, 7.6); f.box(5.2, 6.3, 5.6, 1.1, 'Система замовлень', 'N', 11, True)
sub = [('Каталог', ['Пошук', 'Картка товару']), ('Замовлення', ['Кошик', 'Оформлення']), ('Оплата', ['Платіж', 'Повернення']), ('Доставка', ['Маршрут', 'Статуси'])]
for i, (t, m) in enumerate(sub):
    x = .3 + i * 3.95; f.path([(8, 6.3), (8, 5.8), (x + 1.8, 5.8), (x + 1.8, 5.1)]); f.box(x, 4.1, 3.6, 1, t, 'B', 11, True)
    for j, k in enumerate(m): f.box(x + .6, 2.75 - j * 1.2, 3, .95, k, 'b', 10); f.path([(x + .25, 4.1), (x + .25, 3.2 - j * 1.2), (x + .6, 3.2 - j * 1.2)])
f.text(8, .5, 'Аналіз: згори вниз ↓        Збирання: знизу вгору ↑', 10.5, True, NAVY); f.save('dekomp')

# 5 вкладеність понять
f = F(16, 7.4)
for i, (t, d, c) in enumerate([('Життєвий цикл', 'що відбувається з продуктом від задуму до вилучення', 'n'), ('Модель життєвого циклу', 'у якому порядку йдуть стадії', 'b'), ('Методологія', 'хто, як і з якими артефактами працює', 'g'), ('Процес команди', 'як саме це робимо ми в цьому проєкті', 'o')]):
    f.box(.2 + i * .9, .2 + i * .25, 15.6 - i * 1.8, 7 - i * 1.75, '', c); f.text(8, 6.72 - i * 1.5, t, 11.5, True); f.text(8, 6.2 - i * 1.5, d, 10)
f.save('ponyattya')

# 6 коло ЖЦ
f = F(16, 10.6); ph = [('1. Планування', 'n'), ('2. Вимоги', 'b'), ('3. Проєктування', 'b'), ('4. Реалізація', 'g'), ('5. Тестування', 'g'), ('6. Впровадження', 'o'), ('7. Супровід', 'o')]
cx, cy, rx, ry = 8, 5.3, 5.7, 4.1; an = lambda i: np.pi / 2 - i * 2 * np.pi / 7; pt = lambda a: np.array([cx + rx * np.cos(a), cy + ry * np.sin(a)])
f.a.add_patch(Ellipse((cx, cy), 2 * rx, 2 * ry, fc='none', ec='#B9CBE0', lw=5, zorder=1))
for i, (t, c) in enumerate(ph): x, y = pt(an(i)); f.box(x - 1.75, y - .6, 3.5, 1.2, t, c, 11, True)
for i in range(7):
    p, q = pt(an(i)), pt(an(i + 1)); ts = np.linspace(an(i), an(i + 1), 200); free = [u for u in ts if all(abs(pt(u)[0] - z[0]) > 1.8 or abs(pt(u)[1] - z[1]) > .65 for z in (p, q))]
    u = free[len(free) // 2]; m = pt(u); d = pt(u - .01) - m; d = d / np.hypot(*d); n = np.array([-d[1], d[0]]); f.a.add_patch(Polygon([m + d * .3, m - d * .22 + n * .26, m - d * .22 - n * .26], closed=True, fc=NAVY, ec=NAVY, zorder=4))
f.text(8, 5.7, 'Нова потреба запускає\nнаступний оберт', 11, True, NAVY); f.text(8, 4.6, 'або продукт вилучають\nз експлуатації', 10, color=GR); f.save('kolo')

# 7 потік артефактів
f = F(17, 9.2); A = [('Планування', 'Статут, план,\nреєстр ризиків'), ('Вимоги', 'SRS, критерії\nприймання'), ('Проєктування', 'Архітектура,\nмодель даних'), ('Реалізація', 'Код,\nмодульні тести'), ('Тестування', 'Звіт про тести,\nдефекти'), ('Впровадження', 'Реліз, інструкції\nкористувача'), ('Супровід', 'Заявки на зміни,\nнові версії')]
pos = [(.2, 6.3), (4.5, 6.3), (8.8, 6.3), (13.1, 6.3), (13.1, 1.6), (8.8, 1.6), (4.5, 1.6)]
for i, ((t, d), (x, y)) in enumerate(zip(A, pos)): f.box(x, y + 1.35, 3.7, .95, t, 'B', 11, True); f.box(x, y, 3.7, 1.3, d, 'b', 10)
for i in range(3): f.arrow((pos[i][0] + 3.7, 7.6), (pos[i + 1][0], 7.6), NAVY, 1.8)
f.arrow((14.95, 6.3), (14.95, 3.9), NAVY, 1.8)
for i in (4, 5): f.arrow((pos[i][0], 2.8), (pos[i + 1][0] + 3.7, 2.8), NAVY, 1.8)
f.path([(5.4, 3.9), (5.4, 6.3)], OR, 1.5, True); f.text(5.6, 5.1, 'запит на зміну', 10, color=OR, ha='left'); f.path([(13.9, 3.9), (13.9, 6.3)], OR, 1.5, True); f.text(13.7, 5.1, 'дефект', 10, color=OR, ha='right')
f.path([(9.7, 3.9 - 2.3), (9.7, .7), (16.5, .7)], GR, 1.2, True, False) if False else None
f.text(8.5, .7, 'Суцільні стрілки — передача артефактів, пунктир — зворотний зв\'язок', 10, color=GR); f.save('potik')

# 8 12207:1995
f = F(17, 9); f.box(.2, 3.7, 6.6, 5.1, '', 'b'); f.box(7.1, .2, 9.7, 8.6, '', 'g') if False else None
def grp(x, y, w, h, t, items, c, nc, bh=.85, size=10):
    f.box(x, y, w, h, '', c.lower()); f.text(x + w / 2, y + h - .42, t, 11, True); cw = (w - .3 * (nc + 1)) / nc
    for i, k in enumerate(items): f.box(x + .3 + (i % nc) * (cw + .3), y + h - 1.75 - (i // nc) * (bh + .2), cw, bh, k, 'w', size)
f.a.clear(); f.a.set_xlim(0, 17); f.a.set_ylim(0, 9); f.a.axis('off'); f.texts = []
grp(.2, 2.95, 6.3, 5.85, 'Основні процеси', ['Придбання', 'Постачання', 'Розробка', 'Експлуатація', 'Супровід'], 'B', 1, .72)
grp(6.8, 2.95, 10, 5.85, 'Допоміжні процеси', ['Документування', 'Управління конфігурацією', 'Забезпечення якості', 'Верифікація', 'Валідація (атестація)', 'Спільний огляд', 'Аудит', 'Розв\'язання проблем'], 'G', 2, .95)
grp(.2, .2, 16.6, 2.45, 'Організаційні процеси', ['Управління', 'Інфраструктура', 'Удосконалення', 'Навчання'], 'O', 4, .95); f.save('iso1995')

# 9 12207:2026
f = F(17, 15.4)
grp(.2, 12.9, 16.6, 2.3, '6.1. Процеси угоди (2)', ['Придбання', 'Постачання'], 'P', 2, .8)
grp(.2, 9.05, 16.6, 3.6, '6.2. Процеси організаційного забезпечення проєктів (6)', ['Управління моделлю ЖЦ', 'Інфраструктура', 'Портфель', 'Людські ресурси', 'Якість', 'Знання'], 'O', 3, .95)
grp(.2, 5.2, 16.6, 3.6, '6.3. Процеси технічного управління (8)', ['Планування проєкту', 'Оцінювання й контроль', 'Управління рішеннями', 'Управління ризиками', 'Управління конфігурацією', 'Управління інформацією', 'Вимірювання', 'Забезпечення якості'], 'G', 4, .95)
grp(.2, .2, 16.6, 4.75, '6.4. Технічні процеси (14)', ['Аналіз бізнесу або місії', 'Потреби й вимоги сторін', 'Вимоги до системи', 'Архітектура', 'Детальний проєкт', 'Системний аналіз', 'Реалізація', 'Інтеграція', 'Верифікація', 'Передача', 'Валідація', 'Експлуатація', 'Супровід', 'Вилучення'], 'B', 5, .98, 9.5); f.save('iso2026')

# 10 ціна помилки
f = F(16, 8.4); f.a.remove(); a = f.f.add_axes([.1, .13, .82, .82]); X = np.arange(5)
hi = [1, 5, 10, 50, 100]; lo = [1, 1.5, 2.2, 3.5, 5]
a.plot(X, hi, '-o', color=OR, lw=2.2, label='Великі критичні системи (до 100:1)'); a.plot(X, lo, '-s', color=GREEN, lw=2.2, label='Малі некритичні системи (близько 5:1)')
a.fill_between(X, lo, hi, color='#F2D9C9', alpha=.45); a.set_yscale('log'); a.set_yticks([1, 2, 5, 10, 20, 50, 100]); a.set_yticklabels(['1', '2', '5', '10', '20', '50', '100']); a.minorticks_off()
a.set_xticks(X); a.set_xticklabels(['Вимоги', 'Проєктування', 'Кодування', 'Тестування', 'Експлуатація'], fontsize=10.5); a.set_ylabel('Відносна вартість виправлення', fontsize=10.5); a.grid(alpha=.3); a.legend(frameon=False, fontsize=10.5, loc='upper left')
for k in ('top', 'right'): a.spines[k].set_visible(False)
f.texts = []; f.save('cina')

# 11 каскад із воротами
S7 = ['Планування', 'Вимоги', 'Проєктування', 'Реалізація', 'Тестування', 'Впровадження', 'Супровід']; D7 = ['план', 'SRS', 'проєкт', 'код', 'звіт', 'акт', '']
f = F(16, 10.2)
for i, t in enumerate(S7):
    x, y = .2 + i * 2.0, 8.9 - i * 1.42; f.box(x, y, 3.5, 1.0, t, 'b' if i < 6 else 'n', 11, True)
    if i < 6:
        f.path([(x + 3.5, y + .5), (x + 4.05, y + .5), (x + 4.05, y - .42)], NAVY, 1.7); f.poly([(x + 4.05 - .0, y + .78), (x + 4.33, y + .5), (x + 4.05, y + .22), (x + 3.77, y + .5)], 'O')
        f.text(x + 4.5, y + .5, D7[i], 10, color=OR, ha='left', italic=True)
f.poly([(.5, .95), (.78, .67), (.5, .39), (.22, .67)], 'O'); f.text(1, .67, 'ворота: стадію прийнято,\nдокумент затверджено', 10, ha='left'); f.save('kaskad')

# 12 каскад зі зворотними зв'язками
f = F(16, 10.2)
for i, t in enumerate(S7):
    x, y = .2 + i * 2.0, 8.9 - i * 1.42; f.box(x, y, 3.5, 1.0, t, 'b' if i < 6 else 'n', 11, True)
    if i < 6: f.path([(x + 3.5, y + .5), (x + 4.05, y + .5), (x + 4.05, y - .42)], NAVY, 1.7); f.path([(x + 2.0, y - .92), (x + 1.2, y - .92), (x + 1.2, y)], OR, 1.6, True)
f.arrow((.3, 1.3), (1.5, 1.3), NAVY, 1.7); f.text(1.7, 1.3, 'перехід на наступну стадію', 10, ha='left'); f.arrow((.3, .6), (1.5, .6), OR, 1.6, True); f.text(1.7, .6, 'повернення на сусідню стадію', 10, ha='left'); f.save('kaskad_zv')

# 13 перекриття
f = F(16, 7.6); T = ['Вимоги', 'Проєктування', 'Реалізація', 'Тестування', 'Впровадження']
for q, (st, ln, nm) in enumerate([([0, 2, 4, 6, 8], [2] * 5, 'Чистий каскад: 10 місяців'), ([0, 1.2, 2.4, 3.8, 5.6], [2, 2.2, 2.6, 2.4, 1.4], 'З перекриттям: 7 місяців')]):
    y0 = 4.35 - q * 3.6; f.text(.2, y0 + 2.95, nm, 11, True, NAVY, ha='left')
    for i, t in enumerate(T):
        x = 3.4 + st[i] * 1.23; f.box(x, y0 + 2.2 - i * .5, ln[i] * 1.23, .44, '', 'BGOPN'[i], r=.05); f.text(.2, y0 + 2.42 - i * .5, t, 10, ha='left')
    f.line([3.4, 15.8], [y0 + .1, y0 + .1], GR, 1)
    for m in range(0, 11): f.line([3.4 + m * 1.23] * 2, [y0 + .1, y0 + 2.7], '#D5DBE0', .7, z=1); f.text(3.4 + m * 1.23, y0 - .1, str(m), 9, color=GR)
f.save('perekryttya')

# 14 V-модель
f = F(17, 10.8); LFT = ['Вимоги користувача', 'Вимоги до системи', 'Архітектура', 'Детальний проєкт']; RT = ['Приймальне тестування', 'Системне тестування', 'Інтеграційне тестування', 'Модульне тестування']; PL = ['план приймання', 'план системних тестів', 'план інтеграції', '']
for i in range(4):
    x, y = .2 + i * 1.3, 9.3 - i * 2.0; xr = 17 - x - 3.7
    f.box(x, y, 3.7, 1.15, LFT[i], 'b', 10.5, True); f.box(xr, y, 3.7, 1.15, RT[i], 'g', 10.5, True); f.arrow((x + 3.7, y + .57), (xr, y + .57), OR, 1.4, True)
    PL[i] and f.text(8.5, y + .88, PL[i], 10, color=OR)
    if i < 3: f.arrow((x + 2.5, y), (x + 2.5, y - .85), NAVY, 1.8); f.arrow((xr + 1.2, y - .85), (xr + 1.2, y), NAVY, 1.8)
f.box(6.6, .9, 3.8, 1.15, 'Реалізація', 'N', 11, True); f.path([(5.6, 3.3), (5.6, 1.47), (6.6, 1.47)], NAVY, 1.8); f.path([(10.4, 1.47), (11.4, 1.47), (11.4, 3.3)], NAVY, 1.8)
f.text(2.4, 1.47, 'Розкладання:\nспецифікуємо', 11, True, BLUE); f.text(14.6, 1.47, 'Збирання:\nперевіряємо', 11, True, GREEN); f.save('vmodel')

# 15 пилоподібна (за Rowen/Bruegge)
def saw(name, shark):
    rows = [('Замовник', 'g')] + ([('Керівник', 'o')] if shark else []) + [('Розробник: вимоги', 'b'), ('Розробник: проєкт', 'b'), ('Розробник: деталі', 'b')]
    h = 1.75; n = len(rows); H = .9 + n * h + .2; f = F(17, H); Y = {}
    for k, (t, c) in enumerate(rows): y = H - .2 - (k + 1) * h; f.box(.1, y, 16.8, h - .1, '', c, lw=.7, r=.05); f.text(.3, y + h / 2 - .05, t, 10, True, ha='left', wrap=1.9); Y[k] = y + h / 2 - .05
    a, m, d, z = 0, 1, n - 2, n - 1; an = n - 3
    N = [(a, 'Вимоги до системи', 'w'), (an, 'Аналіз вимог', 'w'), (a, 'Прототип 1', 'G'), (d, 'Попередній проєкт', 'w')] + ([(m, 'Огляд', 'O')] if shark else []) + [(z, 'Детальний проєкт', 'w'), (a, 'Прототип 2', 'G'), (z, 'Реалізація, мод. тести', 'w'), (d, 'Інтеграція, сист. тести', 'w'), (a, 'Приймання', 'G')]
    X = np.linspace(3.45, 15.75, len(N)); bw = 2.05
    for i, (r, t, c) in enumerate(N):
        f.box(X[i] - bw / 2, Y[r] - .52, bw, 1.04, t, c, 9.5, c in 'GO', pad=.06)
        if i: q = N[i - 1][0]; f.path([(X[i - 1] + bw / 2, Y[q]), (X[i], Y[q]), (X[i], Y[r] + (.52 if q < r else -.52))], NAVY, 1.7)
    f.arrow((2.4, .45), (16.8, .45), GR, 1.2); f.text(9.6, .45, 'час', 10, color=GR, bg='white'); f.save(name)
saw('pyla', False); saw('akula', True)

# 16 інкременти
f = F(17, 8.8); f.box(.2, 3.1, 2.7, 5.5, 'Спільні вимоги й архітектура', 'N', 11, True)
INC = [('Інкремент 1: каталог, кошик', 'b'), ('Інкремент 2: + оплата', 'g'), ('Інкремент 3: + доставка', 'o')]; REL = []
for i, (t, c) in enumerate(INC):
    y = 7.0 - i * 1.9; x = 3.6 + i * 2.75; f.text(x, y + 1.22, t, 10, True, ha='left'); f.arrow((2.9, y + .45), (x, y + .45), NAVY, 1.4)
    for j, s in enumerate(['Проєкт', 'Код', 'Тест']): f.box(x + j * 1.75, y, 1.7, .9, s, c, 10)
    f.arrow((x + 5.2, y + .45), (x + 5.65, y + .45), NAVY, 1.5); f.box(x + 5.65, y, 1.8, .9, f'Реліз {i+1}', c.upper(), 10.5, True)
f.text(.2, 2.35, 'Що має користувач після кожного релізу:', 10.5, True, NAVY, ha='left')
for i, (t, c) in enumerate([('Каталог, кошик', 'b'), ('Каталог, кошик, оплата', 'g'), ('Каталог, кошик, оплата, доставка', 'o')]): f.box(.2 + i * 5.63, .3, 5.34, 1.5, f'Реліз {i+1}: ' + t[0].lower() + t[1:], c, 10.5)
f.save('inkrement')

# 17 користь/вартість
f = F(16, 7.6); f.a.remove(); f.texts = []; a = f.f.add_axes([.105, .16, .87, .78]); t = np.linspace(0, 12, 400)
a.plot(t, np.where(t < 10, 0, 100), color=BLUE, lw=2.4, label='Каскад: уся користь наприкінці'); s = np.where(t < 3, 0, np.where(t < 6, 45, np.where(t < 9, 75, 100))); a.plot(t, s, color=GREEN, lw=2.4, label='Інкременти: користь після кожного релізу')
a.fill_between(t, s, np.where(t < 10, 0, 100), where=s >= np.where(t < 10, 0, 100), color='#CFE8D8', alpha=.6); a.text(6.6, 28, 'додатково отримана\nкористь', fontsize=10.5, color=GREEN, ha='center'); a.set_xlabel('Місяці проєкту', fontsize=10.5); a.set_ylabel('Доступні функції, %', fontsize=10.5); a.set_xlim(0, 12); a.set_ylim(0, 138); a.set_yticks(range(0, 101, 20)); a.legend(frameon=False, loc='upper left', fontsize=10.5, ncol=1); a.grid(alpha=.3)
for k in ('top', 'right'): a.spines[k].set_visible(False)
f.save('koryst')

# 18 інкремент vs ітерація
f = F(16, 8.4)
def scr(x, y, parts, q):
    f.box(x, y, 3.6, 2.6, '', 'w', r=.06); lab = [('Список товарів', 1.75), ('Кошик', 1.0), ('Оплата', .25)]
    for (t, dy), on in zip(lab, parts):
        if on: f.box(x + .2, y + dy, 3.2, .62, t, {1: 'n', 2: 'b', 3: 'B'}[on], 10, r=.05, dash=on == 1)
for r, (nm, st) in enumerate([('Інкрементно: додаємо готові частини', [(3, 0, 0), (3, 3, 0), (3, 3, 3)]), ('Ітеративно: уточнюємо все разом', [(1, 1, 1), (2, 2, 2), (3, 3, 3)])]):
    y = 4.45 - r * 4.2; f.text(.2, y + 3.25, nm, 11, True, NAVY, ha='left')
    for i, p in enumerate(st):
        scr(.6 + i * 5.2, y, p, 0)
        if i < 2: f.arrow((4.35 + i * 5.2, y + 1.3), (5.65 + i * 5.2, y + 1.3), NAVY, 1.8)
f.save('ink_iter')

# 19 PDCA
f = F(12, 7.4); cx, cy = 6, 3.6
for i, (t, c) in enumerate([('Plan\nплануй', 'B'), ('Do\nроби', 'G'), ('Check\nперевір', 'O'), ('Act\nкоригуй', 'P')]):
    a0 = 90 - i * 90; f.a.add_patch(Wedge((cx, cy), 3.2, a0 - 88, a0 - 2, width=1.75, fc=C[c][0], ec='white', lw=1)); m = np.radians(a0 - 45); f.text(cx + 2.33 * np.cos(m), cy + 2.33 * np.sin(m), t, 10.5, True, 'white')
f.text(cx, cy, 'Ітерація', 11, True, NAVY)
for i, (x, y, t, ha) in enumerate([(9.4, 5.9, 'ціль, задачі', 'left'), (9.4, 1.3, 'робоча\nверсія', 'left'), (2.6, 1.3, 'відгук,\nміри', 'right'), (2.6, 5.9, 'зміна плану', 'right')]): f.text(x, y, t, 10, color=GR, ha=ha)
f.save('pdca')

# 20 горизонтальний / вертикальний прототип
f = F(16, 7.2); lay = ['Інтерфейс', 'Бізнес-логіка', 'Дані']; fn = ['Каталог', 'Кошик', 'Оплата', 'Доставка']
for q, nm in enumerate(['Горизонтальний: усі екрани, без логіки', 'Вертикальний: одна функція наскрізь']):
    x0 = .2 + q * 8.1; f.text(x0 + 3.75, 6.75, nm, 10.5, True, NAVY)
    for i, l in enumerate(lay):
        f.text(x0, 4.55 - i * 1.6, l.replace('-', '-\n') if '-' in l else l, 9.5, ha='left')
        for j in range(4): on = (i == 0) if q == 0 else (j == 2); f.box(x0 + 2.0 + j * 1.42, 3.85 - i * 1.6, 1.32, 1.4, '', 'O' if on else 'n', r=.05)
    for j, t in enumerate(fn): f.text(x0 + 2.66 + j * 1.42, 5.75, t, 9, rot=0)
f.save('proto_vydy')

# 21а V і пила поруч
f = F(16, 7.4)
for q, (nm, xs, ys, dots) in enumerate([('V-модель', [0, 3, 6], [0, -3.6, 0], [0, 2]), ('Пилоподібна', [0, .8, 1.6, 3.0, 3.9, 4.9, 6], [0, -1.2, 0, -3.6, 0, -3.6, 0], [0, 2, 4, 6])]):
    x0 = 1.0 + q * 8; y0 = 5.4; f.text(x0 + 3, 6.95, nm, 11.5, True, NAVY); f.line([x0 - .6, x0 + 6.6], [y0, y0], GREEN, 1.4, True); f.line([x0 + x for x in xs], [y0 + y for y in ys], NAVY, 2.6)
    for i in dots: f.a.add_patch(Circle((x0 + xs[i], y0), .2, fc=GREEN, ec='white', lw=1.2, zorder=5))
    f.text(x0 + 3, 6.2, f'зустрічей із замовником: {len(dots)}', 10, color=GREEN); f.arrow((x0 - .6, 1.2), (x0 + 6.6, 1.2), GR, 1.2); f.text(x0 + 3, .7, 'час', 10, color=GR)
f.text(.3, 3.4, 'деталізація →', 10, color=GR, rot=-90); f.save('v_pyla')

# 22 шкала
f = F(16, 5.8); f.arrow((.4, 2.9), (15.7, 2.9), NAVY, 2.5, style='<|-|>')
for i, (x, t, c) in enumerate([(1.8, 'Каскад', 'b'), (3.8, 'V-модель', 'b'), (5.9, 'Пилоподібна', 'n'), (8.0, 'Інкрементна', 'n'), (10.1, 'Спіральна', 'o'), (12.2, 'Ітеративна', 'g'), (14.2, 'Гнучкі', 'g')]):
    up = i % 2 == 0; f.box(x - 1.35, 3.6 if up else 1.25, 2.7, .95, t, c, 10.5, True); f.line([x, x], [2.9, 3.6 if up else 2.2], GR, 1); f.a.add_patch(Circle((x, 2.9), .12, fc='white', ec=NAVY, lw=1.8, zorder=5))
f.text(.3, 5.3, 'ПРОГНОЗОВАНІ\nплан фіксує обсяг', 10, True, BLUE, ha='left'); f.text(15.7, 5.3, 'АДАПТИВНІ\nплан змінюється з відгуком', 10, True, GREEN, ha='right'); f.text(8, .5, 'Невизначеність вимог зростає →', 10.5, color=GR); f.save('shkala')

# 23 дерево вибору
f = F(17, 11.6)
def q(x, y, t, w=4.6): f.box(x - w / 2, y, w, 1.35, t, 'o', 10.5, True)
def leaf(x, y, t, c, w=3.3): f.box(x - w / 2, y, w, 1.35, t, c, 10.5, True)
def br(x, y, xl, yl, xr, yr):
    m = y - .75
    for xx, yy, t, s in ((xl, yl, 'так', -1), (xr, yr, 'ні', 1)): f.path([(x, y), (x, m), (xx, m), (xx, yy + 1.35)], NAVY, 1.6); f.text((x + xx) / 2, m + .25, t, 10.5, True)
q(7.95, 10.05, 'Вимоги ясні\nй стабільні?'); q(4.0, 6.9, 'Відмова загрожує життю або грошам?'); q(11.9, 6.9, 'Є великі технічні ризики?'); q(13.9, 3.75, 'Замовник доступний щотижня?')
leaf(2.0, 3.75, 'V-модель, пилоподібна', 'B'); leaf(6.0, 3.75, 'Каскад або інкрементна', 'B'); leaf(9.75, 3.75, 'Спіральна', 'O', 2.8); leaf(11.5, .4, 'Гнучкі, ітеративна', 'G', 3.2); leaf(15.2, .4, 'Інкрементна з прототипами', 'P', 3.1)
br(7.95, 10.05, 4.0, 6.9, 11.9, 6.9); br(4.0, 6.9, 2.0, 3.75, 6.0, 3.75); br(11.9, 6.9, 9.75, 3.75, 13.9, 3.75); br(13.9, 3.75, 11.5, .4, 15.2, .4); f.save('derevo')

# стани дефекту (UML)
f = F(16.5, 5.2); st = lambda x, y, s: f.box(x - 1.3, y - .5, 2.6, 1, s, 'b', 10.5, r=.25); y = 3.4
for x, s in [(3.3, 'Новий'), (7.2, 'Призначений'), (11.1, 'Виправлений'), (14.6, 'Закритий')]: st(x, y, s)
st(7.2, .9, 'Відхилений'); f.a.add_patch(Circle((.5, y), .2, fc=INK, ec=INK))
fin = lambda x, y: (f.a.add_patch(Circle((x, y), .26, fc='white', ec=INK, lw=1.4)), f.a.add_patch(Circle((x, y), .15, fc=INK, ec=INK)))
fin(14.6, .9); f.arrow((.7, y), (2.0, y), NAVY); f.arrow((4.6, y), (5.9, y), NAVY); f.arrow((8.5, y + .2), (9.8, y + .2), NAVY); f.arrow((12.4, y), (13.3, y), NAVY); f.arrow((14.6, 2.9), (14.6, 1.16), NAVY)
f.path([(3.3, 2.9), (3.3, .9), (5.9, .9)], NAVY); f.arrow((8.5, .9), (14.34, .9), NAVY); f.path([(11.1, 2.9), (11.1, 2.0), (7.2, 2.0), (7.2, 2.9)], NAVY)
for x, yy, s in [(1.35, 4.3, 'зареєстровано'), (5.25, 4.3, 'підтверджено'), (9.15, 4.3, 'код змінено'), (12.85, 4.5, 'перевірка\nпройшла'), (9.15, 1.68, 'перевірка не пройшла'), (4.6, .55, 'не дефект')]: f.text(x, yy, s, 9.5)
f.save('uml_defekt')

# будова опису процесу (UML)
f = F(16, 7.4); bx = lambda x, y, s: f.box(x - 2.2, y, 4.4, 1.05, s, 'b', 10.5, r=.04)
bx(3, 5.9, 'Група процесів'); bx(3, 3.1, 'Процес (має мету)'); bx(13, 3.1, 'Результат'); bx(3, .3, 'Діяльність'); bx(13, .3, 'Завдання: вимога, рекомендація, дозвіл')
def comp(a, b, l1, l2):
    d = np.array(b) - a; d = d / np.hypot(*d); n = np.array([-d[1], d[0]]); a = np.array(a); f.a.add_patch(Polygon([a, a + d * .25 + n * .13, a + d * .5, a + d * .25 - n * .13], closed=True, fc=NAVY, ec=NAVY, zorder=4)); f.line([a[0], b[0]], [a[1], b[1]], NAVY, 1.4)
    v = abs(d[1]) > .5; f.text(*(a + d * .3 + (np.array([.3, 0]) if v else np.array([.15, .3]))), l1, 10); f.text(*(np.array(b) - d * (.3 if v else .45) + (np.array([.45, 0]) if v else np.array([0, .3]))), l2, 10)
comp((3, 5.9), (3, 4.15), '1', '1..*'); comp((5.2, 3.62), (10.8, 3.62), '1', '1..*'); comp((3, 3.1), (3, 1.35), '1', '1..*'); comp((5.2, .82), (10.8, .82), '1', '1..*')
f.path([(4.6, 1.35), (4.6, 2.2), (13, 2.2), (13, 3.1)], NAVY, 1.3, True); f.text(8.8, 2.48, 'сприяє досягненню', 10, italic=True); f.save('uml_proces')

# канали спілкування
f = F(16, 6.4)
for k, (n, cx) in enumerate([(4, 2.7), (7, 8), (15, 13.3)]):
    P = [(cx + 2.05 * np.sin(2 * np.pi * i / n), 3.75 + 2.05 * np.cos(2 * np.pi * i / n)) for i in range(n)]
    for i in range(n):
        for j in range(i): f.line([P[i][0], P[j][0]], [P[i][1], P[j][1]], '#8FB0D0', .9 if n < 15 else .55, z=1)
    for p in P: f.a.add_patch(Circle(p, .2 if n < 15 else .16, fc='bgo'[k] and [BLUE, GREEN, OR][k], ec='white', lw=1, zorder=4))
    f.text(cx, .75, f'{n} {"особи" if n == 4 else "осіб"}\n{n * (n - 1) // 2} каналів', 11, True)
f.save('kanaly')

# поступ і певність
f = F(16, 7.2); f.a.remove(); f.texts = []; t = np.linspace(0, 10, 300)
rp = np.interp(t, [0, 2, 4, 6, 7, 10], [0, 22, 45, 72, 88, 100]); k1 = np.interp(t, [0, 6, 7, 8, 9, 10], [5, 20, 35, 62, 85, 100]); k2 = np.interp(t, [0, 2, 4, 6, 8, 10], [2, 16, 36, 56, 77, 100])
for i, (k, tt) in enumerate([(k1, 'Перевірка наприкінці'), (k2, 'Перевірка на кожному кроці')]):
    a = f.f.add_axes([.095 + i * .475, .15, .41, .72]); r = rp if i == 0 else np.interp(t, [0, 10], [0, 100]); a.plot(t, r, color=BLUE, lw=2.2, label='звіт про виконання'); a.plot(t, k, color=OR, lw=2.2, ls='--', label='перевірено дією'); a.fill_between(t, r, k, color='#F2D9C9', alpha=.6)
    a.set_title(tt, fontsize=11, fontweight='bold', color=NAVY); a.set_xlabel('Місяці', fontsize=10); a.set_xlim(0, 10); a.set_ylim(0, 105); a.legend(frameon=False, fontsize=10, loc='lower right' if i else 'upper left'); a.grid(alpha=.3); i == 0 and a.set_ylabel('%', fontsize=10)
    for s in ('top', 'right'): a.spines[s].set_visible(False)
f.save('pevnist')

# Mars Climate Orbiter
f = F(15.5, 7.4); f.a.remove(); f.texts = []; a = f.f.add_axes([.1, .2, .87, .76]); V = [226, 160, 110, 57]; bb = a.bar(range(4), V, .55, color=[BLUE, '#7FA6CC', '#7FA6CC', OR]); a.errorbar([1], [160], yerr=[10], color=INK, capsize=5, lw=1.3)
for i, s in enumerate(['226 км', '150–170 км', '110 км', '57 км']): a.text(i, V[i] + (15 if i == 1 else 5), s, ha='center', fontsize=11, fontweight='bold')
a.axhline(80, color='#B3261E', lw=1.8, ls='--'); a.text(3.45, 84, 'межа виживання 80 км', ha='right', fontsize=10, color='#B3261E'); a.set_xticks(range(4)); a.set_xticklabels(['Планова\nвисота', 'Оцінка за тиждень\nдо прибуття', 'Оцінка перед\nприбуттям', 'Реконструкція\nпісля втрати'], fontsize=10.5); a.set_ylabel('Найменша висота, км', fontsize=10.5); a.set_ylim(0, 255); a.set_xlim(-.5, 3.5)
for s in ('top', 'right'): a.spines[s].set_visible(False)
f.save('mco')

# Prozorro
f = F(16.5, 6.6); E = [('Травень 2014', 'Волонтери починають роботу', 'n'), ('Серпень 2014', 'Готовий задум системи', 'n'), ('Лютий 2015', 'Пілот: добровільні закупівлі нижче порогу', 'o'), ('Кінець 2015', 'Зміна закону', 'p'), ('1 квітня 2016', 'Обов\'язково: центральні органи, монополісти', 'g'), ('1 серпня 2016', 'Обов\'язково: усі публічні закупівлі', 'G')]
f.arrow((.2, 4.1), (16.4, 4.1), NAVY, 2.4)
for i, (d, t, c) in enumerate(E): x = 1.4 + i * 2.7; f.text(x, 4.7, d, 10, True, NAVY); f.a.add_patch(Circle((x, 4.1), .15, fc='white', ec=NAVY, lw=2, zorder=5)); f.line([x, x], [3.95, 3.3], GR, 1); f.box(x - 1.27, .9, 2.54, 2.4, t, c, 10, c == 'G')
for x0, x1, t in [(.15, 5.35, 'підготовка'), (5.55, 10.75, 'перевірка на практиці'), (10.95, 16.2, 'розгортання')]: f.line([x0, x1], [5.45, 5.45], OR, 2); f.text((x0 + x1) / 2, 5.85, t, 10.5, True, OR)
f.save('prozorro')

def ax(w, h, box): f = F(w, h); f.a.remove(); f.texts = []; a = f.f.add_axes(box); [a.spines[k].set_visible(False) for k in ('top', 'right')]; return f, a
# конус
f, a = ax(16, 8, [.115, .2, .865, .75]); X = np.arange(5); hi = [4, 2, 1.5, 1.25, 1.1]; lo = [.25, .5, .67, .8, .9]
a.fill_between(X, lo, hi, color='#DCE8F4'); a.plot(X, hi, '-o', color=BLUE, lw=2.2); a.plot(X, lo, '-o', color=BLUE, lw=2.2); a.axhline(1, color=OR, lw=1.4, ls='--'); a.set_yscale('log'); a.set_yticks([.25, .5, 1, 2, 4]); a.set_yticklabels(['0,25×', '0,5×', '1×', '2×', '4×']); a.minorticks_off(); a.set_ylim(.16, 5.4); a.set_xlim(-.15, 4.4)
a.set_xticks(X); a.set_xticklabels(['Перший\nзадум', 'Погоджена\nконцепція', 'Повні\nвимоги', 'Проєкт\nекранів', 'Детальний\nпроєкт'], fontsize=10.5); a.set_ylabel('Оцінка / факт', fontsize=10.5)
for x, h, l in zip(X[:3], hi, lo): a.annotate(str(h).replace('.', ','), (x, h), xytext=(8, 5), textcoords='offset points', fontsize=10); a.annotate(str(l).replace('.', ','), (x, l), xytext=(8, -13), textcoords='offset points', fontsize=10)
a.text(4.35, 1.04, 'факт', fontsize=10, color=OR, ha='right', va='bottom') if False else None; f.save('konus')
# ризик
f, a = ax(15.5, 7.4, [.11, .14, .86, .8]); X = np.arange(4); R = [960, 615, 295, 235]; V = [0, 180, 520, 1600]; b1 = a.bar(X - .2, R, .38, color=OR, label='Залишковий ризик'); b2 = a.bar(X + .2, V, .38, color=BLUE, label='Вкладено з початку'); a.bar_label(b1, fontsize=10, padding=2); a.bar_label(b2, fontsize=10, padding=2); a.set_xticks(X); a.set_xticklabels(['Початок', 'Після витка 1', 'Після витка 2', 'Після витка 3'], fontsize=10.5); a.set_ylabel('тис. грн', fontsize=10.5); a.legend(frameon=False, fontsize=10.5, loc='upper left'); a.set_ylim(0, 1800); f.save('ryzyk')
# радар
f = F(13.5, 9.6); cx, cy, R = 6.75, 4.6, 3.3; N = ['Критичність', 'Розмір', 'Мінливість\n(мала — далі від центра)', 'Брак досвідчених', 'Культура порядку']; A = [np.pi / 2 - i * 2 * np.pi / 5 for i in range(5)]; pt = lambda v, i: (cx + R * v / 5 * np.cos(A[i]), cy + R * v / 5 * np.sin(A[i]))
for k in range(1, 6): p = [pt(k, i) for i in range(5)]; f.line([q[0] for q in p + p[:1]], [q[1] for q in p + p[:1]], '#CBD3DA', .8)
for i in range(5): f.line([cx, pt(5, i)[0]], [cy, pt(5, i)[1]], '#CBD3DA', .8)
for v, c, t in [([5, 3, 4, 2, 5], OR, 'Інсулінова помпа'), ([1, 1, .8, 2, 1], GREEN, 'Стартап')]:
    p = [pt(x, i) for i, x in enumerate(v)]; f.a.add_patch(Polygon(p, closed=True, fc=c, alpha=.22, zorder=3)); f.a.add_patch(Polygon(p, closed=True, fc='none', ec=c, lw=2.2, zorder=4))
for i, (dx, dy, ha) in enumerate([(0, .35, 'center'), (.2, .1, 'left'), (.2, -.4, 'left'), (-.2, -.35, 'right'), (-.2, .1, 'right')]): x, y = pt(5, i); f.text(x + dx, y + dy, N[i], 10, True, ha=ha)
f.box(.2, 8.7, .6, .4, '', 'O', r=.04); f.text(1, 8.9, 'Інсулінова помпа', 10, ha='left'); f.box(.2, 8.1, .6, .4, '', 'G', r=.04); f.text(1, 8.3, 'Стартап', 10, ha='left'); f.save('radar')
# п'ять моделей
f = F(17, 9.4); X0, U = 3.0, 1.38; x = lambda m: X0 + m * U
rows = [('Каскадна', [(0, 2, 'Вимоги', 'b'), (2, 4, 'Проєкт', 'b'), (4, 6, 'Код', 'g'), (6, 8, 'Тести', 'o'), (8, 10, 'Запуск', 'n')], [10]), ('V-модель', [(0, 2, 'Вимоги', 'b'), (2, 4, 'Проєкт', 'b'), (4, 6, 'Код', 'g'), (6, 9, 'Чотири рівні тестів', 'o'), (9, 10, 'Пуск', 'n')], [10]), ('Інкрементна', [(0, 1, 'Арх.', 'b'), (1, 3, 'Інкремент 1', 'g'), (3, 6, 'Інкремент 2', 'g'), (6, 9, 'Інкремент 3', 'g')], [3, 6, 9]), ('Спіральна', [(0, 1.5, 'Виток 1', 'o'), (1.5, 4, 'Виток 2', 'o'), (4, 9, 'Виток 3: розробка, пілот', 'g')], [9]), ('Гнучка', [(i, i + 1, f'C{i+1}', 'g') for i in range(10)], [3, 4, 5, 6, 7, 8, 9, 10])]
for m in range(11): f.line([x(m)] * 2, [.95, 8.6], '#D5DBE0', .7, z=1); f.text(x(m), .65, str(m), 9.5, color=GR)
for i, (n, bs, rel) in enumerate(rows):
    y = 7.2 - i * 1.5; f.text(.15, y + .4, n, 10.5, True, ha='left')
    for a, b, t, c in bs: f.box(x(a) + .03, y, (b - a) * U - .06, .8, t, c, 10, r=.05, pad=.04)
    for m in rel: f.poly([(x(m) - .16, y + 1.12), (x(m) + .16, y + 1.12), (x(m), y + .85)], 'N')
f.line([x(6.5)] * 2, [.95, 8.75], OR, 2, True, z=1.5); f.text(x(6.5), 9.05, 'запит на бонуси', 10, True, OR); f.poly([(.3, .32), (.62, .32), (.46, .05)], 'N'); f.text(.8, .2, 'користувачі отримали версію', 9.5, ha='left'); f.text(16.8, .2, 'місяці', 9.5, color=GR, ha='right'); f.save('pyat')
for b in L.BAD: print('!', b)
