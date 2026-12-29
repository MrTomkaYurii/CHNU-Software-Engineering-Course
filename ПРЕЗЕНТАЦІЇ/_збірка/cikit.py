# -*- coding: utf-8 -*-
"""Елементи для конвеєрів і розгортання: завдання, стадії, копії програми, файл із номерами (додано з презентацією 16).

Окремий файл, інші файли набору не змінено: під час імпорту методи додаються до класу Slide.
У розділі презентації пишуть `from cikit import *`; усе з unitkit і dockkit теж доступне.
"""
import deckkit
from dockkit import *
_layers = Slide.layers; del Slide.layers   # однойменний елемент є в dockkit та unitkit: тут лишається шар образу з dockkit
from unitkit import *
Slide.layers = _layers

ST = {'ok': ('✓', 'green'), 'bad': ('✗', 'orange'), 'skip': ('–', 'gray'), 'run': ('●', 'blue'), 'wait': ('?', 'orange'), '': ('', 'blue')}
def job(s, x, y, w, name, st='ok', dur='', h=.5, pt=15.5):
    """Завдання конвеєра: стан ліворуч, назва, тривалість праворуч. st: ok, bad, skip, run, wait або ''. Повертає BX."""
    m, c = ST[st]; s.box(x, y, w, h, '', f='white' if st == 'skip' else c + 'L', ln=c, lw=1.5, shape='rect', dash='dash' if st == 'skip' else None); o = 0
    if m: o = .32; s.box(x + .09, y + h / 2 - .12, .24, .24, m if m != '●' else '', 12, c, None, 'white', True, 'oval', m=0, minpt=9)
    k = tw(dur, pt - 1) + .12 if dur else 0
    s.fit(x + o + .12, y, w - o - .2 - k, h, name, pt, minpt=12, color='gray' if st == 'skip' else 'navy', bold=True, anchor='m')
    if dur: s.text(x + w - k - .06, y, k, h, dur, pt - 1, 'ink', align='r', anchor='m')
    return BX(x, y, w, h)

def copies(s, x, y, kinds, k=.32, gap=.08, n=None):
    """Копії програми квадратами: o стара, n нова, b нова з помилками, x зупинена, t тінь. n - скільки в рядку."""
    F = {'o': ('grayM', 'gray'), 'n': ('blue', None), 'b': ('orange', None), 'x': ('white', 'gray'), 't': ('blueL', 'blue')}; n = n or len(kinds)
    for i, q in enumerate(kinds): f, ln = F[q]; s.box(x + (i % n) * (k + gap), y + (i // n) * (k + gap), k, k, '', f=f, ln=ln, lw=1.25, shape='rect', dash='dash' if q in 'xt' else None)
    return x + min(n, len(kinds)) * (k + gap) - gap

def yml(s, x, y, w, text, title=None, marks=None, pt=16, bars=None, f='bg', maxh=None):
    """Файл із номерами біля рядків: висота точно за текстом. Повертає y нижнього краю. Ліворуч від рамки потрібно .35 дюйма для номерів."""
    ls = text.strip('\n').split('\n'); m = max(len(l.lstrip('!')) for l in ls)
    while pt > 11.5 and (tw('0' * m, pt, mono=True) > w - .3 or (maxh and len(ls) * pt * LS / 72 + .24 + (.34 if title else 0) > maxh)): pt -= .25
    th = .34 if title else 0; h = th + len(ls) * pt * LS / 72 + .24; p = s.codex(x, y, w, h, text, title, None, pt, bars=bars, f=f)
    for i, n in (marks or {}).items(): s.box(x - .31, y + th + .1 + (i + .5) * p * LS / 72 - .12, .24, .24, str(n), 12, 'orange', None, 'white', True, 'oval', m=0, minpt=9)
    return y + h

def legend(s, x, y, items, pt=15, gap=.35, k=.24):
    """Умовні позначки в рядок: items - [(заливка, контур, підпис)]."""
    for f, ln, t in items: s.box(x, y + .03, k, k, '', f=f, ln=ln, shape='rect', lw=1.25); s.text(x + k + .1, y, tw(t, pt) + .15, .3, t, pt, 'gray', anchor='m'); x += k + tw(t, pt) + .2 + gap

def page(s, x, y, w, h, url='', pt=14):
    """Сторінка сайту: смуга з адресою, під нею місце для вмісту. Повертає внутрішній прямокутник."""
    s.box(x, y, w, h, '', f='white', ln='gray', shape='rect', lw=1.25); s.box(x, y, w, .36, '', f='grayL', ln='gray', shape='rect', lw=1.25)
    for i in range(3): s.box(x + .1 + i * .17, y + .13, .1, .1, '', f='gray', ln=None, shape='oval')
    s.box(x + .7, y + .06, w - .8, .24, '', f='white', ln='line', shape='rect'); s.text(x + .78, y + .04, w - .95, .28, url, pt, 'gray', anchor='m'); return BX(x, y + .36, w, h - .36)

for _n, _f in dict(job=job, copies=copies, yml=yml, legend=legend, page=page).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
