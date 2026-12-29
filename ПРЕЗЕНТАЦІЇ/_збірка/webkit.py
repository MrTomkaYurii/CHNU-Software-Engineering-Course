# -*- coding: utf-8 -*-
"""Елементи для тестів інтерфейсу: вікно браузера, дерево документа, смуги часу, курсор (додано з презентацією 13).

Окремий файл, щоб не змінювати решту набору: під час імпорту методи додаються до класу Slide.
У розділі презентації пишуть `from webkit import *`; усе з попередніх файлів теж доступне.
"""
from unitkit import *

def browser(s, x, y, w, h, url='', pt=14, f='white'):
    """Вікно браузера: смуга з трьома кружками й адресою. Повертає внутрішній прямокутник для вмісту."""
    s.box(x, y, w, h, '', f=f, ln='gray', shape='rect', lw=1.25); s.box(x, y, w, .36, '', f='grayL', ln='gray', shape='rect', lw=1.25)
    for i in range(3): s.box(x + .1 + i * .17, y + .13, .1, .1, '', f='gray', ln=None, shape='oval')
    s.box(x + .7, y + .06, w - .8, .24, '', f='white', ln='line', shape='rect'); s.text(x + .78, y + .04, w - .95, .28, url, pt, 'gray', anchor='m')
    return BX(x, y + .36, w, h - .36)

def ptr(s, x, y, k=.34, color='orange'):
    """Вказівник миші; (x, y) - його вістря."""
    q = [(0, 0), (0, .82), (.2, .65), (.33, .96), (.47, .9), (.34, .6), (.6, .58), (0, 0)]
    return s.path([(x + a * k, y + b * k) for a, b in q], 'white', 1, None, closed=True, f=color)

def dom(s, nodes, edges, h=.4, pt=15, color='gray'):
    """Дерево документа: nodes - {ключ: (центр x, верх y, ширина, текст, колір)}; edges - 'a:b,c d:e'. Повертає {ключ: BX}."""
    r = {k: BX(v[0] - v[2] / 2, v[1], v[2], h) for k, v in nodes.items()}
    for g in edges.split():
        a, bs = g.split(':')
        for b in bs.split(','):
            (x1, y1), (x2, y2) = r[a].b(), r[b].t(); m = y1 + (y2 - y1) / 2
            s.path([(x1, y1), (x1, m), (x2, m), (x2, y2)] if abs(x1 - x2) > .02 else [(x1, y1), (x2, y2)], color, 1.5, None)
    for k, v in nodes.items():
        c = v[4]; full = c.endswith('!'); c = c.rstrip('!')
        s.box(r[k].x, r[k].y, v[2], h, v[3], pt, c if full else 'white' if c == 'white' else c + 'L', None if full else 'gray' if c == 'white' else c, 'white' if full else 'ink', full, 'rect', lw=1.25, m=.04, minpt=11.5)
    return r

def bars(s, x, y, w, rows, span, unit=' с', lab=1.9, rh=.5, pt=15, mark=None):
    """Смуги на шкалі часу: rows - [(назва, [(від, до, колір, текст)])], span - (від, до, крок); mark - (час, підпис). Повертає px."""
    a, b, st = span; x0 = x + lab; k = (w - lab) / (b - a); px = lambda t: x0 + (t - a) * k; H_ = len(rows) * rh
    n = int(round((b - a) / st))
    for i in range(n + 1):
        t = a + i * st; s.line(px(t), y, px(t), y + H_ + .06, 'line', 1, None); q = f'{t:g}'.replace('.', ','); s.text(px(t) - (1.0 if i == n else .5), y + H_ + .08, 1.0, .28, q + (unit if i in (0, n) else ''), 14, 'gray', align='r' if i == n else 'c')
    for i, (nm, bs) in enumerate(rows):
        yy = y + i * rh; s.text(x, yy, lab - .12, rh, nm, pt, 'navy', True, 'r', 'm')
        for p, q, c, t in bs: s.box(px(p), yy + (g := .07 if rh > .45 else .03), (q - p) * k, rh - 2 * g, t, pt - 1, c + 'L', c, 'ink', shape='rect', lw=1.25, m=.02, minpt=11)
    if mark: s.line(px(mark[0]), y - .08, px(mark[0]), y + H_ + .06, 'green', 2, None, dash='dash'); s.text(px(mark[0]) - 1.6, y - .4, 3.2, .3, mark[1], 14, 'green', True, 'c')
    return px

for _n, _f in dict(browser=browser, ptr=ptr, dom=dom, bars=bars).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
