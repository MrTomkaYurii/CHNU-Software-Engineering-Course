# -*- coding: utf-8 -*-
import sys
"""Діаграми класів прикладу та об'єктів: kl1 (поняття), kl2 (каталог), kl3 (перша редакція), kl4 (друга), obiekty."""
from uml import *
L.OUT = os.path.join(H, '..', '..', 'рисунки')

def zamovlennia(name, H, order_at, order_op, oplata, kasyr, row, tovar, zal, mag, zmina=None, enum=True, od=None, dep=True):
    """великі координати спільні для трьох редакцій: ліворуч люди й гроші, посередині замовлення, праворуч товар"""
    f = F(17, H); T = H - .1; W = 5.7; X = 5.7
    o = cls(f, X, T, W, 'Замовлення', order_at, order_op, c='b')
    d = cls(f, .1, T, 4.0, 'Одержувач', od, c='g')
    yo = d.cy; rel(f, d.r(yo), o.l(yo), start='', end='comp'); lab(f, 4.32, yo + .25, '1'); lab(f, 5.05, yo + .3, '1')
    p = cls(f, .1, d.y - .65, 4.0, 'Оплата', *oplata, c='g'); yp = p.Y - .9; rel(f, p.r(yp), o.l(yp), end='comp'); lab(f, 4.5, yp + .25, '0..*'); lab(f, 5.05, yp + .3, '1')
    r = cls(f, 12.9, T, 4.0, 'РядокЗамовлення', *row, c='b'); yr = r.cy; rel(f, r.l(yr), o.r(yr), end='comp'); lab(f, 12.45, yr + .27, '1..50', bg=None); lab(f, 11.65, yr - .34, '1', bg=None)
    t = cls(f, 12.9, r.y - 1.0, 4.0, 'Товар', *tovar, c='g'); rel(f, r.b(15), t.t(15), end='open'); lab(f, 14.55, r.y - .25, '0..*'); lab(f, 15.3, t.Y + .28, '1'); 
    z = cls(f, 12.9, t.y - 1.0, 4.0, 'Залишок', *zal, c='g'); rel(f, z.t(15), t.b(15)); lab(f, 15.3, t.y - .28, '1'); lab(f, 15.45, z.Y + .25, '0..*')
    return f, o, d, p, r, t, z

def nyz(f, o, z, ky, my, kop=None, mag=None, use=False, zm=None):
    """низ діаграми: касир, магазин, два зв'язки касира із замовленням"""
    k = cls(f, .1, ky, 4.0, 'Касир', None, kop, c='o'); m = cls(f, 7.9, my, 3.6, 'Магазин', mag, c='g')
    y1 = k.Y + .75; rel(f, (1.5, k.Y), (1.5, y1), (6.4, y1), (6.4, o.y)); lab(f, 3.3, y1 + .24, 'збирає', bg=None); lab(f, 1.95, k.Y + .24, '0..1', bg=None); lab(f, 6.05, o.y - .26, '0..*', bg=None)
    y2 = k.cy; rel(f, k.r(y2), (7.2, y2), (7.2, o.y)); lab(f, 5.7, y2 + .24, 'видає', bg=None); lab(f, 4.5, y2 - .28, '0..1', bg=None); lab(f, 7.58, o.y - .26, '0..*', bg=None)
    rel(f, m.t(9.0), (9.0, o.y)); lab(f, 9.2, m.Y + .24, '1', bg=None); lab(f, 9.4, o.y - .26, '0..*', bg=None); lab(f, 9.18, (m.Y + o.y) / 2 - .05, 'місце видачі', 9.2, ha='left', bg=None)
    ym = max(m.y, z.y) + .45; 
    if ym < min(m.Y, z.Y): rel(f, m.r(ym), z.l(ym)); lab(f, 11.7, ym + .24, '1', bg=None); lab(f, 12.55, ym + .24, '0..*', bg=None)
    else: rel(f, m.r(), (15, m.cy), z.b(15)); lab(f, 11.7, m.cy + .24, '1', bg=None); lab(f, 15.42, z.y - .26, '0..*', bg=None)
    if use: yu = max(z.y, o.y) + .4 if z.Y > o.y + .6 else z.Y - .45; rel(f, *([o.r(yu)] if yu > o.y else [(10.9, o.y), (10.9, yu)]), z.l(yu), end='open', dash=True); lab(f, 12.1, yu + .25, '«use»', 9, bg=None)
    if zm: q = cls(f, .1, k.y - .95, 4.0, *zm, c='g'); rel(f, k.b(1.5), q.t(1.5)); lab(f, 1.7, k.y - .24, '1', bg=None); lab(f, 1.9, q.Y + .24, '0..*', bg=None)
    return k, m

# ---- 1 поняття
f, o, d, p, r, t, z = zamovlennia('kl1', 9.9, ['номер', 'оформлено', 'стан', 'резерв до', 'код видачі', 'хибних спроб', 'видано'], None, (['номер операції', 'сума', 'час', 'результат'],), None, (['кількість', 'ціна'],), (['артикул', 'назва', 'ціна'],), (['кількість', 'оновлено'],), None, od=["ім'я", 'телефон', 'пошта'])
nyz(f, o, z, 1.5, 3.2, mag=['код', 'адреса']); f.save('kl1')

# ---- 3 перша редакція з операціями
f, o, d, p, r, t, z = zamovlennia('kl3', 16.2, ['- номер: String {readOnly}', '- оформлено: DateTime {readOnly}', '- стан: СтанЗамовлення', '- резервДо: DateTime', '- кодВидачі: String [0..1]', '- хибнихСпроб: Integer = 0', '- видано: DateTime [0..1]', '/ сума: Money'],
  ['+ зарахуватиОплату(о: Оплата)', '+ позначитиГотовим(к: Касир)', '+ видати(код: String)', '+ скасувати()', '+ повернути()', '- створитиКод()', '- звільнитиРезерв()'], (['- номерОперації: String', '- сума: Money', '- час: DateTime', '- схвалено: Boolean'],), None,
  (['- кількість: Integer', '- ціна: Money {readOnly}'], ['+ вартість(): Money']), (['- артикул: String', '- назва: String', '- ціна: Money'], ['+ змінитиЦіну(…)']), (['- кількість: Integer', '- оновлено: DateTime'], ['+ зарезервувати(к)', '+ звільнити(к)', '+ наявність()']), None, od=["- ім'я: String", '- телефон: String', '- пошта: String'])
k, m = nyz(f, o, z, 1.9, 5.0, ['+ дозволено(д: Дія)'], ['- код: String', '- адреса: String'], True)
e = cls(f, 7.9, m.y - .3, 9.0, 'СтанЗамовлення', ['оформлене, оплачене, готове, видане,', 'скасоване, повернене'], st='enumeration', c='p') ; f.save('kl3')

# ---- 4 друга редакція: нове виділено
N = lambda *a: [(x, 'n') for x in a]
f, o, d, p, r, t, z = zamovlennia('kl4', 20.4, ['- номер: String {readOnly}', '- оформлено: DateTime {readOnly}', '- стан: СтанЗамовлення', '- резервДо: DateTime', '- кодВидачі: String [0..1]', '- видано: DateTime [0..1]', '/ сума: Money'] + N('/ повернутиДо: Date [0..1]'),
  ['+ зарахуватиОплату(о: Оплата)'] + N('+ закріпити(к: Касир)') + ['+ позначитиГотовим(к: Касир)'] + N('+ видати(к: Касир)') + ['+ скасувати()'] + N('+ повернути(р: РядокЗамовлення,', '      к: Integer)', '+ перевіритиСтрок(зараз)') + ['- створитиКод()', '- звільнитиРезерв()'] + N('- додатиДоЗалишку(р, к)', '- повернутиКошти(с: Money)', '- повернутиЗайву(о: Оплата)', '- повідомити()'),
  (['- номерОперації: String', '- сума: Money', '- час: DateTime', '- схвалено: Boolean'] + N('- повернено: Money = 0'), N('+ повернути(с: Money)')), None,
  (['- кількість: Integer', '- ціна: Money {readOnly}'] + N('- повернуто: Integer = 0'), ['+ вартість(): Money'] + N('+ прийняти(к: Integer)')), (['- артикул: String', '- назва: String', '- ціна: Money'], ['+ змінитиЦіну(…)']), (['- кількість: Integer', '- оновлено: DateTime'], ['+ зарезервувати(к)', '+ звільнити(к)', '+ наявність()']), None, od=["- ім'я: String", '- телефон: String', '- пошта: String'])
nyz(f, o, z, 7.4, 6.2, ['+ дозволено(д: Дія)'], ['- код: String', '- адреса: String'], True, ('Зміна', N('- початок: DateTime', '- кінець: DateTime [0..1]', '- хибніКоди: Integer = 0'), N('+ хибнийКод()', '+ вірнийКод()', '+ кодиДіють(): Boolean')))
note(f, 7.0, .3, 9.9, 1.7, 'Зміну додано разом з усіма її рядками. Перелік СтанЗамовлення не змінився, тому тут його не показано. З «Замовлення» вилучено хибнихСпроб і видати(код).'); f.save('kl4')

# ---- 5 знімок об'єктів
f = F(17, 7.4); T = 7.3
o = cls(f, 5.9, T, 5.0, 'з1042 : Замовлення', ['номер = "1042"', 'стан = готове', 'кодВидачі = "7315"', 'сума = 145'], ul=True)
d = cls(f, .1, T, 4.4, ' : Одержувач'.strip(), ["ім'я = \"Олена\""], c='g', ul=True); p = cls(f, .1, 5.0, 4.4, 'п1 : Оплата', ['сума = 145', 'схвалено = false'], c='g', ul=True); q = cls(f, .1, 2.4, 4.4, 'п2 : Оплата', ['сума = 145', 'схвалено = true'], c='g', ul=True)
rel(f, d.r(6.7), o.l(6.7)); rel(f, p.r(5.2 - .6), (5.2, 4.6), (5.2, 5.3), o.l(5.3)); rel(f, q.r(1.6), (5.5, 1.6), (5.5, 4.95), o.l(4.95))
r = cls(f, 12.4, T, 4.5, ' : РядокЗамовлення'.strip(), ['кількість = 1', 'ціна = 145'], ul=True); rel(f, o.r(6.6), r.l(6.6))
t = cls(f, 12.4, 4.7, 4.5, 'чашка : Товар', ['ціна = 160'], c='g', ul=True); rel(f, r.b(14.6), t.t(14.6)); z = cls(f, 12.4, 2.3, 4.5, ' : Залишок'.strip(), ['кількість = 2'], c='g', ul=True); rel(f, t.b(14.6), z.t(14.6))
m = cls(f, 6.6, 2.3, 4.0, 'центр : Магазин', ['адреса = …'], c='g', ul=True); rel(f, m.t(8.6), (8.6, o.y)); rel(f, m.r(1.6), z.l(1.6)); f.save('obiekty')

# ---- 2 каталог і люди
def katalog(name, full):
    A = (lambda a, o: (a, o)) if full else (lambda a, o: ([x.split(':')[0][2:] for x in a] or None, None))
    f = F(17, 11.3 if full else 8.2); T = f.h - .1; g = .85 if full else .95
    kt = cls(f, .1, T, 3.2, 'Категорія', *A(['- назва: String'], None), c='g'); t = cls(f, 4.9, T, 6.2, 'Товар', *A(['- артикул: String {readOnly}', '- назва: String', '- ціна: Money'], ['+ змінитиЦіну(нова: Money,', '      хто: Менеджер)']), c='g')
    y = kt.cy; rel(f, t.l(y), kt.r(y), end='agg'); lab(f, 4.0, y + .3, '0..*'); lab(f, 4.5, y - .28, '0..*')
    zc = cls(f, 12.2, T, 4.7, 'ЗмінаЦіни', *A(['- стараЦіна: Money', '- час: DateTime'], None), c='g'); y = zc.cy; rel(f, zc.l(y), t.r(y), end='comp'); lab(f, 11.83, y + .27, '0..*'); lab(f, 11.35, y - .32, '1')
    z = cls(f, 4.9, t.y - g, 6.2, 'Залишок', *A(['- кількість: Integer', '- оновлено: DateTime'], ['+ зарезервувати(к: Integer)', '+ звільнити(к: Integer)', '+ наявність(): Наявність']), c='g'); rel(f, z.t(8), t.b(8)); lab(f, 8.3, t.y - .24, '1'); lab(f, 8.45, z.Y + .24, '0..*')
    m = cls(f, 4.9, z.y - g, 6.2, 'Магазин', *A(['- код: String {readOnly}', '- адреса: String'], ['+ оновитиЗалишки(ф: ФайлЗалишків)']), c='g'); rel(f, m.t(8), z.b(8)); lab(f, 8.3, m.Y + .24, '1'); lab(f, 8.45, z.y - .24, '0..*')
    op = ['+ дозволено(д: Дія): Boolean'] if full else None
    me = cls(f, 12.2, zc.y - g, 4.7, 'Менеджер', None, op, c='o'); rel(f, me.t(14.6), zc.b(14.6)); lab(f, 14.9, me.Y + .22, '1'); lab(f, 15.05, zc.y - .24, '0..*'); lab(f, 13.6, (me.Y + zc.y) / 2, 'змінив', 9.2)
    pr = cls(f, 12.2, me.y - .95, 4.7, 'Працівник', *A(['- логін: String'], [('+ дозволено(д: Дія): Boolean', 'i')]), c='o', it=True); rel(f, me.b(14.6), pr.t(14.6), end='gen')
    ka = cls(f, 12.2, pr.y - .95, 4.7, 'Касир', None, op, c='o'); rel(f, ka.t(14.6), pr.b(14.6), end='gen'); lab(f, 16.88, pr.y - .45, '{complete,\ndisjoint}', 8.8, ha='right')
    y = (max(m.y, pr.y) + min(m.Y, pr.Y)) / 2 if min(m.Y, pr.Y) - max(m.y, pr.y) > .5 else None
    if y: rel(f, pr.l(y), m.r(y))
    else: y = pr.cy; rel(f, pr.l(y), (11.65, y), (11.65, m.Y - .4), m.r(m.Y - .4))
    lab(f, 11.85, y + .27, '0..*', bg=None); lab(f, 11.3, m.Y - .68, '1', bg=None)
    if full: fz = cls(f, .1, m.Y - .05, 3.3, 'ФайлЗалишків', ['- час: DateTime'], ['+ прочитати()'], c='n'); rel(f, m.l(fz.cy), fz.r(), end='open', dash=True); lab(f, 4.15, fz.cy + .28, '«use»', 9)
    f.save(name)
katalog('kl2', False); katalog('kl2op', True)
print(*L.BAD, sep='\n')
