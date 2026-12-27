# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'генератор'))
import figlib as L; from figlib import *; L.OUT = os.path.join(H, '..', '..', 'рисунки')
import numpy as np
def axes(f, x, y, w, h, xl, yl): f.arrow((x, y), (x + w, y), INK, 1.3); f.arrow((x, y), (x, y + h), INK, 1.3); f.text(x + w, y - .75, xl, 9.8, ha='right'); f.text(x + .15, y + h + .1, yl, 9.8, ha='left', va='bottom')
def mono(f, x, y, t, size=9.8, ha='left', color=INK, bold=False): o = f.text(x, y, t, size, bold, color, ha=ha); o.set_family('Consolas'); return o

# Окупність
f = F(16, 8); X, Y = 1.4, 1.2; axes(f, X, Y, 14, 6, 'прогонів', 'витрачено годин')
kx, ky = 13 / 30, 5.4 / 60
def ln(a, b, n, c, dash=False): f.line([X, X + n * kx], [Y + a * ky, Y + (a + b * n) * ky], c, 2.2, dash)
ln(0, 2, 30, OR); ln(24, .5, 30, GREEN); ln(24, 1.75, 20.5, GR, True)
f.text(X + 27.6 * kx, Y + 49 * ky, 'вручну:\n2 год щоразу', 10, color=OR, ha='left'); f.text(X + 30 * kx, Y + 29.5 * ky, 'стабільні автотести: 24 год + 0,5 год', 10, color=GREEN, ha='right'); f.text(X + .2, Y + 48 * ky, 'нестабільні автотести:\n24 год + 1,75 год', 10, color=GR, ha='left')
f.line([X + 16 * kx] * 2, [Y, Y + 32 * ky], NAVY, 1, True); f.a.plot([X + 16 * kx], [Y + 32 * ky], 'o', color=NAVY, ms=7, zorder=5); f.text(X + 16 * kx, Y - .35, '16', 10.5, True, NAVY)
f.save('okupnist')

# Піраміда: на якому рівні перевіряти
f = F(16, 7.4)
for i, (t, s, c) in enumerate((('Модульні', 'межі знижки, формати, стани: сотні перевірок, мілісекунди', 'g'), ('Інтеграційні та API', 'збереження, права, коди відповідей: десятки', 'b'), ('Через інтерфейс', 'шлях покупця: одиниці, секунди кожен', 'o'))):
    y = .3 + i * 2.3; a, b = 3.6 - i * 1.1, 3.6 - (i + 1) * 1.1 + .1
    f.poly([(4 - a, y), (4 + a, y), (4 + b, y + 2.15), (4 - b, y + 2.15)], c, t if i < 2 else 'UI', 10.6, bold=True); f.text(8.3, y + 1.07, s, 10.4, ha='left', wrap=7.4); f.line([4 + (a + b) / 2 + .15, 8.1], [y + 1.07] * 2, GR, .8, True)
f.save('piramida')

# Шари автотестів
f = F(16, 9.2)
for i, (t, s, c) in enumerate((('Тести', 'що перевіряємо: сценарій і твердження', 'g'), ('Кроки', 'дії мовою предмета: «оформити замовлення»; потрібні не завжди', 'p'), ('Сторінки', 'де що лежить: локатори, очікування, дії на сторінці', 'b'), ('Драйвер', 'який браузер, де запущений, як закрити', 'o'))):
    y = 7.1 - i * 2.25; f.box(.3, y, 3.6, 1.7, t, c.upper() if c != 'p' else 'P', 11.5, True); f.box(4.2, y, 7.3, 1.7, s, c, 10.3)
    if i < 3: f.arrow((2.1, y), (2.1, y - .55), INK, 1.4)
f.box(12.1, .35, 3.6, 8.45, '', 'n', dash=True); f.text(13.9, 8.3, 'Допоміжне', 11, True)
for i, t in enumerate(('сервер і дані', 'запити до API', 'знімки й журнали', 'налаштування')): f.box(12.4, 6.3 - i * 1.75, 3.0, 1.3, t, 'w', 10)
f.save('shary')

# Лінія часу
f = F(17, 5.4); y = 2.6; f.arrow((.3, y), (16.8, y), INK, 1.6)
for i, (yr, t, c) in enumerate((('2004', 'Selenium Core:\nJavaScript\nу сторінці', 'b'), ('2006', 'Selenium IDE:\nзапис дій', 'n'), ('2007', 'WebDriver:\nкерує браузером\nззовні', 'g'), ('2011', 'Selenium 2:\nобидва разом', 'b'), ('2018', 'WebDriver стає\nстандартом W3C', 'p'), ('2021', 'Selenium 4:\nлише W3C,\nновий Grid', 'b'), ('2022', 'Selenium Manager:\nдрайвери\nсамі', 'g'))):
    x = 1.45 + i * 2.3; up = i % 2 == 0; f.a.plot([x], [y], 'o', color=NAVY, ms=7, zorder=5); f.text(x, y + (-.42 if up else .42), yr, 10.5, True, NAVY); f.box(x - 1.4, y + .55 if up else y - 2.25, 2.8, 1.7, t, c, 9.3); f.line([x, x], [y, y + (.55 if up else -.55)], GR, 1)
f.save('istoriia')

# Послідовність одного кліку
f = F(17, 10.2); xs = (2.0, 6.6, 11.2, 15.3)
for x, t, c in zip(xs, ('Тест на C#', 'ChromeDriver', 'Chrome', 'Сторінка'), 'gbon'): f.box(x - 1.55, 9.1, 3.1, .85, t, c, 10.8, True); f.line([x, x], [.3, 9.1], GR, .9, True)
def msg(a, b, y, t, dash=False, col=INK): f.arrow((xs[a], y), (xs[b], y), col, 1.3, dash); f.text((xs[a] + xs[b]) / 2, y + .27, t, 9.6, color=col)
msg(0, 1, 8.2, 'POST /element'); msg(1, 2, 7.6, 'знайти за CSS'); msg(2, 1, 7.0, 'вузол', True); msg(1, 0, 6.4, '200, id елемента', True)
f.box(4.35, 5.4, 4.5, .7, 'сесія та сама, запит новий', 'n', 9.6)
msg(0, 1, 4.6, 'POST /element/{id}/click'); msg(1, 2, 4.0, 'видимий? не перекритий?'); msg(1, 2, 3.25, 'натиснути в точці (x, y)'); msg(2, 3, 2.75, 'подія click', col=GREEN); msg(2, 1, 2.0, 'виконано', True); msg(1, 0, 1.35, '200, null', True)
f.path([(xs[3], 2.5), (xs[3] - .9, 2.5), (xs[3] - .9, .85), (xs[3], .85)], OR, 1.2, True); f.text(xs[3] - 1.1, 1.0, 'обробник ще працює', 9.6, color=OR, ha='right', bg='white')
f.save('klik')

# DOM
f = F(17, 8.8); f.box(.2, .4, 6.6, 8.0, '', 'n'); f.text(.6, 7.9, 'Текст сторінки', 10.8, True, ha='left')
for i, t in enumerate(('<main>', '  <h1>Товари</h1>', '  <article class="card">', '    <h3>Чай</h3>', '    <p>200 грн</p>', '    <button', '      data-testid="add-TEA">', '      У кошик', '    </button>', '  </article>', '</main>')): mono(f, .6, 7.2 - i * .62, t, 9.8)
f.text(12, 8.15, 'Дерево в пам’яті браузера', 10.8, True)
f.box(10.9, 6.7, 2.2, .85, 'main', 'B', 10.5, True); f.box(7.5, 4.8, 2.0, .85, 'h1', 'b', 10.5); f.box(11.6, 4.8, 2.8, .85, 'article.card', 'b', 10.5)
for x, t, c, s in ((8.6, 'h3', 'b', '«Чай»'), (11.9, 'p', 'b', '«200 грн»'), (14.9, 'button', 'G', '«У кошик»')): f.box(x - .95, 2.9, 1.9, .85, t, c, 10.5); f.path([(13, 4.8), (13, 4.25), (x, 4.25), (x, 3.75)] if x != 13 else [(13, 4.8), (13, 3.75)]); f.box(x - 1.15, 1.2, 2.3, .8, s, 'w', 10); f.line([x, x], [2.0, 2.9], GR, 1)
f.path([(12, 6.7), (12, 6.2), (8.5, 6.2), (8.5, 5.65)]); f.path([(12, 6.7), (12, 6.2), (13, 6.2), (13, 5.65)]); f.text(12, .6, 'атрибути належать вузлові, текст лежить окремим вузлом', 9.8, color=GR)
f.save('dom')

# Осі XPath
f = F(17, 8.6); N = {}
def nd(k, x, y, t, c, w=2.6): N[k] = (x, y); f.box(x - w / 2, y - .42, w, .84, t, c, 10.2, c == 'O')
def ed(a, b): (x, y), (X2, Y2) = N[a], N[b]; m = (y + Y2) / 2; f.path([(x, y - .42), (x, m), (X2, m), (X2, Y2 + .42)], GR, 1.1)
nd('t', 8.5, 7.9, 'table', 'p'); nd('b', 8.5, 6.3, 'tbody', 'p'); nd('r1', 3.2, 4.6, 'tr «Чай»', 'b'); nd('r2', 8.5, 4.6, 'tr «Сервіз»', 'O'); nd('r3', 13.8, 4.6, 'tr «Чашка»', 'b')
for k, x, t in (('c1', 5.3, 'td назва'), ('c2', 8.5, 'td кількість'), ('c3', 11.7, 'td дія')): nd(k, x, 2.7, t, 'g')
nd('i', 8.5, 1.0, 'input', 'g'); nd('k', 11.7, 1.0, 'button', 'g')
for a, b in (('t', 'b'), ('b', 'r1'), ('b', 'r2'), ('b', 'r3'), ('r2', 'c1'), ('r2', 'c2'), ('r2', 'c3'), ('c2', 'i'), ('c3', 'k')): ed(a, b)
for x, y, t, c in ((11.6, 7.1, 'ancestor: усі предки', PU), (3.2, 3.8, 'preceding-sibling', BLUE), (13.8, 3.8, 'following-sibling', BLUE), (14.9, 2.7, 'child: діти', GREEN), (15.0, 1.0, 'descendant:\nусі нащадки', GREEN)): f.text(x, y, t, 10, True, c, ha='center' if x < 11 or x > 13 else 'left')
f.save('osi')

# Контексти
f = F(16.5, 8); f.box(.2, .3, 10.6, 7.4, '', 'n'); f.text(.6, 7.25, 'Вікно 1: кошик', 11, True, ha='left'); f.box(.7, 3.7, 9.6, 3.0, 'основний документ\n#phone, #store, кнопка «Оформити»', 'b', 10.5); f.box(.7, .7, 9.6, 2.5, '', 'p', dash=True); f.text(1.1, 2.75, 'iframe name="bank"', 10.5, True, PU, ha='left'); f.box(3.4, .95, 4.2, 1.2, '#code, #pay', 'P', 10.5)
f.box(12.6, 4.9, 3.7, 2.8, 'Вікно 2:\nдовідка', 'n', 10.8); f.box(12.6, .7, 3.7, 2.5, 'Діалог confirm\nпоза деревом сторінки', 'o', 10.4)
f.arrow((10.8, 6.3), (12.6, 6.3), INK, 1.5); f.text(11.7, 6.65, 'Window', 9.6); f.arrow((10.8, 1.9), (12.6, 1.9), INK, 1.5); f.text(11.7, 2.25, 'Alert', 9.6)
f.arrow((8.6, 3.7), (8.6, 2.15 + 1.05), INK, 1.5); f.text(8.8, 3.45, 'Frame', 9.6, ha='left', bg='white'); f.save('konteksty')

# Шкала часу очікувань
f = F(17, 7.6); X, k = 3.6, 5.8
f.line([X + .7 * k] * 2, [.9, 7.0], GREEN, 1.4, True); f.text(X + .7 * k, 7.25, 'кнопка з’явилася', 10, True, GREEN)
f.arrow((X, .9), (16.7, .9), INK, 1.3)
for t in (0, .5, 1, 1.5, 2): f.text(X + t * k, .5, f'{t:g}'.replace('.', ',') + ' с', 9.6); f.line([X + t * k] * 2, [.82, .98], INK, 1)
for y, n, a, b, c, s in ((5.6, 'Sleep 500', 0, .5, 'o', 'упав'), (4.2, 'Sleep 2000', 0, 2, 'o', 'пройшов, 1,3 с даремно')): f.text(3.3, y + .4, n, 10.4, True, ha='right'); f.box(X, y, (b - a) * k, .8, '' if b > 1 else 'упав', c, 10); (b > 1 and f.text(X + 1.35 * k, y + .4, s, 10))
f.text(3.3, 3.2, 'неявне', 10.4, True, ha='right'); f.box(X, 2.8, .7 * k, .8, 'чекає драйвер', 'b', 10); f.text(X + .7 * k + .2, 3.2, 'одразу далі', 10, ha='left')
f.text(3.3, 1.8, 'явне', 10.4, True, ha='right')
f.box(X, 1.4, k, .8, '', 'g')
for t in (0, .5, 1): f.a.plot([X + t * k], [1.8], 'o', color=GREEN, ms=8, zorder=5)
f.text(X + k + .3, 1.8, 'питає щопівсекунди: успіх із 3-го', 10, ha='left'); f.save('ochikuvannia')

# Вимірювання
f = F(16, 7.2); X, Y = 3.7, 1.2; rows = (('без очікування', 0, 10), ('Sleep 500', 5, 532), ('Sleep 1000', 14, 1050), ('Sleep 2000', 20, 2070), ('неявне 5 с', 20, 932), ('явне 5 с', 20, 1104))
f.text(X + 2.7, 6.8, 'успішних із 20', 10.6, True); f.text(12.2, 6.8, 'середній час, мс', 10.6, True)
for i, (n, ok, ms) in enumerate(rows):
    y = 5.5 - i * 1.02; c = 'G' if ok == 20 else 'O'; f.text(3.4, y + .33, n, 10.4, ha='right'); f.box(X, y, max(ok / 20 * 4.6, .06), .66, '', c, r=.02); f.text(X + ok / 20 * 4.6 + .2, y + .33, str(ok), 10.4, True, ha='left'); f.box(9.8, y, max(ms / 2070 * 4.6, .06), .66, '', 'B', r=.02); f.text(9.8 + ms / 2070 * 4.6 + .2, y + .33, str(ms), 10.4, ha='left')
f.save('zamiry')

# Page Object: діаграма класів
f = F(17, 10.6)
def cls(x, y, w, h, t, m, c): f.box(x, y, w, h, '', c, r=.03); f.text(x + w / 2, y + h - .36, t, 10.4, True); f.line([x, x + w], [y + h - .7] * 2, INK, .8); f.text(x + .18, y + (h - .7) / 2, m, 9.2, ha='left')
cls(5.7, 8.0, 5.6, 2.3, 'PageBase', '# Driver\n# Wait(умова, пояснення)\n# Visible(локатор)', 'p'); cls(12.6, 8.0, 4.2, 2.3, 'Header', '+ CartCount, User\n+ OpenCart()\n+ OpenCategory()', 'p')
f.path([(11.3, 9.15), (12.6, 9.15)], INK, 1.2); f.text(11.95, 9.4, 'має', 9.2)
P = ((.2, 'CatalogPage', '+ Names\n+ Search(текст)\n+ Add(код)'), (4.45, 'LoginPage', '+ Error\n+ SignIn()'), (8.7, 'CartPage', '+ Total, Message\n+ SetQuantity()\n+ FillOrder()\n+ PayInBank()'), (12.95, 'OrdersPage', '+ Cell(номер, стовпець)\n+ AskToCancel()'))
for x, t, m in P: cls(x, 4.1, 3.85, 2.7, t, m, 'b'); f.line([x + 1.9, x + 1.9, 8.5], [6.8, 7.3, 7.3], INK, 1.1)
f.arrow((8.5, 7.3), (8.5, 8.0), INK, 1.2)
for x, t in ((.3, 'CatalogTests'), (4.55, 'LoginTests'), (11.0, 'OrderTests')): f.box(x, .4, 3.6, 1.1, t, 'g', 10.6, True)
for x in (2.1, 6.35, 11.6, 14.0): f.arrow((x, 1.5), (x, 4.1), INK, 1.1, True)
f.text(4.2, 2.7, 'використовують', 9.6, color=GR)
f.save('klasy')

# BDD
f = F(17, 5.4)
for x, w, t, m, c in ((.2, 5.0, 'Сценарій (Gherkin)', 'Коли покупець змінює\nкількість на 25', 'g'), (6.0, 5.0, 'Крок (C#)', '[When("покупець змінює\n   кількість на {int}")]\nChange(25)', 'p'), (11.8, 5.0, 'Сторінка', 'cart.SetQuantity("Чай", 25)', 'b')):
    f.box(x, 1.5, w, 3.5, '', c); f.text(x + w / 2, 4.55, t, 11, True); mono(f, x + w / 2, 3.0, m, 9.2, 'center')
f.arrow((5.2, 3), (6.0, 3)); f.arrow((11.0, 3), (11.8, 3))
for x, t in ((2.7, 'читає замовник'), (8.5, 'лише перекладає'), (14.3, 'знає локатори')): f.text(x, .9, t, 10.4, color=GR)
f.save('bdd')

# Дерево діагностики
f = F(17, 9.4)
Q = (('Падає сам, без інших тестів?', 'ні', 'Спільний стан або порядок', 'власні дані кожному тестові'), ('Падає лише під навантаженням?', 'так', 'Ресурси: пам’ять, браузери', 'менше потоків, більша машина'), ('На знімку сторінка ще не готова?', 'так', 'Чекали не того', 'умова замість паузи'), ('Елемент є, але клік не вдався?', 'так', 'Перекритий або перемальований', 'чекати на готовність, шукати заново'), ('Дані на знімку не ті?', 'так', 'Дефект програми або середовища', 'завести дефект, не «лікувати» тест'))
for i, (q, a, r, w) in enumerate(Q):
    y = 7.75 - i * 1.85; f.box(.2, y, 5.6, 1.3, q, 'o', 10.2); f.arrow((5.8, y + .65), (7.1, y + .65), INK, 1.3); f.text(6.45, y + .95, a, 9.8, True); f.box(7.1, y, 4.4, 1.3, r, 'b', 10.2, True); f.arrow((11.5, y + .65), (12.2, y + .65), INK, 1.3); f.box(12.2, y, 4.6, 1.3, w, 'g', 10)
    if i < 4: f.arrow((3, y), (3, y - .55), INK, 1.3); f.text(3.25, y - .27, 'так' if a == 'ні' else 'ні', 9.8, True, ha='left')
f.save('diahnostyka')

# Порядок скриптів Postman
f = F(17, 4.6)
for j, (y, t, c) in enumerate(((2.6, 'Перед запитом', 'p'), (.3, 'Після відповіді', 'g'))):
    f.text(1.5, y + .8, t, 10.4, True, wrap=2.4)
    for i, s in enumerate(('колекція', 'тека', 'запит')): f.box(3.2 + i * 3.3, y, 2.7, 1.6, s, c, 10.6); (i < 2 and f.arrow((5.9 + i * 3.3, y + .8), (6.5 + i * 3.3, y + .8)))
f.box(13.6, .9, 3.1, 2.8, 'HTTP:\nзапит іде,\nвідповідь\nповертається', 'b', 10.4); f.arrow((12.5, 3.4), (13.6, 3.4)); f.path([(15.1, .9), (15.1, .1), (2.75, .1), (2.75, 1.1), (3.2, 1.1)], INK, 1.2)
f.save('skrypty')
print('\n'.join(BAD) or 'figs ok')
