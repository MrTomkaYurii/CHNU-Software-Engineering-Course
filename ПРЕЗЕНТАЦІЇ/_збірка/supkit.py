# -*- coding: utf-8 -*-
"""Елементи для супроводу, документації й маркетингу: вікно за висотою тексту, матриця, воронка, стрічка фаз, таблиця-полотно
(додано з презентацією 17).

Окремий файл, щоб не змінювати решту набору: під час імпорту методи додаються до класу Slide.
У розділі презентації пишуть `from supkit import *`; усе з попередніх файлів теж доступне.
"""
import deckkit
from webkit import *
from patkit import *

def win(s, x, y, w, text, title=None, pt=16, k=1.19, **o):
    """Вікно термінала або файлу, висота якого точно за текстом. Рядок із «!» виділено. Повертає y нижнього краю."""
    ls = text.strip('\n').split('\n'); m = max(len(l.lstrip('!')) for l in ls)
    while pt > 11.5 and tw('0' * m, pt, mono=True) > w - .3: pt -= .25
    h = (.34 if title else 0) + len(ls) * pt * k / 72 + .24; s.term(x, y, w, h, text, title, pt=pt, **o); return y + h

def quad(s, x, y, w, h, cells, xs, ys, pt=17, lx=1.55, ly=.42, gap=.14):
    """Матриця 2 на 2. cells - [(назва, текст, колір)] рядками згори; xs - назви стовпців, ys - назви рядків ліворуч."""
    cw = (w - lx - gap) / 2; ch = (h - ly - gap) / 2
    for j, t in enumerate(xs): s.text(x + lx + j * (cw + gap), y, cw, ly - .06, t, 17, 'gray', True, 'c', 'm')
    for i, t in enumerate(ys): s.text(x, y + ly + i * (ch + gap), lx - .12, ch, t, 17, 'gray', True, 'r', 'm')
    r = []
    for i, (a, b, c) in enumerate(cells):
        cx, cy = x + lx + (i % 2) * (cw + gap), y + ly + (i // 2) * (ch + gap); r.append(BX(cx, cy, cw, ch))
        s.box(cx, cy, cw, ch, '', f=c + 'L' if c != 'white' else 'white', ln=c if c != 'white' else 'gray', shape='rect', lw=1.5)
        q = pt + 2
        while q > 14 and tw(a, q, True) > cw - .3: q -= .5
        s.text(cx + .14, cy + .1, cw - .28, .36, a, q, c if c not in ('white', 'gray') else 'navy', True); s.fit(cx + .14, cy + .5, cw - .28, ch - .58, b, pt)
    return r

def phases(s, x, y, w, items, h=.62, pt=16):
    """Стрічка фаз зі стрілок: items - [(назва, колір)]; темний колір дає білий текст."""
    n = len(items); k = w / n
    for i, (t, c) in enumerate(items): s.box(x + i * k, y, k + .1 if i < n - 1 else k, h, t, pt, c, None if c in deckkit.DARK else 'gray', 'white' if c in deckkit.DARK else 'navy', True, 'pent' if i == 0 else 'chev', minpt=12)
    return k

def funnel(s, cx, y, w, items, h=.62, gap=.13, pt=18, lab=2.6):
    """Воронка: items - [(назва, число, частка ширини 0..1, колір, примітка)]."""
    for i, (a, n, q, c, t) in enumerate(items):
        yy = y + i * (h + gap); ww = max(.7, w * q); s.box(cx - ww / 2, yy, ww, h, n, pt, c, None, 'white', True, 'rect', m=.02)
        s.text(cx - w / 2 - lab - .1, yy, lab, h, a, pt - 1, 'navy', True, 'r', 'm'); s.text(cx + w / 2 + .15, yy, 2.6, h, t, pt - 2, 'orange' if c == 'orange' else 'gray', c == 'orange', anchor='m')

def brace(s, x, y, w, t, up=False, pt=15, color='gray', d=.12):
    """Горизонтальна дужка з підписом: up - дужка над текстом схеми (підпис згори)."""
    q = -1 if up else 1; s.path([(x, y), (x, y + q * d), (x + w, y + q * d), (x + w, y)], color, 1.5, None); s.text(x - .3, y + d + .04 if not up else y - d - .34, w + .6, .3, t, pt, color, True, 'c')

def span(s, x1, x2, y, t, color='navy', pt=15, w=None):
    """Проміжок часу: двобічна стрілка з підписом угорі."""
    s.line(x1, y, x2, y, color, 1.75, 'triangle', 'triangle'); ww = w or max(x2 - x1, 1.6); s.text((x1 + x2) / 2 - ww / 2, y - .34, ww, .3, t, pt, color, True, 'c')

for _n, _f in dict(win=win, quad=quad, phases=phases, funnel=funnel, brace=brace, span=span).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
