# -*- coding: utf-8 -*-
"""Рисунки лабораторної 2. python figs.py  (спільна бібліотека: ЛЕКЦІЇ/_збірка/figlib.py)
Знімки Jira сюди не входять: вони лежать готовими в теці рисунки."""
import sys, os
H = os.path.dirname(os.path.realpath(__file__)); R = os.path.join(H, *['..'] * 4)
sys.path.insert(0, os.path.join(R, 'ЛЕКЦІЇ', '_збірка'))
import figlib as L; from figlib import *
import logging; logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
plt.rcParams['font.family'] = ['Arial', 'Liberation Sans']; L.OUT = os.path.join(H, '..', '..', 'рисунки'); os.makedirs(L.OUT, exist_ok=True)

# 1 маршрут
f = F(17, 6.6)
G = [('До спринту 2', 'b', 'B', [('1', 'Тип Bug'), ('2', 'Процес'), ('3', 'Дефекти'), ('4', 'Сорту-\nвання'), ('5', 'Випуск'), ('6', 'Часова\nшкала')]),
     ('Поки триває спринт 2', 'g', 'G', [('7', 'Пошук'), ('8', 'П\'ять\nзапитів'), ('9', 'Панель'), ('10', 'Доступ,\nлисти'), ('11', 'Автома-\nтизація'), ('12', 'Дошка')]),
     ('Після', 'o', 'O', [('13', 'Звіти'), ('14', 'Прогноз')])]
x = .15
for nm, c, C2, S in G:
    w = len(S) * 1.19; f.box(x, 1.7, w - .1, 3.9, '', c, r=.15); f.text(x + w / 2 - .05, 5.2, nm, 10.5, True, NAVY)
    for i, (n, t) in enumerate(S):
        X = x + .06 + i * 1.18; f.box(X, 3.7, 1.02, .9, n, C2, 12, True); f.text(X + .51, 2.75, t, 8)
    x += w
f.arrow((.3, 1.15), (16.7, 1.15), GR, 1.4); f.text(8.5, .7, 'час', 9, color=GR); f.text(8.5, 6.2, 'Чотирнадцять кроків: що до спринту, що під час нього, що після', 11, True, NAVY); f.save('marshrut')

# 2 життя дефекту: стани лекції та стани Jira
f = F(17, 8.6)
f.text(8.5, 8.2, 'Стани дефекту з лекції 11 (усередині) та стани в Jira (рамки)', 11, True, NAVY)
def st(x, y, w, h, jira, c, items):
    f.box(x, y, w, h, '', c, r=.15); f.text(x + w / 2, y + h - .32, jira, 10.5, True)
    k = (h - .75) / len(items)
    for i, t in enumerate(items): f.box(x + .2, y + .12 + (len(items) - 1 - i) * k, w - .4, k - .1, t, 'w', 9, pad=.03)
st(.2, 3.2, 3.6, 3.4, 'To Do', 'n', ['Відкладений\n(з датою перегляду)', 'Підтверджений', 'Новий'])
st(5.1, 4.2, 2.9, 1.7, 'In Progress', 'b', ['У роботі'])
st(9.3, 3.8, 3.1, 2.4, 'In Review', 'b', ['Виправлений', 'Перевіряють'])
st(14.0, 4.2, 2.8, 1.7, 'Done', 'g', ['Закритий'])
st(.2, .5, 3.6, 1.6, 'Відхилено', 'g', ['Відхилений'])
f.arrow((3.8, 5.05), (5.1, 5.05), INK, 1.5); f.text(4.45, 5.4, 'беруть', 8.5); f.arrow((8.0, 5.05), (9.3, 5.05), INK, 1.5); f.text(8.65, 5.4, 'виправ-\nлено', 8.5)
f.arrow((12.4, 5.05), (14.0, 5.05), INK, 1.5); f.text(13.2, 5.5, 'перевірив\nінший', 8)
f.path([(10.8, 3.8), (10.8, 3.1), (6.5, 3.1), (6.5, 4.2)], OR, 1.5); f.text(8.6, 2.8, 'не виправлено', 9, color=OR)
f.path([(15.2, 4.2), (15.2, 1.35), (5.0, 1.35), (5.0, 3.7), (3.8, 3.7)], OR, 1.5, True); f.text(10.4, 1.65, 'з\'явився знову: відкрити повторно', 9, color=OR)
f.arrow((2.0, 3.2), (2.0, 2.1), INK, 1.5); f.text(3.35, 2.65, 'дублікат, так\nзадумано…', 8.5); f.save('zhyttia')

# 3 сортування
f = F(17, 8.4); f.text(8.5, 8.0, 'Сортування: одна хвилина на дефект', 11, True, NAVY)
Q = [(2.2, 'Чи можна\nповторити?', 'ні', 'Попросити автора\nдоповнити звіт', 'n'), (6.4, 'Чи це справді\nневідповідність?', 'ні', 'Відхилено:\nпричина в коментарі', 'n'), (10.6, 'Чи про нього\nще не писали?', 'ні', 'Відхилено, зв\'язок\nduplicates', 'n')]
for i, (x, q, a, r, c) in enumerate(Q):
    f.diamond(x, 5.7, 3.7, 2.3, q, 'b', 8.8); f.arrow((x, 4.55), (x, 3.2), INK, 1.3); f.text(x + .3, 3.9, a, 9.5, True); f.box(x - 1.8, 2.1, 3.6, 1.1, r, c, 9, pad=.05)
    if i < 2: f.arrow((x + 1.85, 5.7), (x + 2.35, 5.7), INK, 1.3); f.text(x + 2.1, 6.05, 'так', 9.5, True)
f.arrow((12.45, 5.7), (13.2, 5.7), INK, 1.3); f.text(12.8, 6.05, 'так', 9.5, True)
f.box(13.2, 4.6, 3.6, 2.2, 'Серйозність:\nназиває тестувальник\nПріоритет:\nназиває власник продукту', 'o', 9, pad=.05)
f.arrow((15.0, 4.6), (15.0, 3.2), INK, 1.3); f.box(13.2, 2.1, 3.6, 1.1, 'Спринт, випуск\nабо беклог із датою', 'g', 9, pad=.05)
f.text(8.5, 1.2, 'На сортуванні не шукають причини й не виправляють: лише вирішують, що робити далі.', 9.5, color=GR, italic=True); f.save('sortuvannia')

# 4 спільний і окремий процес
f = F(17, 6.4)
def proc(x0, t, cols, y, icon, c='b', extra=None):
    f.text(x0, y + .45, icon, 9.5, True, ha='left')
    for i, s in enumerate(cols):
        X = x0 + 2.4 + i * 2.35; g = 'g' if s in ('Done', 'Відхилено') else ('n' if s == 'To Do' else 'b'); f.box(X, y, 2.0, .9, s, g, 9, s == 'Відхилено')
        if i < len(cols) - 1 and s != 'Done': f.arrow((X + 2.0, y + .45), (X + 2.35, y + .45), GR, 1.1, ms=8)
f.text(8.5, 6.05, 'Зміна процесу лише для одного типу', 11, True, NAVY)
f.text(.2, 5.35, 'Було: один процес на всі типи', 10, True, BLUE, ha='left'); proc(.2, '', ['To Do', 'In Progress', 'In Review', 'Done'], 4.1, 'усі типи')
f.text(.2, 3.25, 'Стало: Bug має власний, решта без змін', 10, True, BLUE, ha='left'); proc(.2, '', ['To Do', 'In Progress', 'In Review', 'Done'], 1.95, 'Story, Task…'); proc(.2, '', ['To Do', 'In Progress', 'In Review', 'Done', 'Відхилено'], .7, 'Bug')
f.save('dvaprotsesy')

# 5 будова запиту
f = F(17, 5.8); f.text(8.5, 5.45, 'Будова запиту JQL', 11, True, NAVY)
P = [('project', 'b'), ('=', 'o'), ('SZ', 'g'), ('AND', 'p'), ('type', 'b'), ('=', 'o'), ('Bug', 'g'), ('AND', 'p'), ('statusCategory', 'b'), ('!=', 'o'), ('Done', 'g'), ('ORDER BY priority DESC', 'n')]
W = [1.5, .5, .8, .95, 1.0, .5, .85, .95, 2.7, .6, 1.0, 4.2]; x = .2; k = (16.6 - .08 * 11) / sum(W)
for (t, c), w in zip(P, W): f.box(x, 3.3, w * k, .9, t, c, 9.2, True, r=.08, pad=.02); x += w * k + .08
for i, (c, t, s) in enumerate([('b', 'Поле', 'про що питаємо'), ('o', 'Оператор', 'як порівнюємо'), ('g', 'Значення', 'з чим'), ('p', 'Зв\'язка', 'AND, OR, NOT'), ('n', 'Порядок', 'що стоїть першим')]):
    X = .2 + i * 3.35; f.box(X, 1.5, 3.2, 1.2, '', c); f.text(X + 1.6, 2.35, t, 10, True); f.text(X + 1.6, 1.85, s, 9)
f.text(8.5, .7, 'Читаємо вголос: «Дефекти простору SZ, роботу над якими ще не завершено; спершу з найвищим пріоритетом».', 9.5, italic=True, color=GR, wrap=16.4); f.save('jql')

# 6 зв'язки
f = F(17, 5.6); f.text(8.5, 5.25, 'Три види зв\'язку, які потрібні в роботі', 11, True, NAVY)
def card(x, y, k, t, c='b', w=3.6): f.box(x, y, w, 1.3, '', c); f.text(x + w / 2, y + .95, k, 10, True); f.text(x + w / 2, y + .42, t, 8.8)
card(.3, 3.1, 'SZ-8', 'оплата карткою'); card(6.7, 3.1, 'SZ-10', 'видача за кодом'); card(13.1, 3.1, 'SZ-14', 'повернення товару')
f.arrow((3.9, 3.75), (6.7, 3.75), INK, 1.4); f.text(5.3, 4.05, 'blocks', 10, True); f.arrow((10.3, 3.75), (13.1, 3.75), INK, 1.4); f.text(11.7, 4.05, 'blocks', 10, True)
card(.3, .6, 'SZ-21', 'кількість 0 у кошику', 'o'); card(6.7, .6, 'SZ-6', 'кошик'); f.line([3.9, 6.7], [1.25, 1.25], INK, 1.4); f.text(5.3, 1.55, 'relates to', 10, True)
card(13.1, .6, 'новий звіт', 'той самий дефект', 'n'); f.path([(14.9, .6), (14.9, .25), (2.1, .25), (2.1, .6)], GR, 1.4, True); f.text(11.7, .52, 'duplicates', 10, True, GR); f.save('zviazky')

# 7 правило автоматизації
f = F(17, 6.2); f.text(8.5, 5.85, 'Правило автоматизації та скільки кроків воно витрачає', 11, True, NAVY)
B = [('Подія', 'підзавдання\nперейшло в Done', 'g', '1'), ('Гілка', 'далі працюємо\nз батьківською\nкарткою', 'p', '1'), ('Умова 1', 'вона ще\nне в Done', 'o', '1'), ('Умова 2', 'усі її\nпідзавдання\nв Done', 'o', '1'), ('Дія', 'перевести її\nв In Review', 'b', '1')]
for i, (n, t, c, k) in enumerate(B):
    X = .2 + i * 3.38; f.box(X, 2.4, 2.9, 2.7, '', c); f.text(X + 1.45, 4.7, n, 10.5, True); f.text(X + 1.45, 3.55, t, 9.5)
    f.a.add_patch(Circle((X + 1.45, 1.95), .3, fc='white', ec=NAVY, lw=1.2, zorder=4)); f.text(X + 1.45, 1.95, k, 10, True, NAVY)
    if i < 4: f.arrow((X + 2.9, 3.75), (X + 3.38, 3.75), INK, 1.4, ms=9)
f.text(8.5, .85, '5 кроків за один запуск. 150 кроків на місяць: 150 / 5 = 30 запусків, на які вистачить безкоштовного плану.', 10, bold=True, wrap=16.4); f.text(8.5, .3, 'Запуск, у якому жодної дії не виконано, кроків не витрачає.', 9.5, color=GR); f.save('avtomat')

# 8 прогноз
f = F(17, 7.2); a = f.f.add_axes([.085, .19, .56, .66])
xs = [0, 1, 2, 3]; a.step([0, 1, 2, 3, 3.3], [42, 29, 16, 3, 3], where='post', color='none')
a.bar(xs, [42, 29, 16, 3], width=.55, color=LB, edgecolor=BLUE, zorder=2)
for X, v in zip(xs, [42, 29, 16, 3]): a.text(X, v + .8, str(v), ha='center', fontsize=11, fontweight='bold', color=INK)
a.set_xticks(xs, ['старт', 'після\nспринту 1', 'після\nспринту 2', 'після\nспринту 3']); a.set_ylabel('балів до випуску 1.0'); a.set_ylim(0, 50); a.grid(axis='y', color='#E3E7EB', zorder=0)
for s in ('top', 'right'): a.spines[s].set_visible(False)
a.axvline(3.42, color=OR, lw=1.8, ls='--'); a.text(3.36, 46.5, '24.01.2027', ha='right', color=OR, fontsize=10, fontweight='bold'); a.set_xlim(-.45, 3.6)
f.text(8.5, 6.85, 'Чи встигнемо випуск 1.0? Швидкість 13 балів, два спринти до дати', 11, True, NAVY)
f.box(11.4, 3.7, 5.4, 2.4, 'Зроблено 13 балів із 42.\nЛишилося 29.\nЗа два спринти: 2 · 13 = 26.\nБракує 3 балів.', 'o', 9.8, pad=.1); f.box(11.4, 1.0, 5.4, 2.3, 'Дефекти до цього числа\nще не входять: вони балів\nне мають, але час забирають.', 'n', 9.8, pad=.1); f.save('prohnoz')

# 9 накопичувальна діаграма для вправи
f = F(17, 7.4); a = f.f.add_axes([.08, .14, .72, .74]); D = np.arange(0, 11)
top = np.array([12, 12, 14, 15, 17, 18, 20, 21, 23, 24, 25]); st_ = np.array([0, 2, 3, 5, 7, 9, 11, 13, 15, 17, 18]); rv = np.array([0, 0, 1, 3, 5, 7, 9, 11, 13, 15, 16]); dn = np.array([0, 0, 0, 1, 2, 3, 3, 4, 5, 5, 6])
for lo, hi, c in ((st_, top, '#D9DEE3'), (rv, st_, '#9CC3E6'), (dn, rv, '#F3B98F'), (0 * dn, dn, '#A9D5BA')): a.fill_between(D, lo, hi, color=c, lw=0)
for q in (top, st_, rv, dn): a.plot(D, q, color='#4A5560', lw=1)
a.set_xlim(0, 10); a.set_ylim(0, 27); a.set_xticks(D); a.set_xlabel('день спринту'); a.set_ylabel('карток'); a.grid(color='#FFFFFF', lw=.5)
for s in ('top', 'right'): a.spines[s].set_visible(False)
for y, t in ((21.5, 'To Do'), (17, 'In Progress'), (11, 'In Review'), (3, 'Done')): f.text(13.8, 1.04 + (y / 27) * 5.476, t, 10.5, True, ha='left')
f.text(8.5, 7.05, 'Команда «Каса кінотеатру», десять днів спринту (навчальні дані)', 11, True, NAVY); f.save('cfdvprava')

# 10 серйозність і пріоритет на прикладі
f = F(17, 7.0); f.text(9.6, 6.65, 'пріоритет: як швидко виправити (власник продукту)', 10, True, NAVY); f.text(.4, 3.0, 'серйозність: наскільки\nшкодить (тестувальник)', 10, True, NAVY, rot=90)
for i, t in enumerate(('високий', 'низький')): f.text(5.7 + i * 7.6, 6.15, t, 10, color=GR)
for i, t in enumerate(('висока', 'низька')): f.text(1.35, 4.5 - i * 2.8, t, 10, color=GR, rot=90)
for x, y, h, t, c in ((1.9, 3.2, 'Одразу', 'Кошик приймає −2 чашки: сума замовлення від\'ємна, і магазин винен покупцеві', 'o'), (9.4, 3.2, 'У план', 'Архівний звіт за минулий рік не відкривається, але знадобиться аж у січні', 'b'), (1.9, .4, 'Швидко', 'На головній сторінці з помилкою написано назву мережі', 'b'), (9.4, .4, 'Колись', 'У вікні менеджера кнопка стоїть на 2 пікселі нижче за сусідню', 'n')):
    f.box(x, y, 7.2, 2.6, '', c); f.text(x + 3.6, y + 2.05, h, 11, True); f.text(x + 3.6, y + 1.05, t, 9.8, wrap=6.7)
f.save('serpri')

# місця для знімків
def shot(name, n, tool, lines):
    f = F(16, 5.4); f.a.add_patch(Rectangle((.15, .15), 15.7, 5.1, fc='#FAFAFA', ec=OR, lw=1.8, ls='--', zorder=1)); f.text(8, 4.6, f'МІСЦЕ ДЛЯ ЗНІМКА {n}. {tool}', 12, True, OR); f.text(8, 2.3, lines, 10.5, wrap=14.2); f.save(name)
shot('znimok1', 1, 'Jira, Work types → Bug', 'Список Context fields типу Bug після кроку 1.\nВидно: поля «Серйозність» і Priority у лівій частині, кнопка Save changes.')
shot('znimok2', 2, 'Jira, редактор процесу Bug', 'Заповнене вікно правила Restrict to when a work item has been through a specific status.\nВидно: перехід Any status → Done і стан In Review.')
shot('znimok3', 3, 'Jira, Configure columns', 'Стовпець Done містить два стани: Done і «Відхилено».\nВидно: порожнього п\'ятого стовпця немає, кнопка Publish активна.')
shot('znimok4', 4, 'Jira, вкладка Timeline', 'Епіки з датами початку й завершення.\nВидно: лінію залежності між SZ-8 і SZ-10, смугу спринту вгорі.')
shot('znimok5', 5, 'Jira, Automation → Audit log', 'Журнал після перевірки правила.\nВидно: запис про успішний запуск і картку, яку правило перевело в In Review.')
for b in BAD: print('!', b)
