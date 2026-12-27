# -*- coding: utf-8 -*-
"""Елементи для якості й тестування: дерево відмов, граф керування, вісь класів, криві, матриці (додано з презентацією 11).

Окремий файл, щоб не змінювати deckkit.py, archkit.py та gitkit.py: під час імпорту методи додаються до класу Slide.
У розділі презентації пишуть `from testkit import *`; усе з попередніх файлів теж доступне.
"""
import copy, math, re
import deckkit
from gitkit import *

_par0 = deckkit._par
def _par(p, s, *a, **k):
    """Той самий абзац, але `e^(−λt)` у звичайному тексті стає справжнім верхнім індексом."""
    _par0(p, s, *a, **k)
    if '^(' not in s: return
    for r in list(p.runs):
        if '^(' not in r.text or r.font.name == 'Courier New': continue
        el = r._r
        for i, q in enumerate(re.split(r'\^\(([^()]*(?:\([^()]*\))?[^()]*)\)', r.text)):
            if not q: continue
            n = copy.deepcopy(r._r); n.find(qn('a:t')).text = q
            if i % 2: n.find(qn('a:rPr')).set('baseline', '30000')
            el.addnext(n); el = n
        r._r.getparent().remove(r._r)
deckkit._par = _par

def curve(s, px, py, f, a, b, color='blue', w=2.5, n=80, dash=None):
    """Крива y = f(x) на осях, які повернув s.axes(…)."""
    return s.path([(px(a + (b - a) * i / n), py(f(a + (b - a) * i / n))) for i in range(n + 1)], color, w, None, dash)

def steps(s, px, py, pts, color='navy', w=2):
    """Східчаста лінія: pts - [(x, y)], рівень тримається до наступної точки."""
    q = []
    for i, (x, y) in enumerate(pts):
        if i: q.append((px(x), py(pts[i - 1][1])))
        q.append((px(x), py(y)))
    return s.path(q, color, w, None)

def gate(s, cx, y, kind='or', w=.6, h=.52, f='white', ln='navy'):
    """Логічний вузол дерева відмов: 'or' із загостреним верхом і ввігнутим низом, 'and' з округлим верхом. y - верх."""
    x0, x1, yb = cx - w / 2, cx + w / 2, y + h; p = []
    if kind == 'and':
        k = h * .5; p = [(x0, yb), (x0, y + k)] + [(cx - w / 2 * math.cos(math.pi * i / 16), y + k - k * math.sin(math.pi * i / 16)) for i in range(1, 16)] + [(x1, y + k), (x1, yb)]
    else:
        L = [(x0 + (w / 2) * (i / 10) ** 1.8, yb - h * (i / 10) ** .85) for i in range(11)]
        R = [(2 * cx - a, b) for a, b in reversed(L[:-1])]
        p = L + R + [(x1 - w * i / 10, yb - h * .2 * math.sin(math.pi * i / 10)) for i in range(1, 10)]
    s.path(p, ln, 1.75, None, closed=True, f=f)

def fta(s, tree, x, y, w, lev=1.25, pt=14, bw=2.0, bh=.55, r=.24, hl=()):
    """Дерево відмов. tree = (назва, 'or' | 'and', [гілки]); листок - рядок (базова подія, коло) або ('□', назва) прямокутник.
    Кожному листку - однакова ширина. hl - назви подій, які виділити."""
    leaves = lambda t: sum(map(leaves, t[2])) if len(t) == 3 and not isinstance(t, str) else 1
    k = w / leaves(tree)
    def draw(t, x, y):
        n = leaves(t); cx = x + n * k / 2
        if isinstance(t, str): s.box(cx - r, y, 2 * r, 2 * r, t, pt, 'orangeL' if t in hl else 'white', 'orange' if t in hl else 'navy', 'navy', True, 'oval', lw=1.5, m=0); return cx, y
        ww = min(bw, n * k - .12) if len(t) == 2 else bw; nm = t[1] if len(t) == 2 else t[0]
        if nm: s.box(cx - ww / 2, y, ww, bh, nm, pt, 'orangeL' if nm in hl else 'blueL' if len(t) == 3 else 'white', 'orange' if nm in hl else 'blue' if len(t) == 3 else 'gray', 'navy', shape='rect', m=.05, minpt=12)
        if len(t) == 2: return cx, y
        yg = y + (bh + .13 if nm else 0); 
        if nm: s.line(cx, y + bh, cx, yg, 'navy', 1.5, None)
        s.gate(cx, yg, t[1]); yb = yg + .52; ym = yb + .14; yn = y + (lev if nm else lev - bh); xx = x; cs = []
        for c in t[2]: a, _ = draw(c, xx, yn); cs.append(a); xx += leaves(c) * k
        s.line(cx, yb - (.09 if t[1] == 'or' else 0), cx, ym, 'navy', 1.5, None); s.line(min(cs + [cx]), ym, max(cs + [cx]), ym, 'navy', 1.5, None)
        for a in cs: s.line(a, ym, a, yn, 'navy', 1.5, None)
        return cx, y
    draw(tree, x, y)

def cfg(s, x, y, nodes, edges, dx=1.1, dy=.72, r=.22, pt=15, lpt=14, hl=()):
    """Граф потоку керування. nodes - {назва: (стовпець, рядок[, вид])}, вид 'd' рішення, 'e' вихід, '' ділянка.
    edges - [(звідки, куди[, підпис[, вигин]])]; вигин - зсув дуги вбік у дюймах. hl - дуги {(a, b)}, які виділити."""
    P_ = {k: (x + v[0] * dx, y + v[1] * dy) for k, v in nodes.items()}
    for e in edges:
        a, b = e[0], e[1]; t = e[2] if len(e) > 2 else ''; bend = e[3] if len(e) > 3 else 0
        (x1, y1), (x2, y2) = P_[a], P_[b]; L = math.dist(P_[a], P_[b]) or 1; nx, ny = -(y2 - y1) / L, (x2 - x1) / L; mx, my = (x1 + x2) / 2 + nx * bend * 2, (y1 + y2) / 2 + ny * bend * 2
        pts = [((1 - q) ** 2 * x1 + 2 * q * (1 - q) * mx + q * q * x2, (1 - q) ** 2 * y1 + 2 * q * (1 - q) * my + q * q * y2) for q in [i / 40 for i in range(41)]]
        pts = [p for p in pts if math.dist(p, P_[a]) > r and math.dist(p, P_[b]) > r + .03]; hot = (a, b) in hl
        s.path(pts if bend else [pts[0], pts[-1]], 'orange' if hot else 'navy', 2.75 if hot else 1.75)
        if t: m = pts[len(pts) // 2]; o = .17 + tw(t, lpt) / 2; q = -1 if (bend < 0) == (ny * 1 + nx > 0) else 1; s.lab(m[0] + (o if x2 >= x1 else -o) if not bend else m[0], m[1] if not bend else m[1] + (.2 if ny * bend > 0 else -.2), t, lpt)
    for k, v in nodes.items():
        kind = v[2] if len(v) > 2 else ''; f, ln, col = {'d': ('orangeL', 'orange', 'navy'), 'e': ('greenL', 'green', 'navy'), 'x': ('white', 'gray', 'gray')}.get(kind, ('blueL', 'blue', 'navy'))
        s.box(P_[k][0] - r, P_[k][1] - r, 2 * r, 2 * r, str(k), pt, f, ln, col, True, 'oval', lw=1.75, m=0, minpt=11)
    return P_

def classes(s, x, y, w, segs, pts=(), h=.6, pt=17, lpt=14.5):
    """Вісь із класами еквівалентності. segs - [(підпис, заливка, межа праворуч або '')], pts - [(частка осі, підпис, колір, ряд 0..2)]."""
    k = w / len(segs); ax = y + h + .42
    for i, (t, f, m) in enumerate(segs):
        s.box(x + i * k, y, k, h, t, pt, f, 'gray', 'navy', True, 'rect', lw=1.25)
        if m: s.line(x + (i + 1) * k, y - .18, x + (i + 1) * k, ax + .12, 'navy', 1.75, None); s.text(x + (i + 1) * k - 1.2, y - .5, 2.4, .3, m, lpt + .5, 'navy', True, 'c')
    s.line(x - .1, ax, x + w + .15, ax, 'navy', 1.75)
    for q, t, c, row in pts:
        cx = x + q * w; s.box(cx - .08, ax - .08, .16, .16, '', f=c, ln=None, shape='oval'); s.text(cx - .8, ax + .14 + row * .3, 1.6, .28, t, lpt, c, True, 'c')
    return ax

def heat(s, x, y, k, items, xt="шкода", yt="імовірність", pt=14, high=15, mid=8):
    """Матриця ризику 5 на 5: items - [(імовірність, шкода, підпис)]. Заливка за добутком."""
    for p in range(1, 6):
        for q in range(1, 6): v = p * q; s.box(x + (q - 1) * k, y + (5 - p) * k, k, k, '', f='orangeM' if v >= high else 'orangeL' if v >= mid else 'blueL' if v >= 4 else 'white', ln='line', shape='rect'); s.text(x + (q - 1) * k + .05, y + (5 - p) * k + .02, .4, .26, str(v), 12, 'gray')
        s.text(x - .4, y + (5 - p) * k, .32, k, str(p), pt, 'gray', align='r', anchor='m'); s.text(x + (p - 1) * k, y + 5 * k + .04, k, .28, str(p), pt, 'gray', align='c')
    s.text(x, y + 5 * k + .3, 5 * k, .3, xt + ' →', pt + 1, 'navy', True, 'c'); s.text(x - .4, y - .36, 3, .3, yt + ' ↑', pt + 1, 'navy', True)
    for p, q, t in items: s.box(x + (q - 1) * k + .06, y + (5 - p) * k + k * .3, k - .12, k * .58, t, pt, 'navy', None, 'white', True, 'rect', m=.02, minpt=11)

def prof(s, x, y, w, h, title, pts, sub, base=.42, c='orange'):
    """Маленький графік профілю навантаження: pts - ламана в частках [0..1], base - очікуваний рівень (пунктир)."""
    s.box(x, y, w, h, '', f='white', shape='rect'); s.text(x + .05, y + .07, w - .1, .32, title, 17, 'navy', True, 'c'); gx, gy, gw, gh = x + .25, y + .55, w - .45, h - 1.62
    s.line(gx, gy + gh, gx + gw, gy + gh, 'gray', 1.25); s.line(gx, gy + gh, gx, gy - .05, 'gray', 1.25)
    if base: s.line(gx, gy + gh * (1 - base), gx + gw, gy + gh * (1 - base), 'gray', 1, None, dash='dash')
    s.path([(gx + a * gw * .96, gy + gh * (1 - b)) for a, b in pts], c, 2.5, None); s.fit(x + .1, y + h - 1.0, w - .2, .92, sub, 15.5, minpt=13, align='c', anchor='m')

def cheese(s, x, y, w, h, holes, name='', f='orangeL', ln='orange'):
    """Шар захисту з дірками: holes - [(частка x, частка y, радіус)]."""
    k = .22; s.path([(x, y + k), (x + w, y), (x + w, y + h - k), (x, y + h)], ln, 1.75, None, closed=True, f=f)
    for a, b, r in holes: s.box(x + a * w - r * .6, y + b * h - r, 1.2 * r, 2 * r, '', f='white', ln=ln, lw=1.25, shape='oval')
    if name: s.text(x - .6, y + h + .06, w + 1.2, .56, name, 15, 'navy', True, 'c')

def formula(s, x, y, w, h, t, pt=22, f='navy'):
    """Смуга з формулою або головним числом."""
    return s.box(x, y, w, h, t, pt, f, None if f in deckkit.DARK else 'line', 'white' if f in deckkit.DARK else 'navy', shape='rect')

for _n, _f in dict(curve=curve, steps=steps, gate=gate, fta=fta, cfg=cfg, classes=classes, heat=heat, prof=prof, cheese=cheese, formula=formula).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
