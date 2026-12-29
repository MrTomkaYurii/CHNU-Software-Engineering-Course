# -*- coding: utf-8 -*-
"""Елементи для контейнерів і Kubernetes: шари, контейнер, Pod, вузол, шкала часу зі смугами (додано з презентацією 15).

Окремий файл, інші файли набору не змінено: під час імпорту методи додаються до класу Slide.
У розділі презентації пишуть `from dockkit import *`; усе з попередніх файлів теж доступне.
"""
import deckkit
from testkit import *

def layers(s, x, y, w, items, h=.5, gap=.07, pt=16, rw=None):
    """Стос шарів згори вниз. items - [(ліворуч, праворуч, колір)], колір 'blue', 'gray', 'green', 'orange' або 'white'.
    rw - назва шару запису над образом (штрихова рамка). Повертає список BX, перший - шар запису, якщо він є."""
    r = []
    if rw: s.box(x, y, w, h, rw, pt, 'orangeL', 'orange', 'navy', True, 'rect', dash='dash', lw=1.5); r.append(BX(x, y, w, h)); y += h + gap * 1.6
    for a, b, c in items:
        s.box(x, y, w, h, '', f=c + 'L' if c != 'white' else 'white', ln=c if c != 'white' else 'gray', lw=1.25, shape='rect')
        k = tw(re.sub(r'\*\*|__|`', '', b), pt, '**' in b, '`' in b) + .15 if b else 0
        s.fit(x + .14, y, w - .28 - k, h, a, pt, minpt=12, anchor='m')
        if b: s.text(x + w - k - .12, y, k, h, b, pt, 'navy', align='r', anchor='m')
        r.append(BX(x, y, w, h)); y += h + gap
    return r

def cont(s, x, y, w, h, name, text='', c='blue', pt=16, tpt=14.5, dash=None):
    """Контейнер: рамка з кольоровим заголовком і рядками під ним."""
    s.box(x, y, w, h, '', f='white', ln=c, lw=1.5, shape='rect', dash=dash); s.box(x, y, w, .4, name, pt, c, None, 'white', True, 'rect', m=.05, minpt=12)
    if text: s.fit(x + .1, y + .44, w - .2, h - .5, text, tpt, minpt=12, align='c', anchor='m')
    return BX(x, y, w, h)

def pod(s, x, y, w, h, name, sub='', c='blue', pt=15, bad=False):
    """Pod: світла округла рамка; bad - неготовий або той, що зникає (штрихова)."""
    s.box(x, y, w, h, f'**{name}**' + (f'\n{sub}' if sub else ''), pt, c + 'L' if c != 'white' else 'white', c if c != 'white' else 'gray', 'navy', lw=1.75, r=.16, dash='dash' if bad else None, m=.05, minpt=12)
    return BX(x, y, w, h)

def bars(s, x, y, w, rows, end, lab=1.8, rh=.62, pt=15, ticks=(), unit='', marks=()):
    """Смуги на неперервній шкалі часу. rows - [(назва, [(від, до, підпис, заливка)])], end - кінець шкали,
    ticks - [(час, підпис)] під віссю, marks - часи вертикальних штрихових ліній. Повертає перерахунок часу в дюйми."""
    gx = x + lab; k = (w - lab) / end; px = lambda t: gx + t * k; yb = y + rh * len(rows) + .06
    for t in marks: s.line(px(t), y - .08, px(t), yb, 'gray', 1, None, dash='dash')
    for i, (n, bs) in enumerate(rows):
        yy = y + i * rh; s.text(x, yy, lab - .12, rh - .12, n, pt, 'navy', True, anchor='m')
        for a, b, t, f in bs:
            dark = f in deckkit.DARK; s.box(px(a) + .01, yy, (b - a) * k - .02, rh - .12, t, pt - .5, f, None if dark else {'L': f[:-1], 'M': f[:-1]}.get(f[-1], 'gray'), 'white' if dark else 'ink', shape='rect', m=.03, minpt=11.5)
    s.line(gx, yb, x + w + .1, yb, 'navy', 1.75)
    for t, a in ticks: s.text(px(t) - .75, yb + .05, 1.5, .3 * (1 + a.count('\n')), a, 14, 'gray', align='c')
    if unit: s.text(x, yb - .02, lab - .12, .3, unit, 14, 'gray')
    return px

def win(s, x, y, w, text, title=None, pt=16, **k):
    """Вікно термінала або файлу, висота якого точно за текстом. Повертає y нижнього краю."""
    ls = text.strip('\n').split('\n'); m = max(len(l.lstrip('!')) for l in ls)
    while pt > 11.5 and tw('0' * m, pt, mono=True) > w - .3: pt -= .25
    h = (.34 if title else 0) + len(ls) * pt * 1.19 / 72 + .24; s.term(x, y, w, h, text, title, pt=pt, **k); return y + h

for _n, _f in dict(win=win, layers=layers, cont=cont, pod=pod, bars=bars).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
