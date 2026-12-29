# -*- coding: utf-8 -*-
"""Елементи для рефакторингу й патернів: вікно коду C#, картка запаху, будова патерна, вкладені обгортки (додано з презентацією 14).

Окремий файл, інші файли набору не змінено: під час імпорту методи додаються до класу Slide.
У розділі презентації пишуть `from patkit import *`; усе з попередніх файлів теж доступне.

s.cs(x, y, w, h, код, заголовок, kind='bad' | 'good' | '')  вікно коду C#: ключові слова, рядки й коментарі мають
    свій вигляд; рядок із «!» на початку виділено. Кегль зменшується, доки код не вміститься. Повертає кегль.
s.pair(до, після, заголовки, …)   два вікна коду поруч з однаковим кеглем: «до» і «після».
s.smell(x, y, w, h, (ознака, причина, наслідок, ліки))      картка запаху.
s.onion(x, y, w, h, [назви])      вкладені прямокутники: обгортка навколо об'єкта, ззовні досередини.
s.iface(x, y, w, назва, операції) інтерфейс UML; s.ghost(…) прямокутник зі штриховою межею.
"""
import re
import deckkit
from testkit import *

KW = set('enum public private protected internal static readonly const class record interface abstract virtual override sealed void int decimal string bool double long object var new return if else for foreach in switch case default break throw try catch when while using get set init is not and or null true false this base out params event await async yield namespace required struct where continue'.split())
TOK = re.compile(r'(//.*$|\$?"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)\'|[A-Za-z_]\w*|\s+|.)')
CMIN = 12

def _cpt(ls, w, h, pt, minpt=11.5):
    m = max(len(l) for l in ls)
    while pt > minpt and (tw('0' * m, pt, mono=True) > w - .26 or len(ls) * pt * 1.19 / 72 > h - .17): pt -= .25
    return pt, m

def cs(s, x, y, w, h, text, title=None, kind='', pt=16, minpt=11.5, f='bg', lang=True):
    """Вікно коду C#."""
    ls = text.strip('\n').split('\n'); shown = [l[1:] if l.startswith('!') else l for l in ls]; th = .36 if title else 0; hh = h - th
    pt, m = _cpt(shown, w, hh, pt, minpt)
    if tw('0' * m, pt, mono=True) > w - .2 or len(ls) * pt * 1.19 / 72 > hh - .1: s.warn(f'код не вміщується: {len(ls)} рядків, {m} знаків, {pt} пт, «{shown[0][:30]}»')
    elif pt < CMIN: s.warn(f'код дрібний: {pt} пт, {m} знаків, «{shown[0][:30]}»')
    c = {'bad': 'orange', 'good': 'green'}.get(kind, 'navy')
    if title: s.text(x, y, w, .33, {'bad': '✗  ', 'good': '✓  '}.get(kind, '') + title, 16.5, c, True, anchor='m')
    sh = s.box(x, y + th, w, hh, '', f=f, ln=c + 'M' if kind else 'line', shape='rect', lw=1.25 if kind else 1); tf = deckkit._frame(sh, (.14, .08, .04, .06), 't', wrap=False)
    for i, (raw, l) in enumerate(zip(ls, shown)):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); hot = raw.startswith('!'); parts = []
        for t in TOK.findall(l) if lang else [l]:
            if t.startswith('//'): k = ('gray', False)
            elif hot: k = ('orange', True)
            elif lang and t in KW: k = ('blue', True)
            elif lang and t[:1] in '"$\'' and len(t) > 1: k = ('green', False)
            else: k = ('ink', False)
            if parts and (parts[-1][1] == k or not t.strip()): parts[-1][0] += t
            else: parts.append([t, k])
        for t, (col, b) in parts or [[' ', ('ink', False)]]:
            q = p.add_run(); q.text = t; q.font.size = Pt(pt); q.font.bold = b or None; q.font.name = 'Courier New'; deckkit._color(q.font.color, col)
        p.alignment = PP_ALIGN.LEFT; p.space_after = p.space_before = Pt(0)
    return pt

def pair(s, a, b, ta='До', tb='Після', y=Y0, h=H, k=.5, gap=.3, pt=16, kinds=('bad', 'good'), x=X0, w=W):
    """Два вікна коду поруч, спільний кегль. k - частка лівого."""
    wa = (w - gap) * k; wb = w - gap - wa; q = pt
    for t, ww in ((a, wa), (b, wb)): q = min(q, _cpt([l.lstrip('!') for l in t.strip('\n').split('\n')], ww, h - .36, pt)[0])
    s.cs(x, y, wa, h, a, ta, kinds[0], q); s.cs(x + wa + gap, y, wb, h, b, tb, kinds[1], q); return q

def smell(s, x, y, w, h, parts, pt=18, lw=1.35, labels=('Ознака', 'Причина', 'Наслідок', 'Ліки')):
    """Картка запаху: чотири рядки з підписом ліворуч; висота рядка за обсягом тексту."""
    cols = ('orange', 'gray', 'gray', 'green'); iw = w - lw - .28
    need = lambda p: [max(.44, sum(deckkit.nlines2(q, iw, p, False) for q in t.split('\n')) * lh(p) + .14) for t in parts]
    while pt > 14 and sum(need(pt)) + .06 * (len(parts) - 1) > h: pt -= .5
    hs = need(pt)
    if sum(hs) + .06 * (len(parts) - 1) > h + .04: s.warn(f'картка запаху не вміщується: {sum(hs):.2f} > {h:.2f}')
    e = min(.22, max(0, h - sum(hs) - .06 * (len(parts) - 1)) / len(parts)); yy = y
    for t, l, c, k in zip(parts, labels, cols, hs):
        k += e; s.box(x, yy, lw, k, l, 16.5, c, None, 'white', True, 'rect', m=.05); s.box(x + lw, yy, w - lw, k, '', f=c + 'L' if c != 'gray' else 'white', ln=c + 'M', shape='rect'); s.text(x + lw + .14, yy, iw, k, t, pt, anchor='m'); yy += k + .06
    return yy - .06

def onion(s, x, y, w, h, names, pt=16, d=.42, side=.22, cols=None):
    """Вкладені обгортки: names ззовні досередини; остання - справжній об'єкт."""
    n = len(names)
    for i, t in enumerate(names):
        c = (cols or ['blue'] * (n - 1) + ['navy'])[i]; last = i == n - 1; xx, yy, ww, hh = x + i * side, y + i * d, w - 2 * i * side, h - i * (d + side)
        s.box(xx, yy, ww, hh, t if last else '', pt, 'navy' if last else c + 'L', None if last else c, 'white' if last else 'navy', True, 'rect', lw=1.5, minpt=12)
        if not last: s.text(xx + .1, yy + .05, ww - .2, .32, t, pt, c, True)

def iface(s, x, y, w, name, ops=None, **k): return s.cls(x, y, w, name, None, ops, st='interface', f=k.pop('f', 'white'), **k)
def ghost(s, x, y, w, h, t='', pt=14, color='gray'):
    s.box(x, y, w, h, '', f=None, ln=color, lw=1.5, dash='dash', shape='rect')
    if t: s.text(x + .1, y + .05, w - .2, .3, t, pt, color, True)

for _n, _f in dict(cs=cs, pair=pair, smell=smell, onion=onion, iface=iface, ghost=ghost).items():
    assert not hasattr(Slide, _n), _n   # нічого наявного не перекриваємо
    setattr(Slide, _n, _f)
