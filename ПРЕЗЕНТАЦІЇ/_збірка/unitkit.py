# -*- coding: utf-8 -*-
"""Елементи для модульних та інтеграційних тестів: код із позначками, перелік прогонів, шари (додано з презентацією 12).

Окремий файл, щоб не змінювати решту набору: під час імпорту методи додаються до класу Slide.
У розділі презентації пишуть `from unitkit import *`; усе з попередніх файлів теж доступне.
"""
import deckkit
from testkit import *

LS = 1.2   # міжрядковий інтервал коду, заданий точно, щоб позначки збігалися з рядками в будь-якій програмі

def code(s, x, y, w, h, text, title=None, pt=16, minpt=11.5, f='bg', mid=True):
    """Вікно коду: як term, але з точним міжрядковим інтервалом; короткий код стоїть посередині рамки."""
    p = s.term(x, y, w, h, text, title, pt, minpt, f=f, grow=mid); tf = s.s.shapes[-1].text_frame
    for q in tf.paragraphs: q.line_spacing = Pt(round(p * LS, 2))
    return p

def codex(s, x, y, w, h, text, title=None, marks=None, pt=16, minpt=11.5, bars=None, f='bg'):
    """Вікно коду з номерами: marks - {рядок: номер} кружок ліворуч від рядка; bars - [(перший, останній, колір, номер)] смуга ліворуч.
    Ліворуч від рамки потрібно .4 дюйма вільного місця."""
    p = s.code(x, y, w, h, text, title, pt, minpt, f, False); th = .34 if title else 0; n_ = len(text.strip('\n').split('\n'))
    q = max(LS, min(1.55, (h - th - .22) * 72 / p / n_)); k = p * q / 72; top = y + th + .1
    for a in s.s.shapes[-1].text_frame.paragraphs: a.line_spacing = Pt(round(p * q, 2))
    for i, n in (marks or {}).items(): s.num(x - .2, top + (i + .5) * k, n, r=min(.15, k * .47))
    for a, b, c, n in bars or []:
        y0 = top + a * k; hh = (b - a + 1) * k; s.box(x - .1, y0, .08, hh, '', f=c, ln=None, shape='rect')
        if n: s.num(x - .32, y0 + hh / 2, n, c, .17)
    return p

def runs_(s, x, y, w, items, pt=16, rh=.42, title=None):
    """Перелік прогону тестів: items - [(назва, True | False | None, примітка)]; None - пропущено."""
    if title: s.text(x, y, w, .34, title, 17, 'navy', True); y += .4
    for i, (n, ok, t) in enumerate(items):
        c = 'gray' if ok is None else 'green' if ok else 'orange'; yy = y + i * rh; s.box(x, yy, w, rh - .06, '', f=c + 'L', ln=None, shape='rect')
        s.text(x + .08, yy, .3, rh - .06, '–' if ok is None else '✓' if ok else '✗', pt, c, True, 'c', 'm'); s.text(x + .42, yy, w - .5 - (tw(t, pt - 1) + .15 if t else 0), rh - .06, n, pt, 'ink', anchor='m')
        if t: z = tw(t, pt - 1) + .1; s.text(x + w - z - .08, yy, z, rh - .06, t, pt - 1, c, False, 'r', 'm')
    return y + len(items) * rh

def layers(s, x, y, w, items, h=.62, gap=.12, pt=16):
    """Шари застосунку згори донизу: items - [(назва, колір, підпис)]; колір 'orange' - замінено, 'blue' - справжнє, 'gray' - не бере участі."""
    r = []
    for i, (n, c, t) in enumerate(items):
        yy = y + i * (h + gap); r.append(BX(x, yy, w, h)); s.box(x, yy, w, h, f'**{n}**' + (f'\n{t}' if t else ''), pt, c + 'L', c, 'navy' if c != 'gray' else 'gray', shape='rect', dash='dash' if c == 'orange' else None, lw=1.5, m=.05, minpt=12)
        if i: s.line(x + w / 2, yy - gap, x + w / 2, yy, 'navy', 1.5)
    return r

for _n, _f in dict(code=code, codex=codex, runs_=runs_, layers=layers).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
