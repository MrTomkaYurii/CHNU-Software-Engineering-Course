# -*- coding: utf-8 -*-
"""Рисунки лабораторної 7. python figs.py  (спільна бібліотека: ЛЕКЦІЇ/_збірка/figlib.py)"""
import sys, os, re
H = os.path.dirname(os.path.realpath(__file__)); R = os.path.join(H, *['..'] * 4)
sys.path.insert(0, os.path.join(R, 'ЛЕКЦІЇ', '_збірка'))
import figlib as L; from figlib import *
plt.rcParams['font.family'] = ['Arial', 'Liberation Sans']; L.OUT = os.path.join(H, '..', '..', 'рисунки'); os.makedirs(L.OUT, exist_ok=True)

class Graph:
    """граф комітів: стрілка веде від нащадка до батька, як у лекції 10"""
    def __init__(s, f): s.f = f; s.P = {}
    def c(s, k, x, y, t=None, c='B', r=.36, dash=False):
        fc, ec = C[c]; s.f.a.add_patch(Circle((x, y), r, fc=fc if not dash else 'white', ec=ec, lw=1.4, ls='--' if dash else '-', zorder=4)); s.P[k] = (x, y, r)
        s.f.text(x, y, t or k, 9, True, 'white' if c in 'NBOGP' and not dash else INK)
    def e(s, a, b, col=INK, dash=False, rad=0):
        x, y, r = s.P[a]; X, Y, q = s.P[b]; d = ((X - x) ** 2 + (Y - y) ** 2) ** .5; ux, uy = (X - x) / d, (Y - y) / d
        s.f.arrow((x + ux * r, y + uy * r), (X - ux * (q + .03), Y - uy * (q + .03)), col, 1.3, dash, rad, ms=10)
    def tag(s, k, t, dy=.75, c='g', w=None, head=False, dx=0):
        x, y, r = s.P[k]; w = w or .2 * len(t) + .5; yy = y + dy; h = .5
        s.f.box(x - w / 2 + dx, yy - h / 2, w, h, t, c, 9, head, r=.08, pad=.02)
        s.f.line([x + dx * .3, x], [yy - h / 2 if dy > 0 else yy + h / 2, y + (r if dy > 0 else -r)], C[c][1], 1)

def title(f, x, y, t, col=NAVY, size=10.5): f.text(x, y, t, size, True, col)

# 1 маршрут
f = F(17, 8.6); A = [('1', 'Налашту-\nвання'), ('2', 'Перші\nкоміти'), ('3', 'Історія,\n.gitignore'), ('4', 'Гілки,\nзлиття'), ('5', 'Конфлікт'), ('6', 'Скасу-\nвання')]; B = [('7', 'Спільний\nрепозиторій'), ('8', 'Захист\nmain'), ('9', 'Зв\'язок\nіз Jira'), ('10', 'Pull request\nі рецензія'), ('11', 'Конфлікт\nу команді')]
RA = ['git config', 'repo shop', 'чистий\nstatus', 'граф із двома\nзлиттями', 'conflict-lab\nпройдено', 'undo-lab\nпройдено']; RB = ['README,\nшаблони', 'відмова на\nпрямий push', 'ключ у гілці\nта коміті', 'два влиті\nзапити', 'обидва\nнаміри в main']
title(f, 8.5, 8.3, 'Частина А. Кожен самостійно, на своєму комп\'ютері'); title(f, 8.5, 4.0, 'Частина Б. Команда на GitHub', OR)
for i, (n, t) in enumerate(A):
    x = .1 + i * 2.84; f.box(x, 6.2, 2.55, 1.65, '', 'B'); f.text(x + 1.27, 7.5, 'Крок ' + n, 9.5, False, 'white'); f.text(x + 1.27, 6.85, t, 9.5, True, 'white'); f.box(x, 4.7, 2.55, 1.1, RA[i], 'b', 9, pad=.02); f.arrow((x + 1.27, 6.2), (x + 1.27, 5.82), GR, 1.1)
    if i < 5: f.arrow((x + 2.55, 7.0), (x + 2.84, 7.0), NAVY, 1.4, ms=8)
for i, (n, t) in enumerate(B):
    x = .1 + i * 3.42; f.box(x, 1.75, 3.1, 1.75, '', 'O'); f.text(x + 1.55, 3.15, 'Крок ' + n, 9.5, False, 'white'); f.text(x + 1.55, 2.45, t, 9.5, True, 'white'); f.box(x, .2, 3.1, 1.1, RB[i], 'o', 9, pad=.02); f.arrow((x + 1.55, 1.75), (x + 1.55, 1.32), GR, 1.1)
    if i < 4: f.arrow((x + 3.1, 2.6), (x + 3.42, 2.6), OR, 1.4, ms=8)
f.save('marshrut')

# 2 три області
f = F(17, 6.6); N = [('Робочий каталог', 'файли, які ви редагуєте', 'reserve_minutes=60', 'o'), ('Індекс', 'підготовлений коміт', 'reserve_minutes=45', 'p'), ('Сховище', 'останній коміт, HEAD', 'reserve_minutes=30', 'b')]
for i, (a, b, v, c) in enumerate(N):
    x = .2 + i * 5.95; f.box(x, 2.2, 4.7, 2.3, '', c); f.text(x + 2.35, 4.05, a, 11.5, True); f.text(x + 2.35, 3.5, b, 9.5, color=GR); f.box(x + .45, 2.45, 3.8, .65, v, 'w', 9.5)
f.path([(2.55, 4.55), (2.55, 5.4), (7.6, 5.4), (7.6, 4.55)], GREEN, 1.6); f.text(5.1, 5.72, 'git add', 10.5, True, GREEN)
f.path([(9.4, 4.55), (9.4, 5.4), (14.45, 5.4), (14.45, 4.55)], GREEN, 1.6); f.text(11.9, 5.72, 'git commit', 10.5, True, GREEN)
f.path([(14.45, 2.15), (14.45, 1.3), (9.4, 1.3), (9.4, 2.15)], OR, 1.6); f.text(11.9, .95, 'git restore --staged', 10.5, True, OR)
f.path([(7.6, 2.15), (7.6, 1.3), (2.55, 1.3), (2.55, 2.15)], OR, 1.6); f.text(5.1, .95, 'git restore', 10.5, True, OR)
f.text(5.52, 3.35, 'git\ndiff', 9.5, True, NAVY); f.text(11.47, 3.35, 'git diff\n--staged', 8, True, NAVY); f.text(8.5, .3, 'M ліворуч у status: індекс не такий, як коміт. M праворуч: файл не такий, як індекс.', 9.5, color=GR); f.save('oblasti')

# 3 перемотування і тристороннє злиття
f = F(17, 8.2); f.box(.1, .1, 8.2, 8, '', 'w', r=.1); f.box(8.7, .1, 8.2, 8, '', 'w', r=.1)
title(f, 4.2, 7.65, 'Перемотування (fast-forward)'); title(f, 12.8, 7.65, 'Тристороннє злиття')
for ox, kind in ((0, 'ff'), (8.6, '3')):
    for oy, st in ((4.3, 0), (.6, 1)):
        g = Graph(f); y = oy + 1.4; f.text(ox + .9, oy + 2.75, 'до' if st == 0 else 'після', 9.5, color=GR, italic=True)
        g.c('A', ox + 1.2, y); g.c('B', ox + 2.9, y); g.e('B', 'A')
        if kind == 'ff':
            g.c('R', ox + 4.6, y, c='O'); g.e('R', 'B')
            if st == 0: g.tag('B', 'main', .85, 'b', head=True); g.tag('R', 'feat/ready-message', -.85, 'o')
            else: g.tag('R', 'main', .85, 'b', head=True); g.tag('R', 'feat/ready-message', -.85, 'o'); f.text(ox + 6.65, y, 'нового коміту\nнемає', 9, color=GR)
        else:
            g.c('D', ox + 4.6, y + .55); g.c('R', ox + 4.6, y - .75, c='O'); g.e('D', 'B'); g.e('R', 'B')
            if st == 0: g.tag('D', 'main', .7, 'b', head=True); g.tag('R', 'feat/return-message', -.65, 'o')
            else: g.c('M', ox + 6.5, y - .1, c='G'); g.e('M', 'D'); g.e('M', 'R'); g.tag('M', 'main', .8, 'b', head=True); g.tag('R', 'feat/return-message', -.65, 'o'); f.text(ox + 6.9, y - 1.0, 'два батьки', 9, color=GREEN)
f.save('zlyttia')

# 4 конфлікт: маркери
f = F(17, 7.0); Lg = [('# Параметри магазину', INK, None), ('<<<<<<< HEAD', GR, None), ('reserve_minutes=45', INK, LB), ('||||||| 6615d43', GR, None), ('reserve_minutes=30', INK, LGR), ('=======', GR, None), ('reserve_minutes=60', INK, LO), ('>>>>>>> feat/SZ-21-longer-reserve', GR, None), ('', INK, None), ('pickup_code_digits=4', INK, None)]
f.box(.2, .25, 8.1, 6.5, '', 'w', r=.1)
for i, (t, col, bg) in enumerate(Lg):
    y = 6.3 - i * .62
    if bg: f.a.add_patch(Rectangle((.35, y - .28), 7.8, .56, fc=bg, ec='none', zorder=3))
    o = f.text(.55, y, t, 10, False, col, ha='left'); o.set_family(['Liberation Mono']); o.set_zorder(7)
for y, t, h, c, col in ((6.3 - 2 * .62, 'НАШЕ: гілка, на якій ви стоїте', 'main, Олена: «не встигають підтвердити оплату»', 'b', BLUE), (6.3 - 4 * .62, 'ПРЕДОК: що було до обох змін', 'без нього не видно, хто що змінив', 'n', GR), (6.3 - 6 * .62, 'ЇХНЄ: гілка, яку ви вливаєте', 'Тарас: «власник мережі погодив годину»', 'o', OR)):
    f.arrow((8.75, y), (8.2, y), col, 1.5); f.box(8.8, y - .52, 8.0, 1.04, '', c); f.text(12.8, y + .22, t, 10, True); f.text(12.8, y - .22, h, 9.2)
f.box(8.8, .3, 8.0, .8, 'Рішення: 60. Обидва хотіли більше, годину погоджено.', 'G', 9.5, True); f.save('konflikt')

# 5 вибір способу скасування
f = F(17, 9.4)
f.diamond(8.5, 8.2, 6.2, 1.9, 'Чи є зміна\nу коміті?', 'n', 10.5)
f.box(.2, 5.4, 3.6, 1.35, 'Ще не додано\nчерез git add', 'b', 10); f.box(4.2, 5.4, 3.6, 1.35, 'Уже в індексі', 'b', 10)
f.diamond(12.9, 6.0, 5.8, 1.9, 'Коміт уже\nна сервері?', 'n', 10.5)
f.path([(5.4, 8.2), (2.0, 8.2), (2.0, 6.78)], INK); f.path([(5.4, 8.2), (5.0, 8.2), (5.0, 6.78)], INK); f.text(3.5, 8.48, 'ні', 10, True); f.path([(11.6, 8.2), (12.9, 8.2), (12.9, 6.97)], INK); f.text(12.2, 8.48, 'так', 10, True)
f.box(.2, 2.9, 3.6, 1.6, 'git restore файл', 'O', 10.5, True); f.box(4.2, 2.9, 3.6, 1.6, 'git restore\n--staged файл', 'G', 10.5, True); f.arrow((2, 5.4), (2, 4.52)); f.arrow((6, 5.4), (6, 4.52))
f.box(8.3, 2.9, 4.6, 1.6, 'commit --amend\nабо git reset', 'G', 10, True); f.box(13.3, 2.9, 3.5, 1.6, 'git revert хеш', 'B', 10.5, True)
f.path([(10.6, 5.6), (10.6, 4.52)], INK); f.text(10.3, 5.15, 'ні', 10, True); f.path([(15.2, 5.6), (15.2, 4.52)], INK); f.text(15.6, 5.15, 'так', 10, True)
for x, w, t, col in ((2, 3.5, 'правку втрачено\nназавжди', OR), (6, 3.5, 'файл на диску\nлишається', GREEN), (10.6, 4.5, 'soft: зміни в індексі\nmixed: зміни у файлах\nhard: змін немає', GREEN), (15.05, 3.5, 'історію не переписано,\nколеги в безпеці', BLUE)): f.text(x, 2.05, t, 9.5, color=col)
f.box(.2, .15, 16.6, .85, 'Помилилися з reset --hard? Коміти ще в журналі: git reflog, далі git switch -c rescue "HEAD@{1}"', 'p', 10); f.save('vybir')

# 6 reset, revert, reflog
f = F(17, 8.8); g = Graph(f); W = [('A', 'код:\n4 цифри'), ('B', 'код:\n6 цифр'), ('C', 'кошти')]
for oy, k in ((6.6, 0), (3.7, 1), (.95, 2)):
    g = Graph(f); y = oy + .55
    for i, n in enumerate('ABC'): g.c(n, 6.1 + i * 1.75, y, dash=(k == 2 and n in 'BC'), c='O' if n == 'B' else 'B')
    g.e('B', 'A', dash=k == 2); g.e('C', 'B', dash=k == 2)
    if k == 0: f.text(.2, y, 'Було. Коміт B помилковий:\nкод із шести цифр', 9.8, ha='left'); g.tag('C', 'main', .8, 'b', head=True)
    if k == 1: f.text(.2, y, 'git revert B\nдодає протилежний коміт', 9.8, True, BLUE, ha='left'); g.c('R', 11.35, y, "B'", 'G'); g.e('R', 'C'); g.tag('R', 'main', .8, 'b', head=True); f.text(14.6, y, 'коміт C на місці,\nкод знову 4 цифри', 9.5, color=GREEN)
    if k == 2: f.text(.2, y, 'git reset --hard A\nпересуває ярлик назад', 9.8, True, OR, ha='left'); g.tag('A', 'main', .8, 'b', head=True); g.tag('C', 'HEAD@{1} у reflog', .8, 'p', 3.5); f.text(14.6, y, 'зник і C; поки є reflog,\nйого можна повернути', 9.5, color=OR)
    f.line([.2, 16.8], [oy - .55] * 2, '#D5DBE1', .8) if k < 2 else None
f.save('resetrevert')

# 7 життя запиту
f = F(17, 7.6); S = [('Jira', 'Завдання SZ-12\nу стані To Do', 'n'), ('Комп\'ютер автора', 'switch -c\nкоміти з ключем\npush -u', 'b'), ('GitHub, автор', 'pull request:\nщо, навіщо,\nяк перевірити', 'b'), ('GitHub, рецензент', 'коментарі,\nпропозиції,\nрішення', 'o'), ('GitHub, автор', 'Squash and\nmerge', 'g')]
for i, (a, b, c) in enumerate(S):
    x = .1 + i * 3.42; f.box(x, 4.0, 3.1, 2.6, '', c); f.text(x + 1.55, 6.2, a, 9.3, True); f.text(x + 1.55, 5.0, b, 9.8)
    if i < 4: f.arrow((x + 3.1, 5.3), (x + 3.42, 5.3), NAVY, 1.5, ms=9)
f.text(8.5, 7.2, 'Шлях однієї зміни', 11, True, NAVY)
f.path([(12.4, 4.0), (12.4, 2.9), (4.4, 2.9), (4.4, 4.0)], OR, 1.5, True); f.text(8.15, 3.25, 'Request changes: новий коміт у ту саму гілку', 9.3, color=OR)
f.path([(15.35, 4.0), (15.35, 1.9), (1.65, 1.9), (1.65, 4.0)], GREEN, 1.5, True); f.text(8.5, 2.22, 'влито: завдання переходить у Done, гілку видаляють', 9.8, color=GREEN)
f.box(.1, .2, 16.8, 1.15, 'Захист main стоїть між останніми двома кроками: без схвалення іншого учасника кнопка злиття не працює, а прямий push відхиляє сервер.', 'p', 9.8); f.save('zapyt')

# 8 squash
f = F(17, 5.6); g = Graph(f)
g.c('a', 1.2, 3.6, 'A'); g.c('1', 3.2, 2.0, '1', 'O'); g.c('2', 5.0, 2.0, '2', 'O'); g.c('3', 6.8, 2.0, '3', 'O'); g.e('1', 'a'); g.e('2', '1'); g.e('3', '2'); g.tag('3', 'feat/SZ-12-cancel-rules', -.8, 'o')
g.c('S', 9.6, 3.6, 'S', 'G', .42); g.e('S', 'a'); g.tag('S', 'main', .85, 'b', head=True); f.arrow((7.2, 2.2), (9.25, 3.35), GREEN, 1.4, True, t='сума змін', off=(-.2, .35))
f.text(13.8, 3.6, 'S містить усе з 1, 2, 3,\nале серед його предків\nїх немає', 10); f.text(12.6, 1.6, 'Тому після fetch --prune команда\ngit branch -d відмовляє: для графа\nгілку не влито. Допомагає -D.', 9.8, color=OR); f.save('squash')

# 9 rebase у власній гілці
f = F(17, 6.4); f.box(.1, .1, 8.2, 6.2, '', 'w', r=.1); f.box(8.7, .1, 8.2, 6.2, '', 'w', r=.1); title(f, 4.2, 5.85, 'До: обидві зміни від одного main'); title(f, 12.8, 5.85, 'Після git rebase origin/main')
g = Graph(f); g.c('a', 1.2, 3.2, 'A'); g.c('S', 4.4, 4.0, 'S', 'G'); g.c('T', 4.4, 2.2, 'T', 'O'); g.e('S', 'a'); g.e('T', 'a'); g.tag('S', 'origin/main', .8, 'b'); g.tag('T', 'feat/SZ-13-expired-orders', -.8, 'o')
g = Graph(f); g.c('a', 9.5, 3.2, 'A'); g.c('S', 11.7, 3.2, 'S', 'G'); g.c('N', 14.0, 3.2, "T'", 'O'); g.c('T', 11.7, 1.7, 'T', 'O', dash=True); g.e('S', 'a'); g.e('N', 'S'); g.e('T', 'a', dash=True); g.tag('S', 'origin/main', .8, 'b'); g.tag('N', 'feat/SZ-13-expired-orders', -.75, 'o'); f.text(14.5, 1.3, 'T лишився на сервері:\nпотрібен push\n--force-with-lease', 9.2, color=OR); f.save('rebase')

# 10 простежуваність
f = F(17, 4.4); S = [('Вимога', 'ФВ-7:\nскасування', 'n'), ('Jira', 'SZ-12', 'n'), ('Гілка', 'feat/SZ-12-\ncancel-rules', 'b'), ('Коміт', '… (SZ-12)', 'b'), ('Запит', '#1 … (SZ-12)', 'o'), ('main', 'cf8e977 …\n(SZ-12) (#1)', 'g')]
for i, (a, b, c) in enumerate(S):
    x = .1 + i * 2.84; f.box(x, 1.5, 2.55, 1.7, '', c); f.text(x + 1.27, 2.85, a, 10, True); f.text(x + 1.27, 2.1, b, 9)
    if i < 5: f.arrow((x + 2.55, 2.35), (x + 2.84, 2.35), NAVY, 1.4, ms=8)
f.text(8.5, 3.85, 'Один ключ на всьому шляху', 11, True, NAVY); f.path([(15.6, 1.5), (15.6, .85), (1.4, .85), (1.4, 1.5)], GREEN, 1.4, True); f.text(8.5, .45, 'через рік: git blame показує коміт, коміт веде до запиту, запит до завдання й вимоги', 9.8, color=GREEN); f.save('kliuch')

# 11 що далі
f = F(17, 5.0); f.box(.2, 1.6, 4.6, 2.0, 'Лабораторна 7\nкомандний репозиторій,\nзахищена main', 'B', 10.5, True)
for i, (a, b) in enumerate((('Лабораторна 8', 'застосунок і модульні тести\nпотрапляють у цей репозиторій'), ('Лабораторні 9–13', 'кожна робота є гілкою,\nзапитом і рецензією'), ('Лабораторна 14', 'GitHub Actions стають\nобов\'язковою перевіркою main'))):
    y = 3.5 - i * 1.6; f.box(7.2, y, 9.6, 1.35, '', 'bbo'[i]); f.text(9.2, y + .67, a, 10.5, True); f.text(13.7, y + .67, b, 9.8); f.arrow((4.8, 2.6), (7.18, y + .67), NAVY, 1.4)
f.save('dali')

# місця для знімків
def shot(n, tool, lines):
    f = F(16, 5.6); f.a.add_patch(Rectangle((.15, .15), 15.7, 5.3, fc='#FAFAFA', ec=OR, lw=1.8, ls='--', zorder=1)); f.text(8, 4.75, f'МІСЦЕ ДЛЯ ЗНІМКА {n}. {tool}', 12, True, OR); f.text(8, 2.5, lines, 10.5, wrap=14.2); f.save(f'znimok{n}')
shot(1, 'GitHub, New repository', 'Форма створення репозиторію перед натисканням Create repository.\nВидно: назву, видимість Public, увімкнений README, алгоритм SHA-1.')
shot(2, 'GitHub, Settings, Rulesets', 'Сторінка набору правил для main.\nВидно: назву, стан Active, порожній Bypass list, ціль Default branch і чотири вибрані правила.')
shot(3, 'Термінал', 'Відмова на прямий push у main.\nВидно: команду git push і рядок remote rejected від GitHub.')
shot(4, 'GitHub, Pull request', 'Вкладка Conversation першого запиту після рецензії.\nВидно: заголовок із ключем, опис за шаблоном, рішення Request changes, новий коміт, схвалення.')
shot(5, 'Jira, робочий елемент', 'Картка завдання з панеллю Development.\nВидно: гілку, коміти та влитий pull request.')
if L.BAD: print('\n'.join(L.BAD))
