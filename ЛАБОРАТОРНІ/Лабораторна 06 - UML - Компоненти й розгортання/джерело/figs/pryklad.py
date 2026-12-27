# -*- coding: utf-8 -*-
"""Приклад «Система замовлень»: компоненти й розгортання, перша й друга редакції.
Списки PORTY, REFS, ARTEF є даними рисунків; check.py звіряє їх із кодом лабораторної 8."""
from arch import *

PORTY = [('дані', [('IOrderRepository', 'OrderRepository'), ('IProductRepository', 'ProductRepository'), ('IEmployeeRepository', 'EmployeeRepository'), ('IStock', 'StockStore'), ('IUnitOfWork', 'ShopDbContext')]),
         ('зовнішні', [('IPaymentGateway', 'SimulatedBank'), ('INotifier', 'LogNotifier')]),
         ('безпека', [('IPasswordHasher', 'Pbkdf2PasswordHasher'), ('ITokenIssuer', 'JwtTokenIssuer'), ('IPickupCodeSource', 'RandomCodeSource')])]
REFS = [('Shop.Api', 'Shop.Application'), ('Shop.Api', 'Shop.Infrastructure'), ('Shop.Infrastructure', 'Shop.Application'), ('Shop.Application', 'Shop.Domain')]
THRU = [('Shop.Api', 'Shop.Domain'), ('Shop.Infrastructure', 'Shop.Domain')]
ARTEF = [('Shop.Api.dll', 'Shop.Api'), ('wwwroot', 'Shop.Api'), ('Shop.Application.dll', 'Shop.Application'), ('Shop.Infrastructure.dll', 'Shop.Infrastructure'), ('Shop.Domain.dll', 'Shop.Domain')]

def komp1():
    f = F(17, 9.6)
    s = comp(f, .2, 6.6, 3.7, 1.7, 'Сторінки', 'b'); c = comp(f, 6.4, 6.6, 3.9, 1.7, 'Служби', 'p'); d = comp(f, 12.9, 6.6, 3.8, 1.7, 'Дані', 'n')
    p = comp(f, 6.4, 2.9, 3.9, 1.7, 'Предметна область', 'g', size=10); q = comp(f, 12.9, 2.9, 3.8, 1.7, 'PostgreSQL', 'n'); b = comp(f, .2, 2.9, 3.7, 1.7, 'Банк', 'o'); m = comp(f, 6.4, .2, 3.9, 1.4, 'Пошта', 'b')
    dep(f, s.r(7.4), c.l(7.4)); dep(f, c.r(7.4), d.l(7.4)); dep(f, c.b(7.6), p.t(7.6)); dep(f, d.b(14.8), q.t(14.8))
    dep(f, s.t(2.0), (2.0, 9.1), (14.8, 9.1), d.t(14.8), t='каталог', at=(8.4, 9.1)); dep(f, p.l(3.75), b.r(3.75), t='повернути кошти', at=(5.15, 4.12), bg=None)
    dep(f, p.r(4.1), (11.5, 4.1), (11.5, 6.9), d.l(6.9), t='звільнити\nрезерв', at=(12.45, 5.85), bg=None); dep(f, d.b(13.4), (13.4, 5.2), (9.6, 5.2), p.t(9.6), t='замовлення', at=(12.55, 4.88), bg=None)
    prov(f, c.r(8.0), 'r', .75, 'IПошта', at=(11.6, 8.4)); req(f, m.r(.9), 'r', .85, 'IПошта', at=(11.45, .92), ha='left'); f.save('komp1')

def zalezhnosti():
    f = F(17, 9.6)
    a = comp(f, .3, 6.9, 5.0, 2.0, 'Shop.Api', 'b', ['сторінки, HTTP,', 'корінь збирання'], ic=True); i = comp(f, 11.6, 6.9, 5.0, 2.0, 'Shop.Infrastructure', 'n', ['база, банк, листи,', 'паролі, токени']); p = comp(f, 6.0, 3.8, 5.0, 2.0, 'Shop.Application', 'p', ['варіанти використання', 'й порти']); d = comp(f, 6.0, .3, 5.0, 2.0, 'Shop.Domain', 'g', ['правила', 'предметної області'])
    dep(f, a.r(8.2), i.l(8.2), t='лише Program.cs', at=(8.45, 8.55), bg=None); dep(f, a.b(3.4), (3.4, 5.1), p.l(5.1)); dep(f, i.b(13.6), (13.6, 5.1), p.r(5.1)); dep(f, p.b(), d.t())
    dep(f, a.b(1.4), (1.4, 1.3), d.l(1.3), col=OR, t='через Shop.Application', at=(1.6, 2.9), ha='left', bg=None); dep(f, i.b(15.5), (15.5, 1.3), d.r(1.3), col=OR)
    f.text(15.3, 2.9, 'через Shop.Application', 9, color=OR, ha='right'); f.save('zalezhnosti')

def komp2():
    f = F(17, 13.4); frame(f, 1.0, .15, 15.85, 13.1, '«component»  Система замовлень'); icon(f, 16.7, 13.1, GR)
    a = comp(f, 1.55, 6.1, 2.4, 4.0, 'Shop.Api', 'b', ['контролери,', 'сторінки,', 'фоновий', 'розклад'], va='top', size=10); p = comp(f, 5.25, 4.1, 2.85, 8.1, 'Shop.Application', 'p', va='top', size=9.4); i = comp(f, 12.3, 4.1, 4.3, 8.1, 'Shop.Infrastructure', 'n', va='top', size=10)
    d = comp(f, 5.6, .55, 5.6, 1.6, 'Shop.Domain', 'g', ['правила й стани замовлення'])
    port(f, 1.0, 8.2); prov(f, (.86, 8.2), 'l', .34); f.text(.5, 7.4, 'HTTP\nAPI', 9); f.line([1.14, 1.55], [8.2, 8.2], INK, 1.4)
    asm(f, a.r(8.2), p.l(8.2), 'ISender', at=(4.6, 8.65)); y = 10.75
    for g, L_ in PORTY:
        y0 = y
        for n, k in L_: asm(f, (8.24, y), (12.3, y), k=.85); f.text(9.78, y + .2, n, 9); f.text(12.45, y, k, 9, ha='left'); y -= .66
        h = y0 - y - .66; f.a.add_patch(Rectangle((7.96, y + .66 - .2), .28, h + .4, fc='white', ec=INK, lw=1.3, zorder=5)); f.text(7.85, y0 - h / 2, g, 9, ha='right'); y -= .16
    dep(f, p.b(6.9), d.t(6.9)); dep(f, a.b(2.75), (2.75, 1.35), d.l(1.35)); dep(f, i.b(14.4), (14.4, 1.35), d.r(1.35)); f.save('komp2')

def artefakty():
    f = F(17, 9.4); g = art(f, .2, .2, 7.0, 9.0, '', c='w')
    for o in f.texts[-2:]: o.remove()
    del f.texts[-2:]; f.text(3.6, 8.85, '«artifact»', 8.6); f.text(3.6, 8.45, 'shop-api:1.0', 11, True); K = {}; Y = [7.35, 5.95, 4.55, 3.15, 1.75]
    for n, y0, y1, c in (('Shop.Api', 5.4, 7.9, 'b'), ('Shop.Application', 4.0, 5.1, 'p'), ('Shop.Infrastructure', 2.6, 3.7, 'n'), ('Shop.Domain', 1.2, 2.3, 'g')): K[n] = comp(f, 11.9, y0, 4.9, y1 - y0, n, c, dy=-.05)
    for (n, k), y in zip(ARTEF, Y): q = art(f, .7, y - .55, 4.6, 1.1, n + (' (сторінки)' if n == 'wwwroot' else ''), c='g'); dep(f, q.r(), K[k].l(y)); f.text(9.5, y + .24, '«manifest»', 9)
    f.text(.75, .65, 'а також бібліотеки NuGet і appsettings.json', 9, color=GR, ha='left'); f.save('artefakty')

def rozh1():
    f = F(17, 7.6); t = node(f, .2, 2.6, 4.2, 3.2, 'Телефон', 'device'); s = node(f, 6.3, .6, 4.6, 5.6, 'Сервер', 'device'); q = node(f, 12.7, 2.6, 3.8, 3.2, 'PostgreSQL', 'device')
    comp(f, .65, 3.1, 3.3, 1.2, 'Сторінки', 'b')
    for n, y, c in (('Служби', 3.7, 'p'), ('Предметна область', 2.3, 'g'), ('Дані', .9, 'n')): comp(f, 6.7, y, 3.8, 1.2, n, c, size=9.6, dy=-.22)
    dep(f, t.r(4.0), s.l(4.0)); wire(f, s.r(4.0), q.l(4.0)); wire(f, (2.3, 6.08), (2.3, 7.2), (14.7, 7.2), (14.7, 6.08)); f.save('rozh1')

BR = ['index.html, order.html', 'staff.html, shop.js']
def rozhdev():
    f = F(17, 7.0); n = node(f, .2, .2, 16.3, 6.2, 'Ноутбук розробника', 'device')
    b = node(f, .7, 1.2, 4.2, 3.4, 'Браузер', 'executionEnvironment', 'b', lv=1); art(f, 1.0, 1.5, 3.6, 1.5, 'wwwroot', ['сторінки, shop.js'])
    e = node(f, 8.0, .6, 8.0, 4.4, '.NET 10', 'executionEnvironment', 'b', lv=1); art(f, 8.35, 1.0, 3.5, 2.6, 'Shop.Api.dll', ['Shop.Application.dll', 'Shop.Infrastructure.dll', 'Shop.Domain.dll']); art(f, 12.3, 1.55, 3.3, 1.5, 'shop.db', ['база SQLite'], c='o')
    wire(f, (4.9 + .28, 2.9), (8.0, 2.9), t='«HTTP»', at=(6.6, 3.2), bg=None); f.text(6.6, 2.55, 'порт 5080', 9); f.save('rozhdev')

def rozh2():
    f = F(17, 12.6); X = 5.9
    t = node(f, .2, 7.9, 3.9, 3.9, 'Телефон покупця', 'device', size=9.8); e1 = node(f, .45, 8.15, 3.35, 2.3, 'Браузер', 'executionEnvironment', 'b', d=.18, size=9.5, lv=1, ss=8.4); art(f, .6, 8.3, 3.05, .95, 'сторінки', size=9.3)
    k = node(f, .2, 2.7, 3.9, 3.9, "Комп'ютер на касі", 'device', size=9.8); e2 = node(f, .45, 2.95, 3.35, 2.3, 'Браузер', 'executionEnvironment', 'b', d=.18, size=9.5, lv=1, ss=8.4); art(f, .6, 3.1, 3.05, .95, 'staff.html', size=9.3)
    s = node(f, X, .2, 10.7, 11.9, 'Сервер', 'device'); g = node(f, X + .3, 2.6, 9.85, 8.25, 'Docker Engine', 'executionEnvironment', 'w', lv=1)
    a = node(f, X + .7, 4.0, 4.0, 5.2, 'api', 'executionEnvironment', 'b', lv=2); art(f, X + 1.0, 5.6, 3.4, 2.4, 'shop-api:1.0', ['чотири Shop.*.dll', 'wwwroot', 'слухає порт 8080']); 
    q = node(f, X + 6.0, 4.0, 3.6, 5.2, 'db', 'executionEnvironment', 'b', lv=2, ss=8.6); art(f, X + 6.2, 6.6, 3.2, 1.4, 'postgres:18', size=9.8); art(f, X + 6.2, 4.7, 3.2, 1.4, 'схема shop', ['таблиці замовлень'])
    v = art(f, X + 6.0, .5, 3.6, 1.5, 'том db-data', ['файли бази'], c='o'); dep(f, q.b(X + 7.8), v.t(X + 7.8)); f.text(X + 7.6, 3.0, 'дані', 9, ha='right')
    u = art(f, X + .7, .5, 4.7, 1.75, 'compose.yaml, .env', ['Database__Provider = Postgres', 'Jwt__Key = …'], c='o', st='deployment spec', size=9.6); dep(f, u.t(X + 2.4), (X + 2.4, 5.6))
    wire(f, (4.38, 9.6), (5.1, 9.6), (5.1, 7.4), (a.x, 7.4)); wire(f, (4.38, 4.6), (5.1, 4.6), (5.1, 6.7), (a.x, 6.7)); f.text(4.55, 9.9, '*', 11); f.text(4.55, 4.9, '*', 11)
    f.text(4.95, 7.4, '«HTTP»\n5080→8080', 8.8, ha='right'); wire(f, (a.X + .28, 6.3), (q.x, 6.3), ); f.text((a.X + .28 + q.x) / 2, 6.62, 'TCP', 9); f.text((a.X + .28 + q.x) / 2, 5.98, '5432', 9)
    f.save('rozh2')

def rozh3():
    f = F(17, 9.0); X = (.1, 3.95, 8.75, 13.4); W = (2.3, 3.3, 3.3, 3.3); E = 'executionEnvironment'
    t = node(f, X[0], 3.4, W[0], 2.6, 'Телефон, каса', 'device', size=8.4); art(f, .2, 3.6, 2.1, .95, 'сторінки', size=9)
    b = node(f, X[1], 3.4, W[1], 2.6, 'Балансувальник', E, 'b', size=9.6, ss=8.1); a = node(f, X[2], 3.4, W[2], 2.6, 'api', E, 'b', ss=8.1); art(f, X[2] + .25, 3.6, 2.8, .95, 'shop-api:1.0', size=9)
    q = node(f, X[3], 3.4, W[3], 2.6, 'db', E, 'b', ss=8.1); art(f, X[3] + .25, 3.6, 2.8, .95, 'схема shop', size=9)
    k = node(f, 4.9, .2, 3.3, 1.5, 'Банк-партнер', 'device', 'o', size=9.8); m = node(f, 12.6, .2, 3.6, 1.5, 'Поштовий сервер', 'device', 'o', size=9.8)
    for p, r, u, v in ((t, b, '«HTTPS»', '443'), (b, a, '«HTTP»', '8080'), (a, q, 'TCP', '5432')): wire(f, (p.X + .28, 4.9), r.l(4.9)); x = (p.X + .28 + r.x) / 2; f.text(x, 5.17, u, 8.2); f.text(x, 4.62, v, 9)
    f.text(2.85, 5.75, '*', 11); f.text(8.35, 5.7, '2..3', 9.5, True, OR)
    wire(f, (1.2, 3.4), (1.2, .95), k.l(.95)); f.text(3.0, 1.45, '«HTTPS»\nсторінка оплати', 8.8)
    wire(f, (5.4, 3.4), (5.4, 1.98)); f.text(5.25, 2.75, '«HTTPS»\nрезультат оплати', 8.8, ha='right'); wire(f, (9.4, 3.4), (9.4, 2.3), (7.6, 2.3), (7.6, 1.98)); f.text(9.55, 2.65, '«HTTPS»\nпочати, повернути', 8.8, ha='left'); wire(f, (13.0 - 1.4, 3.4), (11.6, 3.2), (14.4, 3.2), (14.4, 1.98)); f.text(14.55, 2.6, '«SMTP»', 8.8, ha='left')
    f.text(10.4, 8.6, 'Без чого покупець не оформить замовлення', 9.8, True, NAVY); y = 7.35
    for i, t_, w in ((1, 'балансувальник', 'A'), (2, 'хоча б одна копія', '1 − (1 − A)²'), (3, 'база', 'A')): x = X[i] + W[i] / 2; f.text(x, y + .45, t_, 9.2); f.text(x, y, w, 10.5, True, OR)
    f.text(8.0, y, '×', 13, True, OR); f.text(12.7, y, '×', 13, True, OR); f.line([4.15, 16.7], [6.8, 6.8], GR, .8, True); f.save('rozh3')

if __name__ == '__main__':
    import sys
    for n in ('komp1', 'zalezhnosti', 'komp2', 'artefakty', 'rozh1', 'rozhdev', 'rozh2', 'rozh3'): globals()[n]()
    print(*L.BAD, sep='\n')
