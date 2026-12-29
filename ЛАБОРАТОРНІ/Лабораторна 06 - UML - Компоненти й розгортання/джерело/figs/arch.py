# -*- coding: utf-8 -*-
"""Елементи діаграм компонентів і розгортання UML 2.5.1 (поверх uml.py)."""
from uml import *
from matplotlib.patches import Arc
L.OUT = os.path.join(H, '..', '..', 'рисунки')
DIR = {'r': (1, 0), 'l': (-1, 0), 'u': (0, 1), 'd': (0, -1)}

def icon(f, x, y, col, s=1.0):
    """малий значок компонента; x, y — правий верхній кут"""
    w, h = .34 * s, .42 * s; f.a.add_patch(Rectangle((x - w, y - h), w, h, fc='white', ec=col, lw=1, zorder=5))
    for k in (.66, .26): f.a.add_patch(Rectangle((x - w - .1 * s, y - h + h * k - .045 * s), .2 * s, .1 * s, fc='white', ec=col, lw=.9, zorder=6))
def comp(f, x, y, w, h, name, c='b', body=None, va='center', new=False, size=10.5, kw=False, ic=True, dy=0, z=2):
    b = rect(f, x, y, w, h, c, 1.4, z=z); ec = OR if new else C[c][1]; ic and icon(f, x + w - .12, y + h - .12, C[c][1])
    top = y + h - .8 if va == 'top' else y + h / 2 + (.22 * (len(body) if body else 0)) + (.2 if kw else 0) + dy
    if kw: f.text(x + w / 2, top, '«component»', 9); top -= .42
    o = f.text(x + w / 2, top, name, size, True, OR if new else INK); chk(f, o, w - .12, name)
    for i, t in enumerate(body or []):
        o = f.text(x + w / 2, top - .47 - i * .42, t, 9); chk(f, o, w - .1, t)
    return b
def port(f, x, y, s=.28, col=INK): f.a.add_patch(Rectangle((x - s / 2, y - s / 2), s, s, fc='white', ec=col, lw=1.3, zorder=5))
def ball(f, x, y, r=.17, col=INK, z=5): f.a.add_patch(Circle((x, y), r, fc='white', ec=col, lw=1.4, zorder=z))
def arc(f, x, y, d, r=.27, col=INK):
    """гніздо: дужка охоплює точку (x, y), лінія приходить з боку, протилежного до d"""
    a = {'r': 90, 'l': 270, 'u': 180, 'd': 0}[d]; f.a.add_patch(Arc((x, y), 2 * r, 2 * r, theta1=a, theta2=a + 180, ec=col, lw=1.4, zorder=5))
def prov(f, p, d, n, t=None, col=INK, at=None, size=9.5, ha='center'):
    """наданий інтерфейс: лінія від p у бік d довжиною n, коло"""
    v = DIR[d]; q = (p[0] + v[0] * n, p[1] + v[1] * n); f.line([p[0], q[0] - v[0] * .17], [p[1], q[1] - v[1] * .17], col, 1.4); ball(f, *q, col=col)
    if t: x, y = at or (q[0], q[1] + .42); f.text(x, y, t, size, color=col, ha=ha)
    return q
def req(f, p, d, n, t=None, col=INK, at=None, size=9.5, ha='center'):
    v = DIR[d]; q = (p[0] + v[0] * n, p[1] + v[1] * n); f.line([p[0], q[0] - v[0] * .27], [p[1], q[1] - v[1] * .27], col, 1.4); arc(f, *q, d, col=col)
    if t: x, y = at or (q[0], q[1] + .5); f.text(x, y, t, size, color=col, ha=ha)
    return q
def asm(f, p, q, t=None, col=INK, k=.5, at=None, size=9.5, ha='center'):
    """збірний конектор: p потребує (гніздо), q надає (коло); p і q на одній горизонталі або вертикалі"""
    d = ('r' if q[0] > p[0] else 'l') if abs(q[0] - p[0]) > abs(q[1] - p[1]) else ('u' if q[1] > p[1] else 'd'); v = DIR[d]
    m = (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k); f.line([p[0], m[0] - v[0] * .25], [p[1], m[1] - v[1] * .25], col, 1.4); arc(f, *m, d, .25, col); ball(f, *m, .15, col)
    f.line([m[0] + v[0] * .15, q[0]], [m[1] + v[1] * .15, q[1]], col, 1.4)
    if t: x, y = at or (m[0], m[1] + .36); f.text(x, y, t, size, color=col, ha=ha)
    return m
def dep(f, *pts, t=None, at=None, col=INK, size=9, ha='center', bg='white'):
    rel(f, *pts, end='open', dash=True, col=col)
    if t: f.text(*at, t, size, color=col, ha=ha, bg=bg)
def node(f, x, y, w, h, name, st=None, c='w', d=.28, new=False, size=10.5, lv=0, ss=9):
    """вузол: куб; w, h — передня грань; st — стереотип"""
    ec = C[c][1]; fc = C[c][0]; f.a.add_patch(Polygon([(x, y + h), (x + d, y + h + d), (x + w + d, y + h + d), (x + w, y + h)], closed=True, fc=LGR, ec=ec, lw=1.2, zorder=1.8 + lv * .3)); f.a.add_patch(Polygon([(x + w, y), (x + w + d, y + d), (x + w + d, y + h + d), (x + w, y + h)], closed=True, fc='#DDE2E6', ec=ec, lw=1.2, zorder=1.8 + lv * .3))
    b = rect(f, x, y, w, h, c, 1.3, z=1.9 + lv * .3); t = y + h - .32
    if st: chk(f, f.text(x + w / 2, t, f'«{st}»', ss), w - .08, name + st); t -= .43
    o = f.text(x + w / 2, t, name, size, True, OR if new else INK); chk(f, o, w - .1, name); return b
def art(f, x, y, w, h, name, body=None, c='g', new=False, st='artifact', size=9.8, bs=8.8, ks=8.6):
    b = rect(f, x, y, w, h, c, 1.1, z=3); ec = C[c][1]; X, Y = x + w - .1, y + h - .1
    if w > 2: f.a.add_patch(Polygon([(X - .26, Y - .34), (X, Y - .34), (X, Y - .1), (X - .1, Y), (X - .26, Y)], closed=True, fc='white', ec=ec, lw=.9, zorder=5))
    n = len(body or []); t = y + h / 2 + (.2 + .2 * n) if not n else y + h - .27
    f.text(x + w / 2, t, f'«{st}»', ks); o = f.text(x + w / 2, t - .4, name, size, True, OR if new else INK); chk(f, o, w - .1, name)
    for i, s in enumerate(body or []):
        m = isinstance(s, tuple); s = s[0] if m else s; q = f.text(x + .14, t - .82 - i * .37, s, bs, color=OR if m else INK, ha='left'); chk(f, q, w - .2, s)
    return b
def wire(f, *pts, t=None, at=None, col=INK, ends=None, size=9.5, bg='white', ha='center'):
    """шлях зв'язку: суцільна лінія без вістря; ends = [(x, y, '1'), …] кратності"""
    for p, q in zip(pts[:-1], pts[1:]): f.line([p[0], q[0]], [p[1], q[1]], col, 1.5, z=3.5)
    if t: f.text(*at, t, size, color=col, bg=bg, ha=ha)
    for x, y, k in ends or []: f.text(x, y, k, 9.5, color=col)
def frame(f, x, y, w, h, t, c='n'): b = rect(f, x, y, w, h, 'w', 1.3, z=1); f.text(x + .2, y + h - .35, t, 10.5, True, ha='left'); return b
