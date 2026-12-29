# -*- coding: utf-8 -*-
"""Діаграми послідовності й комунікації (поверх uml.py).

Послідовність описують рядками зверху вниз, висоту рисунка програма рахує сама:
    s = Seq('sd Назва', [('к', 1, 'Касир', 'actor'), ('с', 5, ': Служба', 'control')], W=17)
    s.msg('к', 'с', '1: зробити()'); s.ret('с', 'к', 'готово'); s.save('файл')
Кожне повідомлення потрапляє до LOG: за ним check.py звіряє рисунки з таблицями й діаграмою класів."""
from uml import *
LOG = {}
KIND = {'boundary': 'b', 'control': 'p', 'entity': 'g', 'store': 'n', None: 'w'}
def full(f, p, q, col=INK, s=1.0):
    d = np.array(q, float) - np.array(p, float); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); q = np.array(q, float)
    f.a.add_patch(Polygon([q, q - d * .32 * s + n * .13 * s, q - d * .32 * s - n * .13 * s], closed=True, fc=col, ec=col, lw=.8, zorder=5.7))
def man(f, x, y, t, s=.8, col=NAVY, size=10):
    f.a.add_patch(Circle((x, y + 1.05 * s), .2 * s, fc='white', ec=col, lw=1.5, zorder=4)); f.line([x, x], [y + .85 * s, y + .38 * s], col, 1.5); f.line([x - .33 * s, x + .33 * s], [y + .68 * s] * 2, col, 1.5); f.line([x - .28 * s, x, x + .28 * s], [y, y + .38 * s, y], col, 1.5); f.text(x, y - .25, t, size, True)
def tag(f, x, Y, t, size=9.5, col=INK, bold=True, h=.5):
    """п'ятикутник з оператором у лівому верхньому куті рамки"""
    o = f.text(x + .14, Y - h / 2, t, size, bold, col, ha='left'); w = f.ext(o)[0] + .42
    f.a.add_patch(Polygon([(x, Y), (x + w, Y), (x + w, Y - h * .55), (x + w - .2, Y - h), (x, Y - h)], closed=True, fc='white', ec=GR, lw=1.1, zorder=4.5)); return w

class Seq:
    B = .13  # пів ширини активації
    def __init__(s, title, lifes, W=17, size=9.5, new=()):
        s.title, s.W, s.size, s.L, s.o, s.new = title, W, size, {k: (x, t, c) for k, x, t, c in lifes}, [], new
    def add(s, op, h, **k): s.o.append(dict(op=op, h=h, **k)); return s
    def msg(s, a, b, t, kind='sync', leaf=False, new=False, gap=0): return s.add('msg', (.68 if a != b else 1.0) + .36 * t.count('\n') + gap, a=a, b=b, t=t, kind=kind, leaf=leaf, new=new)
    def ret(s, a, b, t='', new=False, keep=False): return s.add('ret', .62 if t else .45, a=a, b=b, t=t, new=new, keep=keep)
    def fin(s, a): return s.add('fin', .12, a=a)
    def frag(s, t, x0, x1, guard='', new=False): return s.add('frag', .86, t=t, x0=x0, x1=x1, guard=guard, new=new)
    def els(s, guard, new=False): return s.add('els', .7, guard=guard, new=new)
    def end(s): return s.add('end', .38)
    def ref(s, t, x0, x1, new=False): return s.add('ref', 1.35, t=t, x0=x0, x1=x1, new=new)
    def inv(s, a, t, new=False): return s.add('inv', .78, a=a, t=t, new=new)
    def gap(s, h=.3): return s.add('gap', h)
    def create(s, a, b, t): return s.add('create', 1.0, a=a, b=b, t=t)
    def kill(s, a): return s.add('kill', .5, a=a)
    def save(s, name, draw=None):
        made = {o['b'] for o in s.o if o['op'] == 'create'}; tall = any(c in ('boundary', 'control', 'entity') for _, _, c in s.L.values())
        hd = 1.1 if tall or any(c == 'actor' for _, _, c in s.L.values()) else .8; top = (.75 if s.title else .15); H = top + hd + sum(o['h'] for o in s.o) + .75
        f = F(s.W, H); Y0 = H - top; y = Y0 - hd; end = {}; act = {k: [] for k in s.L}; bars = []; FR = []; sz = s.size; log = LOG.setdefault(name, [])
        if s.title: f.a.add_patch(Rectangle((.05, .05), s.W - .1, H - .1, fc='none', ec=GR, lw=1.1, zorder=1)); tag(f, .05, H - .05, s.title, 10)
        def headbox(k, yt):
            x, t, c = s.L[k]; col = OR if k in s.new else INK
            if c == 'actor': man(f, x, yt - .92, t, .78); return yt - 1.35
            o = f.text(x, 0, t, 9.8, True); w = max(f.ext(o)[0] + .3, 1.85 if c else 1.5); o.remove(); f.texts.remove(o); h = 1.0 if c in ('boundary', 'control', 'entity') else .72; b = rect(f, x - w / 2, yt - h, w, h, KIND.get(c, 'w'))
            if h == 1.0: f.text(x, yt - .27, f'«{c}»', 8.5, color=col); f.text(x, yt - .68, t, 9.8, True, col)
            else: f.text(x, yt - h / 2, t, 9.8, True, col)
            return yt - h
        for k in s.L:
            if k not in made: end[k] = headbox(k, Y0 + (0 if s.L[k][2] != 'actor' else .02))
        start = dict(end); dead = {}
        X = lambda k: s.L[k][0]
        def edge(k, side, extra=0):
            n = len(act[k]) + extra; return X(k) if n == 0 else X(k) + side * s.B + (n - 1) * .1
        def label(t, x1, x2, yy, col, it=False):
            xl, xr = min(x1, x2), max(x1, x2); o = f.text((xl + xr) / 2, yy, t, sz, color=col, va='bottom', italic=it); w = f.ext(o)[0]
            if w > xr - xl - .15: o.set_ha('left'); o.set_x(xl + .1)
            o.set_bbox(dict(fc='white', ec='none', pad=.6, alpha=.95)); o.set_zorder(3.3)
        def guard(t, x, yy, col):
            q = f.text(x, yy, '[' + t + ']', sz, color=col, ha='left'); w = f.ext(q)[0]
            for z in s.L:
                if act[z] and x - .15 < X(z) + .2 and x + w > X(z) - .2: x = X(z) + .28; q.set_x(x)
            q.set_bbox(dict(fc='white', ec='none', pad=.5)); q.set_zorder(4.3)
        for o in s.o:
            y -= o['h']; o['y'] = y; k = o['op']; col = OR if o.get('new') else INK
            if k == 'msg':
                a, b = o['a'], o['b']; log.append((a, b, o['t'].replace('\n', ' '), o['kind'], o['new']))
                if a == b:
                    x = edge(a, 1); yt = y + .55; f.line([x, x + .75], [yt] * 2, col); f.line([x + .75] * 2, [yt, y + .2], col); act[a].append(y + .2); xx = edge(a, 1); f.line([x + .75, xx], [y + .2] * 2, col); full(f, (x + .75, y + .2), (xx, y + .2), col); q = f.text(x + .9, y + .4, o['t'], sz, color=col, ha='left'); q.set_bbox(dict(fc='white', ec='none', pad=.6)); bars.append((a, act[a].pop(), y - .1, len(act[a])))
                    continue
                d = 1 if X(b) > X(a) else -1; x1 = edge(a, d); act[b].append(y); x2 = X(b) if s.L[b][2] == 'actor' else edge(b, -d); f.line([x1, x2], [y, y], col)
                (full if o['kind'] == 'sync' else lambda *z: head(z[0], z[1], z[2], 'open', z[3]))(f, (x1, y), (x2, y), col); label(o['t'], x1, x2, y + .09, col)
                if s.L[b][2] == 'actor': act[b].pop()
                elif o['leaf']: n = len(act[b]) - 1; bars.append((b, act[b].pop(), y - .21, n)); 
            elif k == 'ret':
                a, b = o['a'], o['b']; d = 1 if X(b) > X(a) else -1; x1 = edge(a, d); x2 = edge(b, -d)
                f.line([x1, x2], [y, y], col, 1.2, True); head(f, (x1, y), (x2, y), 'open', col); o['t'] and label(o['t'], x1, x2, y + .06, col)
                if act[a] and not o['keep']: n = len(act[a]) - 1; bars.append((a, act[a].pop(), y, n))
            elif k == 'fin': n = len(act[o['a']]) - 1; bars.append((o['a'], act[o['a']].pop(), y, n))
            elif k == 'frag': yt = y + o['h'] - .26; FR.append([o, yt, []]); q = f.text(0, 0, o['t'], 9.5, True); tw = f.ext(q)[0] + .6; q.remove(); f.texts.remove(q); o['guard'] and guard(o['guard'], o['x0'] + tw, yt - .28, col)
            elif k == 'els': FR[-1][2].append(y + .46); guard(o['guard'], FR[-1][0]['x0'] + .25, y + .18, col)
            elif k == 'end':
                p, yt, E = FR.pop(); x0, x1 = p['x0'], p['x1']; c2 = OR if p.get('new') else GR; yb = y + .1; f.a.add_patch(Rectangle((x0, yb), x1 - x0, yt - yb, fc='none', ec=c2, lw=1.3, zorder=4.2)); tag(f, x0, yt, p['t'], 9.5, OR if p.get('new') else INK)
                for e in E: f.line([x0, x1], [e, e], c2, 1.1, True, z=4.2)
            elif k == 'ref':
                x0, x1 = o['x0'], o['x1']; f.a.add_patch(Rectangle((x0, y + .1), x1 - x0, 1.15, fc='#FAFBFC', ec=OR if o['new'] else GR, lw=1.3, zorder=4.4)); tag(f, x0, y + 1.25, 'ref', 9.5, col); f.text((x0 + x1) / 2 + .2, y + .62, o['t'], sz + .3, color=col); log.append(('', '', 'ref ' + o['t'], 'ref', o['new']))
            elif k == 'inv':
                x = X(o['a']); q = f.text(x, y + .3, o['t'], 9, color=col); w = f.ext(q)[0] + .5; f.a.add_patch(FancyBboxPatch((x - w / 2 + .2, y + .06 + .2), w - .4, .48 - .4 + .02, boxstyle='round,pad=.2', fc='#FFF6EF' if o['new'] else 'white', ec=col, lw=1.1, zorder=4.6))
            elif k == 'create':
                b = o['b']; yy = y + .3; o2 = f.text(0, 0, s.L[b][1], 10, True); w = max(f.ext(o2)[0] + .35, 1.5); o2.remove(); f.texts.remove(o2); start[b] = headbox(b, yy + .36); x1 = edge(o['a'], 1); x2 = X(b) - w / 2; f.line([x1, x2], [yy, yy], col, 1.2, True); head(f, (x1, yy), (x2, yy), 'open', col); label(o['t'], x1, x2, yy + .06, col); log.append((o['a'], b, o['t'], 'create', False))
            elif k == 'kill': x = X(o['a']); dead[o['a']] = y + .2; [f.line([x - .2, x + .2], [y + .2 - .2 * z, y + .2 + .2 * z], INK, 2, z=6) for z in (1, -1)]
        for k in s.L:
            for i, ya in enumerate(act[k]): bars.append((k, ya, y - .1, i))
            f.line([X(k)] * 2, [start[k], dead.get(k, .3)], GR, 1, True, z=1.5)
        for k, ya, yb, n in bars: f.a.add_patch(Rectangle((X(k) - s.B + n * .1, yb), 2 * s.B, ya - yb, fc='white', ec=BLUE, lw=1.1, zorder=3.4 + n * .1))
        s.f, s.Hh = f, H
        if draw: draw(f, s)
        f.save(name)

class Com:
    """комунікація: вершини, зв'язки, біля зв'язку рядки (напрям, текст, нове)"""
    def __init__(s, title, W, H): s.f = F(W, H); s.N = {}; s.t = title; f = s.f; title and (f.a.add_patch(Rectangle((.05, .05), W - .1, H - .1, fc='none', ec=GR, lw=1.1, zorder=1)), tag(f, .05, H - .05, title, 10)); s.log = []
    def node(s, k, x, y, t, c=None, new=False, w=None):
        f = s.f; s.N[k] = [x, y, 0, 0]
        if c == 'actor': man(f, x, y - .4, t, .85); s.N[k][2:] = [.4, .5]; return
        o = f.text(x, y, t, 10, True, OR if new else INK); w = w or f.ext(o)[0] + .5; h = 1.1 if c in ('boundary', 'control', 'entity') else .85; rect(f, x - w / 2, y - h / 2, w, h, KIND.get(c, 'w'), z=3)
        if h == 1.1: o.set_y(y - .18); f.text(x, y + .27, f'«{c}»', 8.5, color=OR if new else INK)
        s.N[k][2:] = [w / 2, h / 2]
    def link(s, a, b, rows, tx=None, ty=None, ha='left', new=False, col=None):
        f = s.f; A, B_ = s.N[a], s.N[b]; col = col or (OR if new else INK); p = np.array(A[:2], float); q = np.array(B_[:2], float); d = (q - p) / np.hypot(*(q - p))
        def cut(c, hw, hh, d): t = min(hw / abs(d[0]) if d[0] else 9e9, hh / abs(d[1]) if d[1] else 9e9); return c + d * t
        p2 = cut(p, A[2], A[3], d); q2 = cut(q, B_[2], B_[3], -d); f.line([p2[0], q2[0]], [p2[1], q2[1]], col, 1.3, z=2)
        m = (p2 + q2) / 2; tx = m[0] if tx is None else tx; ty = m[1] if ty is None else ty
        for i, r in enumerate(rows):
            dr, t = r[0], r[1]; nw = len(r) > 2 and r[2]; yy = ty - i * .5; c = OR if nw else INK; v = d * dr
            o = f.text(tx + .66, yy, t, 9.5, color=c, ha='left'); w = f.ext(o)[0]
            if ha == 'right': o.set_x(tx - w); x0 = tx - w - .34
            else: x0 = tx + .28
            u = np.array([x0, yy]); g = .25 - .06 * abs(v[1]); f.line([(u - v * g)[0], (u + v * .1)[0]], [(u - v * g)[1], (u + v * .1)[1]], c, 1.3, z=4); full(f, u - v * g, u + v * (g + .02), c, .75); s.log.append((a if dr > 0 else b, b if dr > 0 else a, t, 'sync', nw))
    def save(s, name): LOG[name] = s.log; s.f.save(name)
