# -*- coding: utf-8 -*-
"""Елементи UML поверх figlib: класи, стани, актори, вузли, діаграма придатності."""
import math
from figlib import *
RED = '#B3261E'

# ---------- елементи UML ----------
def rect(f, x, y, w, h, c='b', lw=1.2, dash=False, z=2):
    fc, ec = C[c]; f.a.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, ls='--' if dash else '-', zorder=z))
def lab(f, x, y, t, col=GR, size=9.5, ha='center', bg='white', bold=False, wrap=None): f.text(x, y, t, size, bold, col, ha=ha, bg=bg, wrap=wrap)
def cls(f, x, y, w, name, at=None, op=None, st=None, c='b', size=9.5, it=False, k=.46):
    """x, y — нижній лівий кут; повертає висоту"""
    hn = .72 + (.36 if st else 0); ha = 0 if at is None else max(len(at), .4) * k + .2; ho = 0 if op is None else max(len(op), .4) * k + .2; h = hn + ha + ho
    rect(f, x, y, w, h, c); ec = C[c][1]
    f.text(x + w / 2, y + h - hn / 2 - (.16 if st else 0), name, size + 1, True, italic=it)
    if st: f.text(x + w / 2, y + h - .26, '«' + st + '»', size - .5)
    if at is not None:
        f.line([x, x + w], [y + h - hn] * 2, ec, 1)
        for i, t in enumerate(at): f.text(x + .13, y + h - hn - .1 - k * (i + .5), t, size, ha='left')
    if op is not None:
        f.line([x, x + w], [y + ho] * 2, ec, 1)
        for i, t in enumerate(op): f.text(x + .13, y + ho - .1 - k * (i + .5), t, size, ha='left')
    return h
def head(f, p, q, kind, col=INK):
    """вістря в точці q, напрям p→q"""
    d = np.array(q, float) - np.array(p, float); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); q = np.array(q, float)
    if kind == 'gen': P = [q, q - d * .38 + n * .22, q - d * .38 - n * .22]; f.a.add_patch(Polygon(P, closed=True, fc='white', ec=col, lw=1.3, zorder=5))
    elif kind == 'open':
        for s in (1, -1): f.line([q[0], (q - d * .28 + n * .15 * s)[0]], [q[1], (q - d * .28 + n * .15 * s)[1]], col, 1.3, z=5)
    elif kind == 'full': f.a.add_patch(Polygon([q, q - d * .3 + n * .13, q - d * .3 - n * .13], closed=True, fc=col, ec=col, lw=1, zorder=5))
    elif kind in ('agg', 'comp'): f.a.add_patch(Polygon([q, q - d * .25 + n * .15, q - d * .5, q - d * .25 - n * .15], closed=True, fc=col if kind == 'comp' else 'white', ec=col, lw=1.3, zorder=5))
def rel(f, pts, kind='', dash=False, start='', col=INK, lw=1.3):
    for p, q in zip(pts[:-1], pts[1:]): f.line([p[0], q[0]], [p[1], q[1]], col, lw, dash)
    if kind: head(f, pts[-2], pts[-1], kind, col)
    if start: head(f, pts[1], pts[0], start, col)
def dep(f, pts, t=None, x=0, y=0, col=INK):
    rel(f, pts, 'open', True, col=col)
    if t: lab(f, x, y, t, INK, 9)
def actor(f, x, y, t, s=1.0, col=NAVY):
    f.a.add_patch(Circle((x, y + 1.05 * s), .2 * s, fc='white', ec=col, lw=1.5, zorder=4)); f.line([x, x], [y + .85 * s, y + .38 * s], col, 1.5); f.line([x - .33 * s, x + .33 * s], [y + .68 * s] * 2, col, 1.5); f.line([x - .28 * s, x, x + .28 * s], [y, y + .38 * s, y], col, 1.5); f.text(x, y - .28, t, 10, True)
def uc(f, x, y, w, h, t, c='b', size=10): fc, ec = C[c]; f.a.add_patch(Ellipse((x, y), w, h, fc=fc, ec=ec, lw=1.3, zorder=2)); f.text(x, y, t, size, wrap=w * .78)
def state(f, x, y, w, h, t, body=None, c='b', size=10):
    f.box(x, y, w, h, '', c, r=.28, lw=1.3)
    if body: f.line([x, x + w], [y + h - .62] * 2, C[c][1], 1); f.text(x + w / 2, y + h - .32, t, size, True); [f.text(x + .18, y + h - .88 - i * .46, b, 9.3, ha='left') for i, b in enumerate(body)]
    else: f.text(x + w / 2, y + h / 2, t, size, True, wrap=w - .25)
def ini(f, x, y, r=.17): f.a.add_patch(Circle((x, y), r, fc=INK, ec=INK, zorder=5))
def fin(f, x, y, r=.24): f.a.add_patch(Circle((x, y), r, fc='white', ec=INK, lw=1.4, zorder=5)); f.a.add_patch(Circle((x, y), r * .58, fc=INK, ec=INK, zorder=6))
def tr(f, pts, t=None, x=0, y=0, ha='center', col=INK, bg='white', wrap=None):
    rel(f, pts, 'open', col=col)
    if t: lab(f, x, y, t, INK, 9.3, ha, bg, wrap=wrap)
def note(f, x, y, w, h, t, to=None, size=9.3):
    f.a.add_patch(Polygon([(x, y), (x + w, y), (x + w, y + h - .3), (x + w - .3, y + h), (x, y + h)], closed=True, fc='#FFF8DC', ec=GR, lw=1, zorder=2)); f.line([x + w - .3, x + w - .3, x + w], [y + h, y + h - .3, y + h - .3], GR, .9); f.text(x + .13, y + h / 2, t, size, ha='left', wrap=w - .25)
    if to: f.line([to[0][0], to[1][0]], [to[0][1], to[1][1]], GR, .9, True)
def act(f, x, y, w, h, t, c='b'): f.box(x, y, w, h, t, c, 10, r=.25, lw=1.2, pad=.08)
def dia(f, x, y, s=.42): f.poly([(x - s, y), (x, y + s), (x + s, y), (x, y - s)], 'o', lw=1.3)
def bar(f, x, y, w=0, h=0): f.a.add_patch(Rectangle((x, y), w or .12, h or .12, fc=INK, ec=INK, zorder=4))
def life(f, x, y1, y0, t, w=2.6, c='b'): f.box(x - w / 2, y1, w, .8, t, c, 10, True, r=.03); f.line([x, x], [y1, y0], GR, 1, True)
def bus(f, x, y0, y1): f.a.add_patch(Rectangle((x - .13, y0), .26, y1 - y0, fc='white', ec=BLUE, lw=1.1, zorder=4))
def msg(f, x1, x2, y, t, kind='full', dash=False, col=INK, size=9.5): rel(f, [(x1, y), (x2, y)], kind, dash, col=col); lab(f, (x1 + x2) / 2, y + .25, t, INK, size, bg=None)
def node(f, x, y, w, h, t, st='device', c='n', d=.35):
    fc, ec = C[c]; f.a.add_patch(Polygon([(x, y + h), (x + d, y + h + d), (x + w + d, y + h + d), (x + w, y + h)], closed=True, fc=LGR, ec=ec, lw=1.1, zorder=1)); f.a.add_patch(Polygon([(x + w, y), (x + w + d, y + d), (x + w + d, y + h + d), (x + w, y + h)], closed=True, fc='#DDE2E7', ec=ec, lw=1.1, zorder=1)); f.a.add_patch(Rectangle((x, y), w, h, fc='white', ec=ec, lw=1.2, zorder=1.5)); f.text(x + w / 2, y + h - .28, '«' + st + '»', 9); f.text(x + w / 2, y + h - .68, t, 10.5, True)
def comp(f, x, y, w, h, t, c='b', st='component', size=10.5):
    rect(f, x, y, w, h, c); ec = C[c][1]; u, v = x + w - .5, y + h - .5
    for a, b, p, q in ((u, v, .32, .38), (u - .1, v + .06, .2, .09), (u - .1, v + .22, .2, .09)): f.a.add_patch(Rectangle((a, b), p, q, fc='white', ec=ec, lw=1, zorder=4))
    f.text(x + w / 2 - (.18 if h < 2 else 0), y + h / 2 if h < 2 else y + h - .75, t, size, True, wrap=w - .5)
def ball(f, x, y, t=None, tx=0, ty=.4): f.a.add_patch(Circle((x, y), .17, fc='white', ec=INK, lw=1.3, zorder=5)); t and f.text(x + tx, y + ty, t, 9.3)
def sock(f, x, y, side='l'):
    a = np.linspace(-math.pi / 2, math.pi / 2, 24) if side == 'l' else np.linspace(math.pi / 2, 3 * math.pi / 2, 24); f.line(x + .29 * np.cos(a), y + .29 * np.sin(a), INK, 1.4, z=5)
def port(f, x, y): f.a.add_patch(Rectangle((x - .13, y - .13), .26, .26, fc='white', ec=INK, lw=1.2, zorder=5))
def bce(f, x, y, kind, t, r=.5, col=None, size=9.5, wrap=2.9, bold=False):
    """значок придатності: b границя, c контролер, e сутність; підпис знизу"""
    col = col or {'b': BLUE, 'c': OR, 'e': GREEN}[kind]; fc = {'b': LB, 'c': LO, 'e': LG}[kind]
    f.a.add_patch(Circle((x, y), r, fc=fc, ec=col, lw=1.6, zorder=4))
    if kind == 'b': f.line([x - r - .35, x - r - .35], [y - r * .8, y + r * .8], col, 1.6, z=4); f.line([x - r - .35, x - r], [y, y], col, 1.6, z=4)
    if kind == 'c': f.line([x - .02, x + .2], [y + r, y + r + .17], col, 1.6, z=5); f.line([x - .02, x + .2], [y + r, y + r - .17], col, 1.6, z=5)
    if kind == 'e': f.line([x - r, x + r], [y - r - .06] * 2, col, 2, z=4)
    if t: f.text(x, y - r - .16, t, size, bold, va='top', wrap=wrap)
