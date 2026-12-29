# -*- coding: utf-8 -*-
"""Елементи UML для рисунків лабораторної 5 (поверх ЛЕКЦІЇ/_збірка/figlib.py)."""
import sys, os
H = os.path.dirname(os.path.realpath(__file__)); R = os.path.join(H, *['..'] * 4)
sys.path.insert(0, os.path.join(R, 'ЛЕКЦІЇ', '_збірка'))
import figlib as L; from figlib import *
plt.rcParams['font.family'] = ['Arial', 'Liberation Sans']
RED = '#B3261E'

class B:
    """прямокутник із точками на межі: b.l(y), b.r(y), b.t(x), b.b(x); без аргументу середина"""
    def __init__(s, x, y, w, h): s.x, s.y, s.w, s.h = x, y, w, h; s.X = x + w; s.Y = y + h; s.cx = x + w / 2; s.cy = y + h / 2
    def l(s, y=None): return s.x, s.cy if y is None else y
    def r(s, y=None): return s.X, s.cy if y is None else y
    def t(s, x=None): return s.cx if x is None else x, s.Y
    def b(s, x=None): return s.cx if x is None else x, s.y

def rect(f, x, y, w, h, c='b', lw=1.2, z=2, dash=False): fc, ec = C[c]; f.a.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z, ls='--' if dash else '-')); return B(x, y, w, h)
def chk(f, o, w, t):
    if f.ext(o)[0] > w: L.BAD.append(f'клас: «{t[:40]}» {f.ext(o)[0]:.1f} > {w:.1f}')
def cls(f, x, Y, w, name, at=None, op=None, st=None, c='b', size=9.5, it=False, k=.45, ul=False):
    """Y — ВЕРХНІЙ край. Рядок-кортеж (текст, 'n') виділено як нове, (текст, 'i') курсив"""
    hn = .72 + (.36 if st else 0); ha = 0 if at is None else max(len(at), .4) * k + .2; ho = 0 if op is None else max(len(op), .4) * k + .2; h = hn + ha + ho; y = Y - h
    b = rect(f, x, y, w, h, c); ec = C[c][1]
    o = f.text(x + w / 2, Y - hn / 2 - (.16 if st else 0), name, size + 1, True, italic=it); chk(f, o, w - .1, name)
    if ul: W = f.ext(o)[0]; f.line([x + w / 2 - W / 2, x + w / 2 + W / 2], [Y - hn / 2 - .24 - (.16 if st else 0)] * 2, INK, .9, z=6)
    if st: f.text(x + w / 2, Y - .26, '«' + st + '»', size - .5)
    def rows(L_, top):
        for i, t in enumerate(L_):
            m = ''
            if isinstance(t, tuple): t, m = t
            o = f.text(x + .12, top - .1 - k * (i + .5), t, size, False, OR if 'n' in m else RED if 'r' in m else INK, ha='left', italic='i' in m); chk(f, o, w - .16, t)
    if at is not None: f.line([x, x + w], [Y - hn] * 2, ec, 1); rows(at, Y - hn)
    if op is not None: f.line([x, x + w], [y + ho] * 2, ec, 1); rows(op, y + ho)
    return b
def head(f, p, q, kind, col=INK):
    d = np.array(q, float) - np.array(p, float); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); q = np.array(q, float)
    if kind == 'gen': f.a.add_patch(Polygon([q, q - d * .38 + n * .22, q - d * .38 - n * .22], closed=True, fc='white', ec=col, lw=1.3, zorder=5))
    elif kind == 'open':
        for s in (1, -1): f.line([q[0], (q - d * .28 + n * .15 * s)[0]], [q[1], (q - d * .28 + n * .15 * s)[1]], col, 1.3, z=5)
    elif kind in ('agg', 'comp'): f.a.add_patch(Polygon([q, q - d * .25 + n * .15, q - d * .5, q - d * .25 - n * .15], closed=True, fc=col if kind == 'comp' else 'white', ec=col, lw=1.3, zorder=5))
def rel(f, *pts, end='', start='', dash=False, col=INK, lw=1.3):
    for p, q in zip(pts[:-1], pts[1:]): f.line([p[0], q[0]], [p[1], q[1]], col, lw, dash)
    if end: head(f, pts[-2], pts[-1], end, col)
    if start: head(f, pts[1], pts[0], start, col)
def lab(f, x, y, t, size=9.5, ha='center', col=INK, bg=None, bold=False, italic=False): return f.text(x, y, t, size, bold, col, ha=ha, bg=bg, italic=italic)
def state(f, x, y, w, h, t, body=None, c='b', size=10, col=None):
    f.box(x, y, w, h, '', c, r=.28, lw=1.3)
    if body:
        f.line([x, x + w], [y + h - .62] * 2, C[c][1], 1); f.text(x + w / 2, y + h - .32, t, size, True)
        for i, b in enumerate(body):
            m = ''
            if isinstance(b, tuple): b, m = b
            o = f.text(x + .18, y + h - .88 - i * .43, b, 9.2, False, OR if 'n' in m else INK, ha='left'); chk(f, o, w - .25, b)
    else: f.text(x + w / 2, y + h / 2, t, size, True, wrap=w - .25)
    return B(x, y, w, h)
def ini(f, x, y, r=.17): f.a.add_patch(Circle((x, y), r, fc=INK, ec=INK, zorder=5))
def fin(f, x, y, r=.24): f.a.add_patch(Circle((x, y), r, fc='white', ec=INK, lw=1.4, zorder=5)); f.a.add_patch(Circle((x, y), r * .58, fc=INK, ec=INK, zorder=6))
def ffin(f, x, y, r=.24): f.a.add_patch(Circle((x, y), r, fc='white', ec=INK, lw=1.4, zorder=5)); k = r * .7; f.line([x - k, x + k], [y - k, y + k], INK, 1.3, z=6); f.line([x - k, x + k], [y + k, y - k], INK, 1.3, z=6)
def act(f, cx, cy, w, t, c='b', h=.95, size=9.8): f.box(cx - w / 2, cy - h / 2, w, h, t, c, size, r=.25, lw=1.2, pad=.06); return B(cx - w / 2, cy - h / 2, w, h)
def dia(f, x, y, s=.4, c='o'): f.poly([(x - s, y), (x, y + s), (x + s, y), (x, y - s)], c, lw=1.3); return B(x - s, y - s, 2 * s, 2 * s)
def bar(f, x0, x1, y): f.a.add_patch(Rectangle((x0, y - .07), x1 - x0, .14, fc=INK, ec=INK, zorder=4))
def obj(f, cx, cy, w, t, c='n', h=.75, col=INK): rect(f, cx - w / 2, cy - h / 2, w, h, c); f.text(cx, cy, t, 9.5, color=col, bold=col != INK); return B(cx - w / 2, cy - h / 2, w, h)
def note(f, x, y, w, h, t, to=None, size=9):
    f.a.add_patch(Polygon([(x, y), (x + w, y), (x + w, y + h - .28), (x + w - .28, y + h), (x, y + h)], closed=True, fc='#FFFDF2', ec=GR, lw=1, zorder=2)); f.line([x + w - .28, x + w - .28, x + w], [y + h, y + h - .28, y + h - .28], GR, .9); f.text(x + .13, y + h / 2, t, size, ha='left', wrap=w - .25)
    if to: f.line([to[0][0], to[1][0]], [to[0][1], to[1][1]], GR, .9, True)
def fl(f, *pts): rel(f, *pts, end='open')
def trim(name, pad=24):
    """зрізати порожній низ рисунка; ширина і розмір шрифту не змінюються"""
    from PIL import Image, ImageChops
    p = os.path.join(L.OUT, name + '.png'); im = Image.open(p).convert('RGB'); b = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).getbbox(); im.crop((0, 0, im.width, min(im.height, b[3] + pad))).save(p, dpi=(300, 300))
