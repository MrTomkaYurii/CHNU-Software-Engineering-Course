# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', '..', '_збірка'))
import figlib as L; from figlib import *; L.OUT = os.path.join(H, '..', '..', 'рисунки')
def ax(f, r):
    f.a.remove(); a = f.f.add_axes(r); f.texts = []
    for k in ('top', 'right'): a.spines[k].set_visible(False)
    return a
def ring(f, x, y, rr, col, lw=2): f.a.add_patch(Circle((x, y), rr, fill=False, ec=col, lw=lw, zorder=3))

# горизонт
f = F(15, 7.6); a = ax(f, [.13, .2, .84, .74]); x = np.linspace(0, 12, 200); y = 95 * np.exp(-x / 4.5) + 5
a.axvspan(0, 1.5, color=LG); a.axvspan(1.5, 4, color=LB); a.axvspan(4, 12, color=LGR); a.plot(x, y, color=NAVY, lw=2.6)
for X, t in ((.75, 'задачі\nна день'), (2.75, 'перелік\nфункцій'), (8, 'лише цілі')): a.text(X, 10, t, ha='center', fontsize=10, fontweight='bold', color=NAVY)
a.annotate('горизонт\nпередбачуваності', (4, 95 * np.exp(-4 / 4.5) + 5), (6, 76), fontsize=10.5, color=OR, fontweight='bold', arrowprops=dict(arrowstyle='-|>', color=OR, lw=1.6))
a.set_xlim(0, 12); a.set_ylim(0, 104); a.set_xlabel('Відстань у майбутнє, місяців', fontsize=10.5); a.set_ylabel('Точність плану, %', fontsize=10.5); f.save('horyzont')

# шкала
f = F(17, 9.4); f.arrow((.2, 4.7), (16.9, 4.7), NAVY, 2.5)
ev = [('1986', 'Стаття Такеучі й Нонаки', 'o'), ('1990', 'Книжка про ощадливе виробництво', 'o'), ('1994', 'Консорціум DSDM', 'b'), ('1995', 'Scrum на OOPSLA', 'b'), ('1997', 'FDD у Сінгапурі, C3 запущено', 'b'), ('1999', 'Книжка про XP', 'b'), ('2001', 'Маніфест гнучкої розробки', 'g'), ('2009', 'DevOpsDays у Генті', 'p'), ('2010', 'Книжка «Kanban», перший Scrum Guide', 'p'), ('2020', 'Чинний Scrum Guide', 'g')]
for i, (y, t, c) in enumerate(ev):
    x = 1.6 + i * 1.53; up = i % 2 == 0; f.a.add_patch(Circle((x, 4.7), .14, fc='white', ec=NAVY, lw=2, zorder=5)); b = 6.1 if up else 1.1
    f.line([x, x], [4.84 if up else 4.56, b if up else b + 2.2], GR, 1); X = min(max(x - 1.45, .1), 14); f.box(X, b, 2.9, 2.2, t, c, 10); f.text(x, 4.2 if up else 5.2, y, 10, True, NAVY)
f.save('shkala')

# прогрес
f = F(16, 7.4)
for k in (0, 1):
    a = f.f.add_axes([.075 + k * .5, .2, .41, .66]); t = np.linspace(0, 10, 101)
    for q in ('top', 'right'): a.spines[q].set_visible(False)
    if k == 0: v = np.where(t < 9.5, 0, 100); r = np.where(t < 7, 100 - t * 2, np.maximum(86 - (t - 7) * 28, 0))
    else: v = np.floor(t) * 10.; r = 100 * np.exp(-t / 3)
    a.plot(t, v, color=GREEN, lw=2.6); a.plot(t, r, color=OR, lw=2.2, ls='--'); a.set_xlim(0, 10.2); a.set_ylim(0, 108); a.set_xticks([]); a.set_yticks([0, 50, 100])
    a.set_title(['Каскад', 'Короткі ітерації'][k], fontsize=11.5, fontweight='bold'); a.set_xlabel('час проєкту →', fontsize=10)
    a.text(*[(1, 8), (6.0, 82)][k], 'у руках користувача', color=GREEN, fontsize=10, ha=['left', 'right'][k]); a.text(*[(1, 84), (6.3, 30)][k], 'невідоме', color=OR, fontsize=10, va='top')
    if k == 0: a.set_ylabel('%', fontsize=10)
f.a.remove(); f.texts = []; f.save('progres')

# емпіризм
f = F(14, 7); P = [(7, 5.4, 'Прозорість', 'стан видно всім', 'b'), (11.1, 1.6, 'Інспекція', 'звіряємо з ціллю', 'o'), (2.9, 1.6, 'Адаптація', 'змінюємо продукт і процес', 'g')]
for x, y, t, d, c in P: f.box(x - 2.4, y - .9, 4.8, 1.9, '', c); f.text(x, y + .42, t, 12, True); f.text(x, y - .3, d, 9.5)
f.arrow((9.4, 5.2), (11.1, 2.6), NAVY, 2, rad=-.25); f.arrow((8.7, 1.5), (5.3, 1.5), NAVY, 2); f.arrow((2.9, 2.6), (4.6, 5.2), NAVY, 2, rad=-.25); f.text(7, 3.3, 'кожен спринт\nі щодня', 10.5, True, NAVY); f.save('empiryka')

# трикутник
f = F(15, 7.2)
for k, (t, up, lo, c) in enumerate([('Передбачувальний підхід', 'Обсяг: фіксований', 'Строк і вартість: оцінюють', 'o'), ('Гнучкий підхід', 'Обсяг: змінюється', 'Строк і вартість: фіксовані', 'g')]):
    x = 3.8 + k * 7.5; f.text(x, 6.85, t, 11.5, True, NAVY)
    if k == 0: f.poly([(x, 5.6), (x - 2.3, 1.7), (x + 2.3, 1.7)], c, 'Якість\nпід тиском', 10, at=(x, 2.7))
    else: f.poly([(x, 1.7), (x - 2.3, 5.6), (x + 2.3, 5.6)], c, 'Якість\nне обговорюють', 10, at=(x, 4.6))
    f.text(x, 6.1 if k == 0 else 1.15, up, 10.5, True, OR if k == 0 else GREEN); f.text(x, 1.15 if k == 0 else 6.1, lo, 10.5)
f.line([7.5, 7.5], [.6, 6.9], GR, .8, True); f.text(3.8, .5, 'помилка в оцінці → пізніше й дорожче', 9.5, color=GR); f.text(11.3, .5, 'помилка в оцінці → менше функцій', 9.5, color=GR); f.save('trykutnyk')

# команда
f = F(15.5, 8); f.box(4.3, .5, 7.1, 6.7, '', 'w', lw=2); f.text(7.85, 6.75, 'Scrum-команда, до 10 осіб', 11.5, True, NAVY)
f.box(4.7, 4.6, 3, 1.5, 'Власник продукту', 'O', 11, True); f.box(8.1, 4.6, 3, 1.5, 'Scrum-майстер', 'P', 11, True); f.box(4.7, 1, 6.4, 2.6, '', 'b'); f.text(7.9, 3.2, 'Розробники', 11.5, True)
for i, t in enumerate(['програмісти', 'тестувальник', 'експлуатація']): f.box(4.88 + i * 2.05, 1.4, 1.9, 1.1, t, 'w', 8, pad=.0)
f.arrow((6.2, 4.6), (6.2, 3.6), OR, 1.6); f.text(6.95, 4.1, 'порядок', 9, color=OR); f.arrow((9.6, 4.6), (9.6, 3.6), PU, 1.6); f.text(10.4, 4.1, 'допомога', 9, color=PU)
f.box(.2, 3.9, 3, 2.9, 'Зацікавлені сторони:\nвласник мережі, магазини, бухгалтерія', 'n', 9.5); f.arrow((3.2, 5.35), (4.7, 5.35), INK, 1.6, style='<|-|>'); f.text(1.7, 3.2, 'впливають через\nвласника продукту', 9, color=GR)
f.box(12.3, 3.9, 3, 2.9, 'Організація:\nбюджет, найм, інші команди', 'n', 9.5); f.arrow((12.3, 5.35), (11.1, 5.35), PU, 1.6, style='<|-|>'); f.text(13.8, 3.2, 'перешкоди веде\nScrum-майстер', 9, color=GR); f.save('komanda')

# артефакти
f = F(16, 8); R = [('Беклог продукту', 'Ціль продукту', 'Куди йдемо?', 'місяці', 'b'), ('Беклог спринту', 'Ціль спринту', 'Навіщо цей крок?', '1–4 тижні', 'g'), ('Інкремент', 'Критерії готовності', 'Чи крок справжній?', 'щодня', 'o')]
for x, t in ((2.6, 'Артефакт'), (8.1, 'Зобов\'язання'), (13.2, 'Питання')): f.text(x, 7.6, t, 11, True, NAVY)
for i, (a1, b, q, h, c) in enumerate(R):
    y = 5.4 - i * 2.5; f.box(.3, y, 4.6, 1.6, a1, c, 12, True); f.box(5.9, y, 4.4, 1.6, b, c.upper(), 12, True); f.arrow((4.9, y + .8), (5.9, y + .8), INK, 1.6); f.text(13.2, y + 1.05, q, 11, True); f.text(13.2, y + .45, 'горизонт: ' + h, 9.5, color=GR)
    if i < 2: f.arrow((2.6, y), (2.6, y - .9), INK, 1.4); f.arrow((8.1, y), (8.1, y - .9), INK, 1.4)
f.save('artefakty')

# календар
f = F(17, 6.4); D = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт']; w = 1.62
for i in range(10):
    x = .4 + i * w; f.box(x, .9, w - .1, 4.2, '', 'n' if i % 2 else 'w', lw=.7, r=.05); f.text(x + w / 2 - .05, 5.45, f'{D[i % 5]}, {i + 1}', 10, True, NAVY)
    if i: f.box(x + .1, 4.35, w - .3, .6, 'щоденна', 'b', 8, r=.05, pad=.0)
f.box(.5, 2.9, w - .3, 2.05, 'Плану-\nвання\n4 год', 'O', 9, True, r=.05, pad=.02)
f.box(.4 + 5 * w + .1, 2.6, w - .3, 1.5, 'Уточ-\nнення\nбеклогу', 'P', 8.5, True, r=.05, pad=.02)
f.box(.4 + 9 * w + .1, 2.75, w - .3, 1.45, 'Огляд\n2 год', 'G', 9, True, r=.05, pad=.02); f.box(.4 + 9 * w + .1, 1.05, w - .3, 1.55, 'Ретро-\nспектива\n1,5 год', 'N', 8, True, r=.05, pad=.0)
f.arrow((2.1, 1.7), (14.8, 1.7), GREEN, 3); f.text(8.4, 2.1, 'робота над ціллю спринту: інкремент росте щодня', 10.5, True, GREEN, bg='white'); f.text(8.5, .4, 'наступний спринт починається в понеділок одразу після цього', 10, color=GR); f.save('kalendar')

# згоряння: чотири форми
f = F(16.5, 9.4); f.a.remove(); f.texts = []; d = np.arange(11); I = 20 - 2 * d
S = [('А. Здорова', [20, 19, 17, 15, 13, 11, 8, 6, 4, 2, 0], GREEN), ('Б. Обрив наприкінці', [20, 20, 20, 19, 19, 18, 18, 17, 16, 9, 0], OR), ('В. Зростання посередині', [20, 18, 15, 13, 17, 19, 16, 13, 9, 6, 3], OR), ('Г. Недосягнутий нуль', [20, 19, 18, 16, 15, 14, 12, 11, 10, 8, 7], OR)]
for i, (t, v, c) in enumerate(S):
    a = f.f.add_axes([.07 + (i % 2) * .49, .6 - (i // 2) * .485, .42, .32]); a.plot(d, I, color=GR, ls='--', lw=1.4); a.plot(d, v, color=c, lw=2.5, marker='o', ms=3.5); a.set_title(t, fontsize=11, fontweight='bold')
    for q in ('top', 'right'): a.spines[q].set_visible(False)
    a.set_xlim(0, 10.3); a.set_ylim(0, 22); a.set_xticks(range(0, 11, 2)); a.set_yticks([0, 10, 20]); a.tick_params(labelsize=9)
    if i > 1: a.set_xlabel('день спринту', fontsize=9.5)
    if i % 2 == 0: a.set_ylabel('балів', fontsize=9.5)
f.save('burnforms')

# накопичення
f = F(15, 7.4); a = ax(f, [.11, .17, .86, .78]); s = np.arange(8); sc = [130, 130, 130, 130, 160, 160, 160, 160]; dn = [0, 18, 40, 60, 85, 105]
a.step(s, sc, where='post', color=OR, lw=2.4); a.plot(range(6), dn, color=GREEN, lw=2.6, marker='o', ms=5); a.plot([5, 7.62], [105, 160], color=GREEN, lw=1.8, ls=':')
a.plot([0, 6.2], [0, 130], color=GR, lw=1.1, ls='--'); a.plot([7.62, 7.62], [0, 160], color=GR, lw=.9, ls=':'); a.plot([6.2, 6.2], [0, 130], color=GR, lw=.9, ls=':')
a.text(.1, 135, 'загальний обсяг', color=OR, fontsize=10.5, fontweight='bold'); a.text(2.2, 26, 'завершено', color=GREEN, fontsize=10.5, fontweight='bold'); a.annotate('додано знижки\nй повернення:\n+30 балів', (4, 146), (2.1, 158), fontsize=9.5, va='center', arrowprops=dict(arrowstyle='-|>', color=INK))
a.text(6.12, 8, 'було: 6,2', rotation=90, ha='right', fontsize=9.5, color=GR); a.text(7.55, 8, 'стало: 7,6', rotation=90, ha='right', fontsize=9.5, color=GR)
a.set_xlim(0, 8.2); a.set_ylim(0, 182); a.set_xlabel('Спринт', fontsize=10.5); a.set_ylabel('Бали', fontsize=10.5); a.set_xticks(range(9)); f.save('burnup')

# карта потоку
f = F(17, 7); K = [('Опис', '2 год'), ('Розробка', '16 год'), ('Перевірка', '4 год'), ('Випуск', '2 год')]; W = ['10 днів\nу беклозі', '3 дні', '5 днів', '7 днів']
f.box(.1, 4, 1.6, 1.5, 'Запит', 'n', 10, True, pad=.03); x = 1.7
for i, (n, t) in enumerate(K):
    f.arrow((x, 4.75), (x + 1.45, 4.75), OR, 1.8); f.poly([(x + .72, 6.4), (x + .32, 5.7), (x + 1.12, 5.7)], 'o', 'I', 9, at=(x + .72, 5.93)); f.text(x + .72, 4.15, W[i], 9, color=OR)
    f.box(x + 1.45, 4, 2.05, 1.5, '', 'b'); f.text(x + 2.47, 5.0, n, 10.5, True); f.text(x + 2.47, 4.4, t, 10); x += 3.5
f.box(15.75, 4, 1.15, 1.5, 'Клієнт', 'n', 9, True, pad=.0)
y0, y1 = 1.6, 2.8; X = 1.7; pts = []
for i in range(4): pts += [(X, y1), (X + 1.45, y1), (X + 1.45, y0), (X + 3.5, y0)]; f.text(X + .72, y1 + .3, ['10 дн', '3 дн', '5 дн', '7 дн'][i], 9.5, True, OR); f.text(X + 2.47, y0 - .3, K[i][1], 9.5, True, BLUE); X += 3.5
f.line([p[0] for p in pts], [p[1] for p in pts], NAVY, 1.8); f.text(8.6, .45, 'очікування 25 днів, робота 24 години (3 дні), ефективність потоку близько 11 %', 11, True, NAVY); f.text(.85, 6.05, 'I — черга', 9, color=OR); f.save('potik')

# штовхання/витягування
f = F(16, 7.4)
for k, t in enumerate(['Штовхання: черга росте', 'Витягування: повільний крок задає темп']):
    y = 4.2 - k * 3.9; f.text(8, y + 2.85, t, 11.5, True, OR if k == 0 else GREEN)
    f.box(.4, y, 3.6, 1.9, 'Розробка\n5 на тиждень', 'b', 10.5); f.box(12, y, 3.6, 1.9, 'Перевірка\n3 на тиждень', 'b', 10.5)
    n = 11 if k == 0 else 3
    for i in range(n): f.box(4.95 + (i % 6) * .95, y + 1.0 - (i // 6) * .85 if k == 0 else y + .55, .8, .7, '', 'O' if k == 0 else 'G', r=.05)
    if k == 1:
        for i in (3,): f.box(4.95 + i * .95, y + .55, .8, .7, '', 'w', r=.05, dash=True)
        f.text(9.35, y + 1.55, 'межа: 4', 9.5, True, GREEN); f.arrow((8.75, y + .1), (4.2, y + .1), GREEN, 1.6, True); f.text(7.3, y - .15, 'звільнилося місце: можна починати', 9, color=GREEN, bg='white')
    f.arrow((4.0, y + .9), (4.8, y + .9), INK, 1.6); f.arrow((10.9, y + .9), (12, y + .9), INK, 1.6)
f.save('pushpull')

# дошка кейсу
def board(f, x, y, w, h, cols, hh=1.0, fs=9):
    X = x
    for n, frac, items, c in cols:
        ww = w * frac; f.box(X, y, ww - .08, h, '', 'w', lw=.8, r=.03); f.box(X, y + h - hh, ww - .08, hh, n, c, fs, True, r=.03, pad=.02)
        for j, (t, cc) in enumerate(items): f.box(X + .12, y + h - hh - .75 * (j + 1) - .08, ww - .32, .65, t, cc, fs - .5, r=.05, pad=.0)
        X += ww
f = F(17, 6.1); board(f, .1, 1.2, 16.9, 4.7, [('Беклог', .13, [('Знижки', 'n'), ('Звіт', 'n'), ('Історія', 'n')], 'n'), ('Відібрано\nмежа 3', .13, [('Доставка', 'b'), ('Статуси', 'b')], 'n'), ('Розробка\n', .15, [('Ціни', 'b'), ('Оплата !', 'O')], 'n'), ('Готово до\nперевірки', .15, [('Кошик', 'b'), ('Пошук', 'b')], 'n'), ('Перевірка\nмежа 2', .15, [('Код видачі', 'b')], 'n'), ('До випуску\nмежа 3', .15, [('Каталог', 'g')], 'n'), ('Випущено', .14, [('Вхід', 'g'), ('Фото', 'g')], 'n')])
a0 = .1 + 16.9 * .26; f.line([a0, a0 + 16.9 * .30 - .1], [1.02, 1.02], GREEN, 2); f.text(a0 + 2.5, .65, 'спільна межа 4: повна', 10, True, GREEN)
f.text(a0 + 1.23, 2.55, 'блоковано:\nчекаємо\nна банк', 9, True, OR); f.text(13.2, .65, 'розробник допомагає перевіряти', 9.5, color=GR); f.save('doshka')

# розподіл
f = F(14.5, 7); a = ax(f, [.1, .18, .87, .77]); v = [3, 6, 10, 12, 8, 6, 4, 3, 2, 2, 1, 1, 1, 0, 1]; ds = np.arange(1, 16); a.bar(ds, v, color=[LB if q <= 4 else '#B9D2EA' if q <= 8 else LO for q in ds], ec=BLUE, lw=.8)
a.axvline(4.5, color=GREEN, lw=2, ls='--'); a.axvline(8.5, color=OR, lw=2, ls='--'); a.text(4.65, 12.6, '50 %: до 4 днів', color=GREEN, fontsize=10.5, fontweight='bold'); a.text(8.65, 10.4, '85 %: до 8 днів', color=OR, fontsize=10.5, fontweight='bold')
a.set_ylim(0, 13.8); a.set_xticks(ds); a.set_xlabel('Час циклу, робочих днів', fontsize=10.5); a.set_ylabel('Елементів', fontsize=10.5); f.save('rozpodil'); assert sum(v) == 60, sum(v); print('≤4:', sum(v[:4]) / 60, '≤8:', sum(v[:8]) / 60)

# CFD
def cfd(name, st, lab, w, h, note):
    f = F(w, h); a = ax(f, [.09, .16, .67, .79]); t = np.arange(21); cols = ['#7FC29B', '#9CBFE0', '#F3C7A9', '#C9B8E0']; prev = np.zeros(21)
    for s, c, l in zip(st, cols, lab): a.fill_between(t, prev, s, color=c, lw=0); a.plot(t, s, color='white', lw=1); a.text(20.3, (s[-1] + prev[-1]) / 2, l, fontsize=9.5, va='center'); prev = s
    a.set_xlim(0, 20); a.set_ylim(0, max(st[-1]) * 1.05); a.set_xlabel('Робочий день', fontsize=10.5); a.set_ylabel('Елементів, усього', fontsize=10.5); a.set_xticks(range(0, 21, 5)); note(a); f.save(name)
t = np.arange(21)
def n1(a):
    a.annotate('', (12, 24), (12, 36), arrowprops=dict(arrowstyle='<|-|>', color=NAVY, lw=2)); a.text(11.6, 40, 'незавершена\nробота = 12', fontsize=10, fontweight='bold', color=NAVY, ha='right')
    a.annotate('', (12, 24.2), (6, 24.2), arrowprops=dict(arrowstyle='<|-|>', color=OR, lw=2)); a.text(5.7, 26.1, 'час = 6 днів', fontsize=10, fontweight='bold', color=OR, ha='right')
    a.text(12.8, 10, 'нахил = 2 елементи\nна день', fontsize=10, fontweight='bold', color=GREEN)
cfd('cfd', [2. * t, 2. * t + 3, 2. * t + 7, 2. * t + 12], ['завершено', 'перевірка', 'готово до перевірки', 'розробка'], 16, 8, n1)
br = np.where(t > 10, (t - 10) * 1., 0); dn = 2. * t - br
def n2(a): a.annotate('смуга росте', (17, 33.2), (3.2, 44), fontsize=10.5, fontweight='bold', color=OR, arrowprops=dict(arrowstyle='-|>', color=OR, lw=1.6)); a.axvline(10, color=GR, lw=1, ls='--'); a.text(9.8, 1.5, 'захворів\nтестувальник', fontsize=9.5, ha='right', color=INK)
cfd('cfdvuz', [dn, dn + 3, 2. * t + 5, 2. * t + 12], ['завершено', 'перевірка', 'готово до перевірки', 'розробка'], 15, 7.4, n2)

# кола XP
f = F(15.5, 11.4); cx, cy = 7.75, 5.7
for rr, c, e in ((5.5, LB, BLUE), (3.65, LG, GREEN), (1.95, LO, OR)): f.a.add_patch(Circle((cx, cy), rr, fc=c, ec=e, lw=1.8, zorder=1))
for ang, t in ((90, 'Гра в планування'), (0, 'Малі\nвипуски'), (180, 'Замовник\nпоруч'), (270, 'Приймальні тести')): f.text(cx + 4.6 * np.cos(np.radians(ang)), cy + 4.55 * np.sin(np.radians(ang)), t, 9.5, True, BLUE)
for ang, t in ((90, 'Спільне володіння'), (18, 'Стандарт\nкоду'), (-48, 'Сталий\nтемп'), (228, 'Метафора'), (165, 'Безпе-\nрервна\nінтеграція')): f.text(cx + 2.8 * np.cos(np.radians(ang)), cy + 2.75 * np.sin(np.radians(ang)), t, 8.5, True, GREEN)
for y, t in ((6.75, 'Парна робота'), (5.95, 'Тест перед кодом'), (5.2, 'Простий дизайн'), (4.5, 'Рефакторинг')): f.text(cx, y, t, 9.5, True, OR)
f.text(1.5, 10.9, 'замовник', 11, True, BLUE); f.line([2.4, 3.9], [10.75, 9.6], BLUE, 1); f.text(14, 10.9, 'команда', 11, True, GREEN); f.line([13.2, 9.9], [10.75, 8.65], GREEN, 1); f.text(12.3, .4, 'код', 11, True, OR); f.line([11.8, 8.3], [.5, 3.83], OR, 1); f.save('kolaxp')

# TDD
f = F(13.5, 7.4); f.box(4.55, 5.2, 4.4, 1.8, '', 'O'); f.text(6.75, 6.45, 'Червоний', 12, True, 'white'); f.text(6.75, 5.75, 'пишемо тест, він падає', 9.5, color='white')
f.box(8.9, .9, 4.4, 1.8, '', 'G'); f.text(11.1, 2.15, 'Зелений', 12, True, 'white'); f.text(11.1, 1.45, 'найпростіший код', 9.5, color='white'); f.box(.2, .9, 4.4, 1.8, '', 'B'); f.text(2.4, 2.15, 'Рефакторинг', 12, True, 'white'); f.text(2.4, 1.45, 'поліпшуємо структуру', 9.5, color='white')
f.arrow((8.95, 6), (11.1, 2.7), INK, 2, rad=-.3); f.arrow((8.9, 1.8), (4.6, 1.8), INK, 2); f.arrow((2.4, 2.7), (4.55, 6), INK, 2, rad=-.3); f.text(6.75, 3.7, 'один оберт:\nкілька хвилин', 10.5, True, NAVY); f.text(6.75, .45, 'після кожного кроку запускають усі тести', 9.5, color=GR); f.save('tdd')

# FDD
f = F(16.5, 6); T = ['Розробити\nзагальну\nмодель', 'Скласти\nперелік\nфункцій', 'Планувати за\nфункціями', 'Проєктувати\nза функцією', 'Будувати за\nфункцією']; R = ['об\'єктна модель', 'список функцій', 'план, власники', 'пакет проєкту', 'готова функція']
for i, t in enumerate(T):
    x = .2 + i * 3.28; f.box(x, 2.5, 2.8, 1.9, t, 'b' if i < 3 else 'g', 10, True, pad=.05); f.text(x + 1.4, 1.95, R[i], 9.5, color=GR)
    if i < 4: f.arrow((x + 2.8, 3.45), (x + 3.28, 3.45), INK, 1.8)
f.path([(14.7, 4.4), (14.7, 5.2), (11.4, 5.2), (11.4, 4.4)], GREEN, 1.8); f.text(13.05, 5.55, 'повторюють до 2 тижнів', 10, True, GREEN); f.line([.2, 9.55], [1.4, 1.4], BLUE, 2); f.text(4.9, .95, 'один раз на початку, кілька тижнів', 10, True, BLUE); f.line([10.05, 16.1], [1.4, 1.4], GREEN, 2); f.text(13.1, .95, 'для кожної групи функцій', 10, True, GREEN); f.save('fdd')

# ASD
f = F(14, 5.2); N = [('Спекулювати', 'план як припущення', 'b'), ('Співпрацювати', 'паралельна розробка', 'g'), ('Навчатися', 'перегляд якості', 'o')]
for i, (t, d, c) in enumerate(N):
    x = .2 + i * 4.75; f.box(x, 1.9, 4.1, 1.8, '', c); f.text(x + 2.05, 3.15, t, 12, True); f.text(x + 2.05, 2.45, d, 9.5)
    if i < 2: f.arrow((x + 4.1, 2.8), (x + 4.75, 2.8), INK, 2)
f.path([(11.75, 1.9), (11.75, .9), (2.25, .9), (2.25, 1.9)], OR, 1.8); f.text(7, .45, 'що ми зрозуміли хибно?', 10.5, True, OR); f.text(7, 4.6, 'цикл сталої тривалості', 10.5, True, NAVY); f.save('asd')

# LeSS / SAFe
f = F(17, 9.4); f.box(.1, .2, 7.7, 9, '', 'n', lw=.8); f.box(8.2, .2, 8.7, 9, '', 'n', lw=.8); f.text(3.95, 8.75, 'LeSS: 2–8 команд', 12, True, GREEN); f.text(12.55, 8.75, 'SAFe: від 50 осіб', 12, True, BLUE)
f.box(1.2, 6.9, 5.5, 1.2, 'Один власник, один беклог', 'G', 10.5, True)
for i in range(4): f.box(.45 + i * 1.8, 4.1, 1.6, 1.3, f'Команда\n{i + 1}', 'g', 9.5, pad=.02); f.arrow((3.95, 6.9), (1.25 + i * 1.8, 5.4), GREEN, 1.2); f.arrow((1.25 + i * 1.8, 4.1), (3.95, 2.8), GREEN, 1.2)
f.box(1.2, 1.6, 5.5, 1.2, 'Один інкремент кожен спринт', 'G', 10.5, True); f.text(3.95, .85, 'рівнів керування майже не додано', 9.5, color=GR)
f.box(8.6, 6.9, 7.9, 1.2, 'Портфель: стратегія й бюджети', 'B', 10.5, True); f.box(8.6, 5.1, 7.9, 1.2, 'Поїзд (ART), 50–125 осіб: PI Planning', 'B', 10, True)
for i in range(5): f.box(8.6 + i * 1.6, 3.1, 1.5, 1.3, f'Команда\n{i + 1}', 'b', 9, pad=.0); f.arrow((9.35 + i * 1.6, 5.1), (9.35 + i * 1.6, 4.4), BLUE, 1.2)
f.arrow((12.55, 6.9), (12.55, 6.3), BLUE, 1.6); f.box(8.6, 1.6, 7.9, 1.0, 'Спільна поставка за розкладом, 8–12 тижнів', 'b', 9.5); f.text(12.55, .85, 'кожен рівень має свої ролі та події', 9.5, color=GR)
for i in range(5): f.arrow((9.35 + i * 1.6, 3.1), (9.35 + i * 1.6, 2.6), BLUE, 1.2)
f.save('lesssafe')

# Lean Startup
f = F(12.5, 8.4); P = [(6.25, 6.9, 'Створити', 'O'), (10.2, 2, 'Виміряти', 'B'), (2.3, 2, 'Навчитися', 'G')]; Q = [(11.35, 5.4, 'продукт'), (6.25, 1.0, 'дані'), (2.1, 5, 'ідеї')]
for x, y, t, c in P: f.box(x - 1.9, y - .75, 3.8, 1.5, t, c, 12.5, True)
for x, y, t in Q: f.text(x, y, t, 11, True, NAVY)
f.arrow((8.15, 6.9), (10.2, 2.75), INK, 2.2, rad=-.3); f.arrow((8.3, 2), (4.2, 2), INK, 2.2); f.arrow((2.3, 2.75), (4.35, 6.9), INK, 2.2, rad=-.3); f.text(6.25, 4.3, 'мінімізувати час\nодного оберту', 11, True, OR); f.text(6.25, .35, 'планують у зворотний бік: що дізнатися → що виміряти → що створити', 9, color=GR); f.save('leanst')

# петля DevOps
f = F(15, 7); f.a.remove(); f.texts = []; f.a = f.f.add_axes([0, 0, 1, 1]); f.a.set_xlim(0, 15); f.a.set_ylim(0, 7); f.a.axis('off')
th = np.linspace(0, 2 * np.pi, 400); X = 7.5 + 5.2 * np.sin(th); Y = 3.5 + 3.4 * np.sin(th) * np.cos(th) * 1.35
m = np.sin(th) < 0; f.a.plot(np.where(m, X, np.nan), Y, color=BLUE, lw=13, alpha=.35, solid_capstyle='butt'); f.a.plot(np.where(~m, X, np.nan), Y, color=GREEN, lw=13, alpha=.35, solid_capstyle='butt')
for x, y, t, c in [(5.0, 5.75, 'планувати', BLUE), (2.3, 3.5, 'писати', BLUE), (5.0, 1.2, 'складати', BLUE), (7.5, 3.5, 'тестувати', NAVY), (10.0, 5.75, 'випускати', GREEN), (12.7, 3.5, 'розгортати', GREEN), (10.0, 1.2, 'спостерігати', GREEN)]: f.text(x, y, t, 10.5, True, c, bg='white')
f.text(4.8, 3.5, 'Розробка', 10.5, True, BLUE); f.text(9.85, 3.5, 'Експлуатація', 9.5, True, GREEN); f.arrow((8.6, .4), (6.4, .4), OR, 2); f.text(7.5, .8, 'зворотний зв\'язок', 9.5, True, OR); f.arrow((6.4, 6.6), (8.6, 6.6), NAVY, 2); f.text(7.5, 6.2, 'потік', 9.5, True, NAVY); f.save('petlya')

# п'ять чинників
f = F(12.5, 10.4); cx, cy, R0 = 6.25, 5.1, 3.5; N = [('Динамізм,\nзмін на місяць', ['50 %', '30', '10', '5', '1']), ('Культура\nсвободи', ['90 %', '70', '50', '30', '10']), ('Розмір, осіб', ['3', '10', '30', '100', '300']), ('Критичність', ['зручність', 'гроші', 'великі\nгроші', 'життя', 'багато\nжиттів']), ('Досвідчених\nлюдей', ['35 %', '30', '25', '20', '15'])]
val = [1.4, 2, 1.7, 2.6, 2.2]; an = [np.pi / 2 - i * 2 * np.pi / 5 for i in range(5)]
for k in range(1, 6): f.a.add_patch(Polygon([(cx + R0 * k / 5 * np.cos(q), cy + R0 * k / 5 * np.sin(q)) for q in an], fill=False, ec='#C9D3DC', lw=.9, zorder=1))
for q, (t, s) in zip(an, N):
    f.line([cx, cx + R0 * np.cos(q)], [cy, cy + R0 * np.sin(q)], '#AEB9C4', 1, z=1); f.text(cx + 4.75 * np.cos(q), cy + 4.25 * np.sin(q), t, 10, True, NAVY)
f.a.add_patch(Polygon([(cx + R0 * v / 5 * np.cos(q), cy + R0 * v / 5 * np.sin(q)) for v, q in zip(val, an)], fc=GREEN, alpha=.35, ec=GREEN, lw=2.4, zorder=3)); f.text(cx, cy, 'гнучкий', 9.5, True, GREEN); f.text(cx, .4, 'ближче до краю: передбачувальний підхід', 10, color=OR); f.save('zirka')

# дерево вибору
f = F(17, 10); f.diamond(3.4, 8.6, 6.4, 2.4, 'Відомо, що продукт потрібен?'); f.box(8.6, 7.9, 4.2, 1.4, 'Lean Startup, дослідження', 'p', 10.5, True); f.arrow((6.6, 8.6), (8.6, 8.6)); f.text(7.5, 8.9, 'ні', 10, True)
f.arrow((3.4, 7.4), (3.4, 6.7)); f.text(3.8, 7.05, 'так', 10, True); f.diamond(3.4, 5.5, 6.4, 2.4, 'Робота надходить безперервно?'); f.box(8.6, 4.8, 4.2, 1.4, 'Kanban', 'p', 11, True); f.arrow((6.6, 5.5), (8.6, 5.5)); f.text(7.5, 5.8, 'так', 10, True)
f.arrow((3.4, 4.3), (3.4, 3.6)); f.text(3.8, 3.95, 'ні', 10, True); f.diamond(3.4, 2.4, 6.4, 2.4, 'Понад дві команди?'); f.arrow((6.6, 2.4), (8.6, 2.4)); f.text(7.5, 2.7, 'так', 10, True); f.box(8.6, 1.7, 4.2, 1.4, 'LeSS, Nexus, SAFe, FDD', 'p', 10.5, True)
f.path([(3.4, 1.2), (3.4, .7), (8.6, .7)]); f.text(5.9, .95, 'ні', 10, True); f.box(8.6, .1, 4.2, 1.2, 'Scrum і практики XP', 'G', 10.5, True)
f.box(13.3, .1, 3.6, 9.2, '', 'o', dash=True); f.text(15.1, 7.9, 'У кожному\nвипадку', 10.5, True, OR); f.text(15.1, 5.2, 'Помилка\nзагрожує життю?\n\nДодати:\nспецифікацію,\nпростежуваність,\nнезалежну\nперевірку', 10); f.text(15.1, 1.7, 'Дата фіксована?\nВпорядкувати обсяг\nза MoSCoW', 9.5); f.save('derevo')

# три дні
f = F(17, 6.6); DD = [('День 1', [[('В', 'b'), ('Г', 'b'), ('Д', 'b')], [('А', 'b'), ('Б', 'b')], []]), ('День 5', [[('Д', 'b')], [('В', 'b'), ('Г !', 'O')], [('А', 'g'), ('Б', 'g')]]), ('День 10', [[], [], [('А, Б', 'g'), ('В, Д', 'g'), ('Г-1', 'g')]])]
for i, (t, c) in enumerate(DD):
    x = .1 + i * 5.7; f.text(x + 2.7, 6.2, t, 12, True, NAVY); board(f, x, 1.4, 5.4, 4.4, [(n, 1 / 3, c[j], 'n') for j, n in enumerate(['Черга', 'Робота\nмежа 3', 'Готово'])], 1.0, 9)
f.text(2.8, .8, 'лишилося 19 балів', 10.5, color=INK); f.text(8.5, .8, 'лишилося 11 балів', 10.5, color=INK); f.text(14.2, .8, 'лишилося 0, ціль досягнуто', 10.5, True, GREEN); f.text(14.2, .3, 'Г-2 (файл) у беклозі продукту', 9.5, color=GR); f.save('tridni')

# згоряння кейсу
f = F(14.5, 7); a = ax(f, [.1, .18, .87, .77]); d = np.arange(11); v = [19, 19, 19, 16, 16, 11, 8, 5, 2, 2, 0]; a.plot(d, 19 - 1.9 * d, color=GR, lw=1.4, ls='--'); a.plot(d, v, color=GREEN, lw=2.6, marker='o', ms=5)
a.annotate('обсяг зменшено\nна 3 бали', (6, 8), (6.6, 13.2), fontsize=10.5, fontweight='bold', color=OR, arrowprops=dict(arrowstyle='-|>', color=OR, lw=1.6)); a.text(.4, 13.6, 'ідеальна', color=GR, fontsize=10)
for q, t in ((3, 'А'), (5, 'Б'), (7, 'В'), (8, 'Д'), (10, 'Г-1')): a.text(q + .12, v[q] + .7, t, fontsize=10.5, fontweight='bold', color=GREEN)
a.set_xlim(0, 10.6); a.set_ylim(0, 21); a.set_xticks(d); a.set_xlabel('День спринту', fontsize=10.5); a.set_ylabel('Лишилося балів', fontsize=10.5); f.save('burnkeis')
print('\n'.join('! ' + b for b in L.BAD))
