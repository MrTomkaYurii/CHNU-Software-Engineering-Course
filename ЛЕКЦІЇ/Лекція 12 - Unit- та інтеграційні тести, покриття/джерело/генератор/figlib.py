# -*- coding: utf-8 -*-
"""Рисунки в сантиметрах: розмір шрифту на рисунку = розмір у документі (вставляти з шириною W)."""
import os, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch, Ellipse, Rectangle, Wedge, Circle
plt.rcParams.update({'font.family': 'Arial', 'font.size': 10, 'axes.linewidth': .8, 'svg.fonttype': 'none'})
NAVY, BLUE, LB, GREEN, LG, OR, LO, PU, LP, GR, LGR, INK = '#1F3A5F', '#2F6DA8', '#DCE8F4', '#2E7D4F', '#DDF0E4', '#C4622D', '#FBE6D9', '#6A4C93', '#E8E0F2', '#6B7680', '#EEF1F4', '#1B2430'
C = {'b': (LB, BLUE), 'g': (LG, GREEN), 'o': (LO, OR), 'p': (LP, PU), 'n': (LGR, GR), 'w': ('white', GR), 'N': (NAVY, NAVY), 'B': (BLUE, BLUE), 'O': (OR, OR), 'G': (GREEN, GREEN), 'P': (PU, PU)}
OUT = None; BAD = []

class F:
    def __init__(s, w, h, axis=True):
        s.w, s.h = w, h; s.f = plt.figure(figsize=(w / 2.54, h / 2.54)); s.r = s.f.canvas.get_renderer()
        s.a = s.f.add_axes([0, 0, 1, 1]); s.a.set_xlim(0, w); s.a.set_ylim(0, h); s.a.axis('off'); s.texts = []
    def ext(s, t):
        b = t.get_window_extent(s.r); k = 2.54 / s.f.dpi; return b.width * k, b.height * k, b.x0 * k, b.y0 * k
    def text(s, x, y, t, size=10, bold=False, color=INK, ha='center', va='center', wrap=None, italic=False, rot=0, bg=None):
        o = s.a.text(x, y, t, fontsize=size, fontweight='bold' if bold else 'normal', color=color, ha=ha, va=va, style='italic' if italic else 'normal', rotation=rot, linespacing=1.12, zorder=6)
        if bg: o.set_bbox(dict(fc=bg, ec='none', pad=1.2))
        if wrap:
            out = []
            for ln in t.split('\n'):
                cur = ''
                for wd in ln.split(' '):
                    o.set_text((cur + ' ' + wd).strip())
                    if s.ext(o)[0] > wrap and cur: out.append(cur); cur = wd
                    else: cur = (cur + ' ' + wd).strip()
                out.append(cur)
            o.set_text('\n'.join(out))
        s.texts.append(o); return o
    def fit(s, o, x, y, w, h, t):
        W, H, X, Y = s.ext(o)
        if W > w + .02 or H > h + .02: BAD.append(f'{s.name if hasattr(s,"name") else ""}: «{t[:34]}» {W:.1f}x{H:.1f} > {w:.1f}x{h:.1f}')
    def box(s, x, y, w, h, t='', c='b', size=10, bold=False, r=.12, lw=1.1, tc=None, va='center', dash=False, pad=.12):
        fc, ec = C[c]
        s.a.add_patch(FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f'round,pad={r}', fc=fc, ec=ec, lw=lw, ls='--' if dash else '-', zorder=2))
        if t:
            tc = tc or ('white' if c in 'NBOGP' else INK)
            o = s.text(x + w / 2, y + h / 2 if va == 'center' else y + h - .18, t, size, bold, tc, va=va, wrap=w - 2 * pad); s.fit(o, x, y, w - pad, h - .08, t)
        return x, y, w, h
    def poly(s, pts, c='b', t='', size=10, lw=1.1, tc=None, at=None, wrap=None, bold=False):
        fc, ec = C[c]; s.a.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=2))
        if t:
            p = np.array(pts); q = at or p.mean(0); s.text(*q, t, size, bold, tc or ('white' if c in 'NBOGP' else INK), wrap=wrap)
    def diamond(s, x, y, w, h, t, c='o', size=9.5):
        s.poly([(x - w / 2, y), (x, y + h / 2), (x + w / 2, y), (x, y - h / 2)], c, t, size, at=(x, y), wrap=w * .62)
    def arrow(s, a, b, col=INK, lw=1.3, dash=False, rad=0, style='-|>', t=None, tp=.5, off=(0, .25), size=9, z=3, ms=11):
        s.a.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=ms, color=col, lw=lw, ls='--' if dash else '-', connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0, zorder=z))
        if t: s.text(a[0] + (b[0] - a[0]) * tp + off[0], a[1] + (b[1] - a[1]) * tp + off[1], t, size, color=col, bg='white')
    def path(s, pts, col=INK, lw=1.3, dash=False, head=True):
        for p, q in zip(pts[:-2], pts[1:-1]): s.a.plot([p[0], q[0]], [p[1], q[1]], color=col, lw=lw, ls='--' if dash else '-', zorder=3, solid_capstyle='round')
        s.arrow(pts[-2], pts[-1], col, lw, dash, style='-|>' if head else '-')
    def line(s, xs, ys, col=INK, lw=1.3, dash=False, z=3): s.a.plot(xs, ys, color=col, lw=lw, ls='--' if dash else '-', zorder=z)
    def save(s, name, dpi=300):
        for o in s.texts:
            W, H, X, Y = s.ext(o)
            if X < -.02 or Y < -.02 or X + W > s.w + .02 or Y + H > s.h + .02: BAD.append(f'{name}: за межами «{o.get_text()[:30]}»')
        B = [(o, s.ext(o)) for o in s.texts if o.get_text().strip()]
        for i, (o, (W, H, X, Y)) in enumerate(B):
            for q, (W2, H2, X2, Y2) in B[i + 1:]:
                if min(X + W, X2 + W2) - max(X, X2) > .08 and min(Y + H, Y2 + H2) - max(Y, Y2) > .08: BAD.append(f'{name}: накладання «{o.get_text()[:22]}» / «{q.get_text()[:22]}»')
        s.f.savefig(os.path.join(OUT, name + '.png'), dpi=dpi, facecolor='white'); plt.close(s.f)
