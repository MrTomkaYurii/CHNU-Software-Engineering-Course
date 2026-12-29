# -*- coding: utf-8 -*-
"""Елементи архітектурних схем: C4, черги, шестикутник, кільця (додано з презентацією 09).

Окремий файл, щоб не змінювати deckkit.py: під час імпорту методи додаються до класу Slide.
У розділі презентації досить написати `from archkit import *`; усе з deckkit теж стане доступним.
"""
import math, re
import deckkit
from deckkit import *

def _strip(t): return re.sub(r'\*\*|__|`', '', t)

def _three(s, x, y, w, h, name, typ, desc, pt, col):
    """Три написи один під одним: ім'я, [вид: технологія], обов'язок. Кегль спільний, зменшується до 11."""
    while True:
        a = deckkit.nlines2(name, w, pt, True) * lh(pt); b = deckkit.nlines2(typ, w, pt - 2, False) * lh(pt - 2) if typ else 0; c = deckkit.nlines2(desc, w, pt - 1, False) * lh(pt - 1) + .04 if desc else 0
        wide = any(tw(q, pt, True) > w for q in _strip(name).split()) or any(tw(q, pt - 1) > w for q in _strip(desc).split())
        if (a + b + c <= h and not wide) or pt <= 13: break
        pt -= .5
    if a + b + c > h + .04 or wide: s.warn(f'C4 «{name}» не вміщується: {a + b + c:.2f} > {h:.2f}')
    yy = y + (h - a - b - c) / 2
    s.text(x, yy, w, a, name, pt, col, True, 'c')
    if typ: s.text(x, yy + a, w, b, typ, pt - 2, col, align='c')
    if desc: s.text(x, yy + a + b + .04, w, c - .04, desc, pt - 1, col, align='c')

def c4(s, x, y, w, h, name, typ='', desc='', kind='in', pt=16):
    """Елемент C4. kind: 'in' наша система або контейнер, 'comp' компонент, 'ext' чужа система, 'db' сховище, 'hot' виділений."""
    f, ln, col = {'in': ('blue', None, 'white'), 'comp': ('blueL', 'blue', 'navy'), 'ext': ('grayL', 'gray', 'ink'), 'db': ('blueL', 'blue', 'navy'), 'hot': ('orangeL', 'orange', 'ink')}[kind]
    s.box(x, y, w, h, '', f=f, ln=ln, lw=1.5, shape='cyl' if kind == 'db' else 'round', r=.1); d = min(.22, h * .2) if kind == 'db' else 0
    _three(s, x + .06, y + .03 + d, w - .12, h - .06 - d, name, f'[{typ}]' if typ else '', desc, pt, col); return BX(x, y, w, h)

def c4p(s, x, y, w, name, desc='', h=.72, pt=15):
    """Людина C4: голова й тулуб. y - верх голови; повертає межі тулуба."""
    r = .19; s.box(x + w / 2 - r, y, 2 * r, 2 * r, '', f='navy', ln=None, shape='oval'); yy = y + 2 * r - .06
    s.box(x, yy, w, h, '', f='navy', ln=None, r=.12); _three(s, x + .05, yy + .03, w - .1, h - .06, name, '', desc, pt, 'white'); return BX(x, yy, w, h)

def c4b(s, x, y, w, h, name, typ='', pt=14, top=False):
    """Межа системи або контейнера: штрихова рамка з назвою в куті."""
    s.box(x, y, w, h, '', f=None, ln='gray', lw=1.5, dash='dash', shape='rect'); s.text(x + .1, y + .04 if top else y + h - .31, w - .2, .28, f'**{name}**' + (f' [{typ}]' if typ else ''), pt, 'gray')

def c4r(s, pts, t='', at=None, pt=14, color='gray', w=None):
    """Зв'язок C4: штрихова одностороння стрілка, підпис із дієсловом і протоколом."""
    return s.arr(pts, t, at, color, pt, 1.75, dash='dash', tc='ink' if color == 'gray' else color, lw=w)

def queue(s, x, y, w, h, n=5, full=0, f='orangeL', ln='orange', t='', pt=14):
    """Черга або розділ журналу: рядок із n клітинок, full перших (з правого боку) заповнено."""
    k = w / n
    for i in range(n): s.box(x + i * k, y, k, h, '', f=f if i >= n - full else 'white', ln=ln, lw=1.25, shape='rect')
    if t: s.text(x - .4, y - .3, w + .8, .28, t, pt, 'gray', align='c')
    return BX(x, y, w, h)

def db(s, x, y, w, h, t, pt=15, f='blueL', ln='blue', color='ink'):
    """Сховище: циліндр із підписом."""
    s.box(x, y, w, h, '', f=f, ln=ln, lw=1.5, shape='cyl'); k = min(.2, h * .22); s.fit(x + .05, y + k, w - .1, h - k - .02, t, pt, minpt=12, color=color, align='c', anchor='m'); return BX(x, y, w, h)

def hexa(s, x, y, w, h, f='blueL', ln='blue', k=.24):
    """Шестикутник із пласкими верхом і низом; k - частка ширини на скіс. Повертає точки лівої та правої граней."""
    q = w * k; s.path([(x + q, y), (x + w - q, y), (x + w, y + h / 2), (x + w - q, y + h), (x + q, y + h), (x, y + h / 2)], ln, 2, None, closed=True, f=f)
    L = lambda u: (x + q * abs(1 - 2 * u), y + h * u); R = lambda u: (x + w - q * abs(1 - 2 * u), y + h * u); return L, R

def rings(s, cx, cy, items, pt=15):
    """Кільця: items - [(радіус, назва, заливка, контур)] ззовні досередини; назва стоїть у верхній частині кільця."""
    for i, (r, t, f, ln) in enumerate(items):
        s.box(cx - r, cy - r, 2 * r, 2 * r, '', f=f, ln=ln, lw=1.75, shape='oval'); r2 = items[i + 1][0] if i + 1 < len(items) else 0
        if r2: s.text(cx - r, cy - (r + r2) / 2 - .15, 2 * r, .3, t, pt, 'navy', True, 'c', 'm')
        else: s.text(cx - r, cy - .3, 2 * r, .6, t, pt, 'navy', True, 'c', 'm')

def num(s, x, y, n, color='orange', r=.15): return s.box(x - r, y - r, 2 * r, 2 * r, str(n), 13.5, color, None, 'white', True, 'oval', m=0)

def panel(s, x, y, w, h, t='', pt=17, color='navy', f='white'):
    """Рамка схеми із заголовком угорі."""
    s.box(x, y, w, h, '', f=f, shape='rect')
    if t: s.text(x + .12, y + .06, w - .24, .34, t, pt, color, True)

def tile(s, x, y, w, h, t, c='blue', pt=15, bold=True, **k):
    """Прямокутник-модуль: світла заливка і контур одного кольору."""
    return s.box(x, y, w, h, t, pt, c + 'L' if c != 'white' else 'white', c if c != 'white' else 'gray', 'navy' if bold else 'ink', bold, 'rect', lw=1.5, minpt=12, m=.05, **k)

for _n, _f in dict(c4=c4, c4p=c4p, c4b=c4b, c4r=c4r, queue=queue, db=db, hexa=hexa, rings=rings, num=num, panel=panel, tile=tile).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
