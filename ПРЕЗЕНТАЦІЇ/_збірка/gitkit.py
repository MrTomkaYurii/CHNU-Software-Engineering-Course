# -*- coding: utf-8 -*-
"""Елементи схем Git: граф комітів, посилання, об'єкти, вікно термінала, різниця (додано з презентацією 10).

Окремий файл, щоб не змінювати deckkit.py та archkit.py: під час імпорту методи додаються до класу Slide.
У розділі презентації пишуть `from gitkit import *`; усе з deckkit і archkit теж доступне.
"""
import math, re
import deckkit
from archkit import *

# вид коміту -> (заливка, контур, колір напису, штрих)
KINDS = {'b': ('blueL', 'blue', 'navy', None), 'g': ('greenL', 'green', 'navy', None), 'o': ('orangeL', 'orange', 'navy', None), 'n': ('white', 'gray', 'navy', None),
         'm': ('navy', 'navy', 'white', None), 'x': ('white', 'gray', 'gray', 'dash'), 'G': ('green', 'green', 'white', None), 'B': ('blue', 'blue', 'white', None), 'O': ('orange', 'orange', 'white', None)}
REFS = {'branch': ('blueL', 'blue', 'navy', None), 'feat': ('greenL', 'green', 'navy', None), 'hot': ('orangeL', 'orange', 'navy', None), 'remote': ('white', 'gray', 'gray', 'dash'), 'tag': ('grayL', 'gray', 'ink', None), 'head': ('navy', None, 'white', None)}

class Graph:
    """Намальований граф: g['C1'] - центр коміту, g.r - радіус, g.p - усі центри."""
    def __init__(s, p, r): s.p, s.r = p, r
    def __getitem__(s, k): return s.p[k]

def git(s, x, y, nodes, edges='', dx=.95, dy=.9, r=.23, pt=15, arrows=True, lw=1.75):
    """Граф комітів. nodes - {назва: (стовпець, рядок, вид[, напис])}, вид із KINDS ('x' - покинутий коміт, штрих).
    edges - 'C2>C1 M>C3,C4': стрілка йде від нащадка до батька. (x, y) - центр клітинки (0, 0)."""
    p = {k: (x + v[0] * dx, y + v[1] * dy) for k, v in nodes.items()}
    for e in edges.split():
        a, bs = e.split('>')
        for b in bs.split(','):
            (x1, y1), (x2, y2) = p[a], p[b]; L = math.dist(p[a], p[b]); ux, uy = (x2 - x1) / L, (y2 - y1) / L; ghost = 'x' in (nodes[a][2], nodes[b][2]) and nodes[a][2] == 'x'
            s.line(x1 + ux * r, y1 + uy * r, x2 - ux * (r + (.03 if arrows else 0)), y2 - uy * (r + (.03 if arrows else 0)), 'gray' if ghost or not arrows else 'navy', lw, 'triangle' if arrows else None, dash='dash' if ghost else None)
    for k, v in nodes.items():
        f, ln, col, ds = KINDS[v[2]]; t = v[3] if len(v) > 3 else k
        s.box(p[k][0] - r, p[k][1] - r, 2 * r, 2 * r, t, pt, f, ln, col, True, 'oval', lw=2, dash=ds, m=0, minpt=9)
    return Graph(p, r)

def ref(s, g, node, name, kind='branch', side='t', head=False, d=.3, off=0, pt=14, h=.3, w=None):
    """Посилання: ярлик гілки, мітки або HEAD зі стрілкою до коміту. side: t, b, l, r; off - зсув уздовж сторони;
    head=True дописує перед ярликом темний HEAD, що вказує на гілку. Повертає BX ярлика."""
    cx, cy = g[node] if isinstance(node, str) else node; r = g.r if g else 0; f, ln, col, ds = REFS[kind]; w = w or max(.62, tw(name, pt, True) + .2)
    if side in 'tb':
        q = -1 if side == 't' else 1; y = cy + q * (r + d) - (h if side == 't' else 0); x = cx + off - w / 2; ya = y + (h if side == 't' else 0)
        s.line(cx + off if abs(off) < r else cx + off, ya, cx + (off if abs(off) < r * .5 else math.copysign(r * .55, off)), cy + q * (r + .03) * (1 if abs(off) < r * .5 else .86), ln or 'navy', 1.5)
    else:
        q = -1 if side == 'l' else 1; x = cx + q * (r + d) - (w if side == 'l' else 0); y = cy + off - h / 2
        s.line(x + (w if side == 'l' else 0), cy + off, cx + q * (r + .03), cy, ln or 'navy', 1.5)
    s.box(x, y, w, h, name, pt, f, ln, col, True, 'pent' if kind == 'tag' and False else 'rect', lw=1.25, dash=ds, m=.03, minpt=11)
    if head:
        z = .62
        if side == 'r': s.box(x + w + .2, y, z, h, 'HEAD', pt - 1, 'navy', None, 'white', True, 'rect', m=.02, minpt=11); s.line(x + w + .2, y + h / 2, x + w, y + h / 2, 'navy', 1.5)
        elif side == 'l': s.box(x - z - .2, y, z, h, 'HEAD', pt - 1, 'navy', None, 'white', True, 'rect', m=.02, minpt=11); s.line(x - .2, y + h / 2, x, y + h / 2, 'navy', 1.5)
        else:
            yy = y - h - .18 if side == 't' else y + h + .18; c = x + w / 2; s.box(c - z / 2, yy, z, h, 'HEAD', pt - 1, 'navy', None, 'white', True, 'rect', m=.02, minpt=11)
            s.line(c, yy + (h if side == 't' else 0), c, y + (0 if side == 't' else h), 'navy', 1.5)
    return BX(x, y, w, h)

def term(s, x, y, w, h, text, title=None, pt=16, minpt=11.5, diff=False, f='bg', grow=False):
    """Вікно термінала. Рядок із «$ » - команда, частина після «  # » - пояснення, рядок із «!» на початку виділено.
    diff=True: рядки з «+» і «-» та заголовок @@ отримують свої кольори. Кегль зменшується, доки все не вміститься."""
    ls = text.strip('\n').split('\n'); th = .34 if title else 0; shown = [l[1:] if l.startswith('!') else l for l in ls]; m = max(len(l) for l in shown); H_ = h - th - .2
    while pt > minpt and (tw('0' * m, pt, mono=True) > w - .3 or len(ls) * pt * 1.19 / 72 > H_): pt -= .25
    if tw('0' * m, pt, mono=True) > w - .2 or len(ls) * pt * 1.19 / 72 > H_ + .08: s.warn(f'термінал не вміщується: {len(ls)} рядків, {m} знаків, {pt} пт')
    if title: s.text(x, y, w, .32, title, 16, 'navy', True)
    sh = s.box(x, y + th, w, h - th, '', f=f, ln='line', shape='rect'); tf = deckkit._frame(sh, (.15, .1, .05, .08), 'm' if grow else 't', wrap=False)
    for i, (raw, l) in enumerate(zip(ls, shown)):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); hot = raw.startswith('!')
        parts = []; k = l.find('  # ') if not diff else -1; a, b = (l, '') if k < 0 else (l[:k], l[k:])
        if diff: col, bold = ('green', True) if l.startswith('+') and not l.startswith('+++') else ('orange', True) if l.startswith('-') and not l.startswith('---') else ('blue', True) if l.startswith('@@') else ('navy', True) if l.startswith('$ ') else ('gray', False) if re.match(r'(diff|index|---|\+\+\+)', l) else ('ink', False)
        else: col, bold = ('orange', True) if hot else ('navy', True) if a.startswith('$ ') else ('gray', False) if a.startswith('# ') else ('ink', False)
        for t, c, bb in ((a, col, bold), (b, 'gray', False)):
            if not t and (b or a): continue
            q = p.add_run(); q.text = t or ' '; q.font.size = Pt(pt); q.font.bold = bb or None; q.font.name = 'Courier New'; deckkit._color(q.font.color, c)
        p.alignment = PP_ALIGN.LEFT; p.space_after = p.space_before = Pt(0)
    return pt

def mw(t, pt, bold=False):
    """Ширина рядка з `кодом`: моноширинні частини виміряно окремо."""
    return max(sum(tw(q, pt, bold or st == 'b', st == 'c') for q, st in deckkit.runs(l)) for l in t.split('\n'))
def mlab(s, cx, cy, t, pt=15, color='navy', bold=True, f='white'):
    """Підпис поверх лінії, у якому може бути `код`: ширина рахується за справжнім шрифтом."""
    ls = t.split('\n'); w = mw(t, pt, bold) + .16; h = len(ls) * lh(pt) + .04
    b = s.box(cx - w / 2, cy - h / 2, w, h, '', f=f, ln=None, shape='rect'); tf = deckkit._frame(b, anchor='m', wrap=False)
    for i, q in enumerate(ls): deckkit._par(tf.paragraphs[0] if i == 0 else tf.add_paragraph(), q, pt, color, bold, 'c')
    return b

def four(s, task, cmd, graph, undo, x=X0, y=5.55, w=W, h=1.22, pt=16):
    """Смуга «Завдання, Команда, Граф, Скасувати»: так подано кожну важливу команду."""
    ws = [w * k for k in (.23, .29, .25, .23)]; xx = x
    for i, (a, t, k) in enumerate(zip(("Завдання", "Команда", "Що стане з графом", "Скасувати"), (task, cmd, graph, undo), ws)):
        c = 'orange' if i == 3 else 'navy' if i == 1 else 'blue'; s.box(xx, y, k - .08, .32, a, 14.5, c, None, 'white', True, 'rect', m=.05); s.box(xx, y + .32, k - .08, h - .32, '', f='white', ln='line', shape='rect')
        s.fit(xx + .08, y + .36, k - .24, h - .4, t, pt, minpt=13, anchor='m'); xx += k

OBJ = {'commit': 'orange', 'tree': 'green', 'blob': 'blue', 'tag': 'gray'}
def gobj(s, x, y, w, h, kind, sha, lines, pt=14, mono=True):
    """Об'єкт Git: смуга з типом і хешем, під нею вміст."""
    c = OBJ[kind]; s.box(x, y, w, .36, f'**{kind}** {sha}', 14.5, c, None, 'white', shape='rect', m=.05, minpt=12); s.box(x, y + .36, w, h - .36, '', f=c + 'L', ln=c, lw=1.25, shape='rect')
    t = '\n'.join(f'`{l}`' if mono and l else l for l in lines); s.fit(x + .1, y + .4, w - .16, h - .44, t, pt, minpt=11.5, anchor='m'); return BX(x, y, w, h)

def area(s, x, y, w, h, name, val='', c='blue', sub='', pt=17, vpt=20):
    """Одна з областей Git: назва вгорі, вміст файлу посередині."""
    s.box(x, y, w, h, '', f=c + 'L', ln=c, lw=1.5, shape='rect'); s.fit(x + .06, y + .06, w - .12, .34, name, pt, minpt=13, color=c if c != 'gray' else 'navy', bold=True, align='c')
    if val: s.box(x + .15, y + .46, w - .3, h - .6 - (.3 if sub else 0), val, vpt, 'white', 'line', 'ink', True, 'rect', minpt=12)
    if sub: s.text(x + .06, y + h - .36, w - .12, .3, sub, 14, 'gray', align='c')
    return BX(x, y, w, h)

def track(s, x, y, w, name, c='blue', pt=15, lab=1.35):
    """Доріжка гілки на схемі робочого процесу: назва ліворуч і лінія."""
    s.text(x, y - .17, lab - .12, .34, name, pt, c, True, 'r', 'm'); s.line(x + lab, y, x + w, y, c + 'M' if c != 'navy' else 'gray', 2, None)

def dot(s, x, y, c='blue', r=.1, f=None): return s.box(x - r, y - r, 2 * r, 2 * r, '', f=f or c + 'L', ln=c, lw=1.75, shape='oval')

for _n, _f in dict(mlab=mlab, git=git, ref=ref, term=term, four=four, gobj=gobj, area=area, track=track, dot=dot).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
