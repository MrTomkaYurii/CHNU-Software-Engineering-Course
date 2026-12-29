# -*- coding: utf-8 -*-
"""Спільний код презентацій курсу ТСПП.

Тут лише оформлення: тема, макети, блоки тексту, таблиці, фігури, діаграми.
Зміст слайдів лежить окремо, у теці кожної презентації: джерело/slides.py.
Усі елементи створюються як рідні об'єкти PowerPoint, тож їх можна правити вручну.
Одиниці координат: дюйми. Розмір слайда: 13,333 x 7,5.
"""
import copy, math, os, re, sys
from lxml import etree
from PIL import ImageFont, Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION, XL_MARKER_STYLE
from pptx.enum.dml import MSO_THEME_COLOR as TC, MSO_LINE
from pptx.enum.shapes import MSO_SHAPE as SH, MSO_CONNECTOR as CN
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt, Emu

# ---------------------------------------------------------------- тема
# Палітра всіх презентацій курсу задана тут: білий фон, сіро-сині тони, один приглушений
# колір-акцент для головного. Щоб змінити вигляд усіх лекцій, правте лише ці рядки.
THEME = dict(name='TSPP', head='Calibri', body='Calibri', colors=dict(
    dk1='222B35', lt1='FFFFFF', dk2='2C3E50', lt2='F4F6F8',
    accent1='46627F', accent2='9A5B45', accent3='566F68',
    accent4='6B7280', accent5='66707C', accent6='5A6F80',
    hlink='46627F', folHlink='6B7280'))
# ім'я -> (колір теми, яскравість). Назви відтінків умовні: blue сіро-синій, orange акцент,
# green сіро-зелений, purple і gray сірі, teal сіро-блакитний.
COL = {
    'ink': (TC.TEXT_1, 0), 'white': (TC.BACKGROUND_1, 0), 'navy': (TC.TEXT_2, 0), 'bg': (TC.BACKGROUND_2, 0),
    'blue': (TC.ACCENT_1, 0), 'orange': (TC.ACCENT_2, 0), 'green': (TC.ACCENT_3, 0),
    'purple': (TC.ACCENT_4, 0), 'gray': (TC.ACCENT_5, 0), 'teal': (TC.ACCENT_6, 0),
}
for _k in ('blue', 'orange', 'green', 'purple', 'gray', 'teal', 'navy'):
    COL[_k + 'L'] = (COL[_k][0], 0.93 if _k == 'navy' else 0.9)   # ледь помітна заливка
    COL[_k + 'M'] = (COL[_k][0], 0.6)    # середній: межі, лінії
COL['line'] = (TC.ACCENT_5, 0.6)
DARK = ('navy', 'blue', 'green', 'orange', 'teal', 'gray')   # заливки, на яких текст білий

X0, Y0, W, H = 0.55, 1.42, 12.23, 5.36      # робоче поле слайда
MINPT = 14                                  # найменший кегль основного тексту
WARN = []                                   # зауваження збірки

# ---------------------------------------------------------------- вимірювання тексту
_FONTS = {}
def _find(names):
    dirs = ['/usr/share/fonts/truetype/crosextra', '/usr/share/fonts/truetype/liberation',
            os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts'),
            '/Library/Fonts/Microsoft', '/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts']
    for d in dirs:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p): return p
    raise SystemExit('Не знайдено шрифт для вимірювання тексту: ' + ', '.join(names))
def font(bold=False, mono=False):
    k = (bold, mono)
    if k not in _FONTS:
        n = {(False, False): ['Carlito-Regular.ttf', 'calibri.ttf', 'Calibri.ttf'],
             (True, False): ['Carlito-Bold.ttf', 'calibrib.ttf', 'Calibrib.ttf'],
             (False, True): ['LiberationMono-Regular.ttf', 'cour.ttf'],
             (True, True): ['LiberationMono-Bold.ttf', 'courbd.ttf']}[k]
        _FONTS[k] = ImageFont.truetype(_find(n), 200)
    return _FONTS[k]
def tw(s, pt, bold=False, mono=False):
    """Ширина рядка в дюймах."""
    return font(bold, mono).getlength(s) / 200 * pt / 72

RUN = re.compile(r'(\*\*.+?\*\*|__.+?__|`.+?`)')
def runs(s):
    """**жирний**, __курсив__, `код` -> [(текст, стиль)]"""
    out = []; s = re.sub(r'(\d) (%|млн|тис|грн|год|м\b|км|с\b|днів|дні|хв)', '\\1\u00a0\\2', s); s = re.sub(r'(№|рис\.|табл\.) (\d)', '\\1\u00a0\\2', s)
    s = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', '\u00a0', s)   # тисячі не розриваємо
    for p in RUN.split(s):
        if not p: continue
        if p.startswith('**'): out.append((p[2:-2], 'b'))
        elif p.startswith('__'): out.append((p[2:-2], 'i'))
        elif p.startswith('`'): out.append((p[1:-1], 'c'))
        else: out.append((p, ''))
    return out
def nlines(s, w, pt, bold=False, mono=False):
    """Скільки рядків займе абзац завширшки w дюймів."""
    total = 0
    for part in s.split('\n'):
        toks = []
        for t, st in runs(part):
            for m in re.finditer(r'[^ ]+ *', t):
                toks.append((m.group(), bold or st == 'b', mono or st == 'c'))
        x, n = 0, 1
        for t, b, m in toks:
            full, core = tw(t, pt, b, m), tw(t.rstrip(), pt, b, m)
            if x + core > w * 0.985 and x > 0: n += 1; x = 0
            if core > w * 1.0: WARN.append(f'слово не вміщується: «{t.strip()}» ({w:.2f} д., {pt} пт)')
            x += full
        total += n
    return total
LH = 1.2  # висота рядка Calibri відносно кегля
def lh(pt): return pt * LH / 72

# ---------------------------------------------------------------- дрібні помічники XML
def _color(c, spec):
    th, br = COL[spec]
    c.theme_color = th
    if br: c.brightness = br
def fill(sh, spec):
    if spec is None: sh.fill.background()
    else:
        sh.fill.solid(); _color(sh.fill.fore_color, spec)
def line(sh, spec, w=1.0, dash=None):
    if spec is None: sh.line.fill.background()
    else:
        sh.line.fill.solid(); _color(sh.line.color, spec); sh.line.width = Pt(w)
        if dash: sh.line.dash_style = {'dash': MSO_LINE.DASH, 'dot': MSO_LINE.ROUND_DOT, 'dashdot': MSO_LINE.DASH_DOT}[dash]
def _noshadow(sh):
    st = sh._element.find(qn('p:style'))
    if st is not None: sh._element.remove(st)
def _arrow(conn, head='triangle', tail=None):
    ln = conn.line._get_or_add_ln()
    for tag, v in (('a:headEnd', tail), ('a:tailEnd', head)):
        if v:
            e = etree.SubElement(ln, qn(tag)); e.set('type', v); e.set('w', 'med'); e.set('len', 'med')

def _par(p, s, pt, color='ink', bold=False, align=None, mono=False, after=0, bullet=None, ital=False, spacing=None):
    for t, st in runs(s):
        r = p.add_run(); r.text = t; f = r.font
        f.size = Pt(pt); f.bold = bool(bold or st == 'b'); f.italic = bool(ital or st == 'i') or None
        _color(f.color, color)
        if mono or st == 'c': f.name = 'Courier New'
    if align: p.alignment = {'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT, 'l': PP_ALIGN.LEFT}[align]
    p.space_after = Pt(after); p.space_before = Pt(0)
    pPr = p._p.get_or_add_pPr()
    if bullet:
        ind = 0.2 if bullet == '•' else 0.3
        pPr.set('marL', str(int(ind * 914400))); pPr.set('indent', str(int(-ind * 914400)))
        cl = etree.SubElement(pPr, qn('a:buClr')); sc = etree.SubElement(cl, qn('a:schemeClr')); sc.set('val', 'accent1')
        if bullet == '•':
            fo = etree.SubElement(pPr, qn('a:buFont')); fo.set('typeface', 'Arial')
            b = etree.SubElement(pPr, qn('a:buChar')); b.set('char', '•')
        else:
            fo = etree.SubElement(pPr, qn('a:buFont')); fo.set('typeface', '+mj-lt')
            b = etree.SubElement(pPr, qn('a:buAutoNum')); b.set('type', 'arabicPeriod')
            if bullet > 1 and False: b.set('startAt', str(bullet))
def _frame(sh, m=(0, 0, 0, 0), anchor='t', wrap=True):
    tf = sh.text_frame; tf.word_wrap = wrap
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = [Inches(v) for v in m]
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    return tf

# ---------------------------------------------------------------- блоки для stack()
class P:      # абзаци
    def __init__(s, text, color='ink', bold=False, scale=1.0, align=None): s.t, s.color, s.bold, s.k, s.align = text, color, bold, scale, align
class B:      # маркований список
    def __init__(s, *items, head=None): s.items, s.head, s.num = items, head, False
class N(B):   # нумерований список
    def __init__(s, *items, head=None): s.items, s.head, s.num = items, head, True
KIND = {'def': ('Означення', 'blue'), 'rule': ('Правило', 'navy'), 'ex': ('Приклад', 'gray'), 'case': ('Кейс «Система замовлень»', 'gray'),
        'warn': ('Увага', 'orange'), 'hist': ('Історія', 'gray'), 'proj': ('Реальний проєкт', 'gray'), 'q': ('Питання до аудиторії', 'blue'), 'sum': ('Висновок', 'navy')}
class C:      # виноска: означення, правило, приклад, кейс...
    def __init__(s, kind, title, *body, num=False): s.kind, s.title, s.body, s.num = kind, title, body, num
class CODE:   # зразок документа моноширинним шрифтом
    def __init__(s, text, title=None, top=14): s.t, s.title, s.top = text.strip('\n'), title, top   # top - найбільший кегль
class GAP:
    def __init__(s, h=0.1): s.h = h

class BX:     # розміри накресленого елемента; l, r, t, b - точки на його сторонах (частка від 0 до 1)
    def __init__(s, x, y, w, h): s.x, s.y, s.w, s.h = x, y, w, h
    def l(s, k=.5): return s.x, s.y + s.h * k
    def r(s, k=.5): return s.x + s.w, s.y + s.h * k
    def t(s, k=.5): return s.x + s.w * k, s.y
    def b(s, k=.5): return s.x + s.w * k, s.y + s.h

class Slide:
    SAME = False   # True: cols() бере один кегль для всіх стовпців (вмикає slides.py презентації)
    def __init__(s, deck, sl, info): s.d, s.s, s.info = deck, sl, info
    # ---- текст і фігури
    def text(s, x, y, w, h, t, pt=14, color='ink', bold=False, align=None, anchor='t', ital=False, name=None):
        tb = s.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = _frame(tb, anchor=anchor)
        ps = t.split('\n'); need = sum(nlines(q, w, pt, bold) for q in ps) * lh(pt)
        if need > h + 0.06: s.warn(f'текст «{t[:40]}» {need:.2f} > {h:.2f}')
        for i, q in enumerate(ps): _par(tf.paragraphs[0] if i == 0 else tf.add_paragraph(), q, pt, color, bold, align, ital=ital)
        if name: tb.name = name
        return tb
    def box(s, x, y, w, h, t='', pt=14, f='white', ln='line', color='ink', bold=False, shape='round', align='c', anchor='m', lw=1.0, dash=None, m=0.08, minpt=11, r=0.09, ital=False):
        kinds = {'round': SH.ROUNDED_RECTANGLE, 'rect': SH.RECTANGLE, 'oval': SH.OVAL, 'dia': SH.DIAMOND, 'chev': SH.CHEVRON, 'pent': SH.PENTAGON,
                 'para': SH.PARALLELOGRAM, 'doc': SH.FLOWCHART_DOCUMENT, 'cyl': SH.CAN, 'tri': SH.ISOSCELES_TRIANGLE, 'note': SH.FOLDED_CORNER, 'arrow': SH.RIGHT_ARROW, 'darrow': SH.DOWN_ARROW, 'hex': SH.HEXAGON, 'cloud': SH.CLOUD}
        sh = s.s.shapes.add_shape(kinds[shape], Inches(x), Inches(y), Inches(w), Inches(h)); _noshadow(sh)
        if shape == 'round': sh.adjustments[0] = min(0.5, r / min(w, h))
        if shape in ('chev', 'pent'): sh.adjustments[0] = min(0.5, 0.18 / h)
        fill(sh, f); line(sh, ln, lw, dash)
        tf = _frame(sh, (m, 0.03, m, 0.03), anchor)
        if t:
            iw = {'dia': w * 0.62, 'oval': w * 0.76, 'chev': w - 0.5, 'pent': w - 0.35, 'hex': w * .75, 'cloud': w * .7}.get(shape, w - 2 * m)
            ih = {'dia': h * 0.62, 'oval': h * 0.8}.get(shape, h - 0.06)
            if shape in ('dia', 'oval', 'hex', 'cloud'): tf.margin_left = tf.margin_right = 0
            p = pt
            def bad(p):
                ws = [q for q in re.split(r'[ \n]+', re.sub(r'\*\*|__|`', '', t))]
                return sum(nlines2(q, iw, p, bold) for q in t.split('\n')) * lh(p) > ih + .02 or any(tw(q, p, bold or '**' in t) > iw for q in ws)
            while p > minpt and bad(p): p -= 0.5
            if bad(p): s.warn(f'фігура «{t[:30]}» не вміщує текст ({w:.2f}x{h:.2f}, {p} пт)')
            for i, q in enumerate(t.split('\n')): _par(tf.paragraphs[0] if i == 0 else tf.add_paragraph(), q, p, color, bold, align, ital=ital)
        return sh
    def warn(s, m): WARN.append(f'слайд {s.info["n"]}: {m}')
    def line(s, x1, y1, x2, y2, color='navy', w=1.5, head='triangle', tail=None, dash=None):
        c = s.s.shapes.add_connector(CN.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)); _noshadow(c)
        line(c, color, w, dash); _arrow(c, head, tail); return c
    def path(s, pts, color='navy', w=1.5, head='triangle', dash=None, closed=False, f=None):
        """Ламана (лікті, спіраль) однією фігурою."""
        fb = s.s.shapes.build_freeform(int(pts[0][0] * 914400), int(pts[0][1] * 914400), scale=1.0)
        fb.add_line_segments([(int(a * 914400), int(b * 914400)) for a, b in pts[1:]], close=closed)
        sh = fb.convert_to_shape(); _noshadow(sh); fill(sh, f); line(sh, color, w, dash)
        if head: _arrow(sh, head)
        return sh
    def link(s, a, b, ia, ib, color='navy', w=1.5, head='triangle', dash=None, kind='s', tail=None):
        """З'єднувач, приклеєний до фігур: ia, ib - номери точок (0 верх, 1 ліво, 2 низ, 3 право)."""
        c = s.s.shapes.add_connector(CN.STRAIGHT if kind == 's' else CN.ELBOW, 0, 0, 0, 0); _noshadow(c)
        c.begin_connect(a, ia); c.end_connect(b, ib); line(c, color, w, dash); _arrow(c, head, tail); return c
    # ---- елементи UML
    def init(s, x, y, r=.13): return s.box(x - r, y - r, 2 * r, 2 * r, '', f='ink', ln=None, shape='oval')
    def final(s, x, y, r=.17):
        a = s.box(x - r, y - r, 2 * r, 2 * r, '', f='white', ln='ink', lw=1.5, shape='oval'); s.box(x - r * .55, y - r * .55, 1.1 * r, 1.1 * r, '', f='ink', ln=None, shape='oval'); return a
    def bar(s, x, y, w): return s.box(x, y, w, .07, '', f='ink', ln=None, shape='rect')
    def lifelines(s, names, xs, y, h, w=1.7, pt=15):
        for n, x in zip(names, xs): s.box(x - w / 2, y, w, .5, n, pt, 'blueL', 'blue', shape='rect'); s.line(x, y + .5, x, y + h, 'gray', 1, None, dash='dash')
    def msg(s, x1, x2, y, t, ret=False, pt=14, w=None):
        s.line(x1, y, x2, y, 'navy', 1.5, 'arrow' if ret else 'triangle', dash='dash' if ret else None); a = min(x1, x2); ww = abs(x2 - x1); s.text(a + .05, y - .29, ww - .1, .27, t, pt, 'ink', align='c')
    # ---- вертикальний стос блоків
    def stack(s, x, y, w, h, blocks, maxpt=18, minpt=MINPT, spread=True, gap=0.14, anchor='t'):
        pt = maxpt
        nw = len(WARN)
        while True:
            del WARN[nw:]; hs = [s._bh(b, w, pt) for b in blocks]; tot = sum(hs) + gap * (len(blocks) - 1)
            if tot <= h or pt <= minpt: break
            pt -= 0.5
        if tot > h + 0.05: s.warn(f'стос не вміщується: {tot:.2f} > {h:.2f} при {pt} пт (x={x:.1f})')
        g = gap
        if spread and len(blocks) > 1: g = min(gap + 0.16, gap + (h - tot) / (len(blocks) - 1)) if tot < h else gap
        yy = y + (max(0, (h - sum(hs) - g * (len(blocks) - 1))) / 2 if anchor == 'm' else 0)
        for b, bh in zip(blocks, hs): s._draw(b, x, yy, w, bh, pt); yy += bh + g
        return pt, yy - g
    def _bh(s, b, w, pt):
        gapp = 5 / 72
        if isinstance(b, GAP): return b.h
        if isinstance(b, P):
            q = pt * b.k; ps = b.t.split('\n'); return sum(nlines(t, w, q, b.bold) for t in ps) * lh(q) + gapp * (len(ps) - 1) + .02
        if isinstance(b, B):
            ind = 0.3 if b.num else 0.2
            h = sum(nlines(t, w - ind, pt) for t in b.items) * lh(pt) + gapp * (len(b.items) - 1) + .02
            if b.head: h += nlines(b.head, w, pt, True) * lh(pt) + gapp
            return h
        if isinstance(b, C):
            iw = w - 0.36; h = 0.2 + nlines(s._ctitle(b), iw, pt, True) * lh(pt)
            for i, t in enumerate(b.body):
                li = t.startswith('- ') or b.num; h += nlines(t[2:] if t.startswith('- ') else t, iw - ((0.3 if b.num else 0.2) if li else 0), pt) * lh(pt) + 3 / 72
            return h
        if isinstance(b, CODE):
            c = s._cpt(b, w, pt); return 0.28 + len(b.t.split('\n')) * c * 1.19 / 72 + (lh(pt) if b.title else 0)
        raise TypeError(b)
    def _ctitle(s, b):
        k = KIND[b.kind][0]; return f'{k}. {b.title}' if b.title else k
    def _cpt(s, b, w, pt):
        m = max(len(l) for l in b.t.split('\n')); c = min(pt - 1, b.top)
        while c > 11.5 and tw('0' * m, c, mono=True) > w - 0.3: c -= 0.25
        if tw('0' * m, c, mono=True) > w - 0.25: s.warn(f'код задовгий: {m} знаків')
        return c
    def _draw(s, b, x, y, w, h, pt):
        if isinstance(b, GAP): return
        if isinstance(b, (P, B)):
            tb = s.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = _frame(tb); first = True
            def nxt():
                nonlocal first
                p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False; return p
            if isinstance(b, P):
                ps = b.t.split('\n')
                for i, t in enumerate(ps): _par(nxt(), t, pt * b.k, b.color, b.bold, b.align, after=5 if i < len(ps) - 1 else 0)
            else:
                if b.head: _par(nxt(), b.head, pt, 'navy', True, after=5)
                for i, t in enumerate(b.items): _par(nxt(), t, pt, bullet=(i + 1 if b.num else '•'), after=5 if i < len(b.items) - 1 else 0)
        elif isinstance(b, C):
            col = KIND[b.kind][1]
            sh = s.s.shapes.add_shape(SH.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)); _noshadow(sh)
            sh.adjustments[0] = min(.5, 0.08 / min(w, h)); fill(sh, col + 'L'); line(sh, col + 'M', 1)
            tf = _frame(sh, (0.18, 0.09, 0.18, 0.07), 't')
            p = tf.paragraphs[0]; _par(p, s._ctitle(b), pt, col, True, 'l', after=3)
            for i, t in enumerate(b.body):
                li = t.startswith('- ')
                _par(tf.add_paragraph(), t[2:] if li else t, pt, 'ink', align='l', after=3 if i < len(b.body) - 1 else 0, bullet=(i + 1 if b.num else '•' if li else None))
        elif isinstance(b, CODE):
            c = s._cpt(b, w, pt); yy = y
            if b.title: s.text(x, y, w, lh(pt) + .02, b.title, pt, 'navy', True); yy += lh(pt); h -= lh(pt)
            sh = s.s.shapes.add_shape(SH.RECTANGLE, Inches(x), Inches(yy), Inches(w), Inches(h)); _noshadow(sh)
            fill(sh, 'white'); line(sh, 'line', 1); tf = _frame(sh, (0.15, 0.1, 0.08, 0.08), 't', wrap=False)
            for i, t in enumerate(b.t.split('\n')): _par(tf.paragraphs[0] if i == 0 else tf.add_paragraph(), t or ' ', c, 'ink', mono=True, align='l')
    def cols(s, *parts, y=Y0, h=H, gap=0.35, ws=None, maxpt=18, spread=True):
        """Кілька стосів поруч."""
        ws = ws or [1] * len(parts); tot = W - gap * (len(parts) - 1); x = X0
        if s.SAME and len(parts) > 1:   # спільний кегль для сусідніх стовпців
            nw = len(WARN)
            while maxpt > MINPT and any(p and sum(s._bh(b, tot * k / sum(ws), maxpt) for b in p) + .14 * (len(p) - 1) > h for p, k in zip(parts, ws)): maxpt -= .5
            del WARN[nw:]
        for p, k in zip(parts, ws):
            w = tot * k / sum(ws)
            if p: s.stack(x, y, w, h, p, maxpt=maxpt, spread=spread)
            x += w + gap
    # ---- таблиця
    def table(s, rows, ws, x=X0, y=Y0, w=W, h=H, pt=16, minpt=12, align=None, bold1=True, hl=None, head='navy', grow=True):
        """rows[0] - заголовок. ws - частки ширини. hl: {(рядок, стовпець): колір заливки}."""
        k = w / sum(ws); ws = [v * k for v in ws]; mx, my = 0.09, 0.05
        def heights(p):
            return [max(nlines(c, ws[j] - 2 * mx, p, bold=(i == 0 or (bold1 and j == 0))) for j, c in enumerate(r)) * lh(p) + 2 * my + 0.01 for i, r in enumerate(rows)]
        nw = len(WARN)
        while True:
            del WARN[nw:]; hs = heights(pt)
            wide = any(tw(q, pt, i == 0 or (bold1 and j == 0)) > ws[j] - 2 * mx for i, r in enumerate(rows) for j, c in enumerate(r) for q in re.sub(r'\*\*|__|`', '', c).split())
            if (sum(hs) <= h and not wide) or pt <= minpt: break
            pt -= 0.5
        if sum(hs) > h + .05 or wide: s.warn(f'таблиця: {sum(hs):.2f} > {h:.2f} при {pt} пт, широке слово: {wide}')
        if grow:
            e = min(0.16, max(0, h - sum(hs)) / len(hs)); hs = [v + e for v in hs]
        gf = s.s.shapes.add_table(len(rows), len(ws), Inches(x), Inches(y), Inches(w), Inches(sum(hs))); t = gf.table
        tp = t._tbl.tblPr; tp.set('firstRow', '1'); tp.set('bandRow', '0')
        sid = tp.find(qn('a:tableStyleId')); sid.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'
        for j, v in enumerate(ws): t.columns[j].width = Inches(v)
        for i, r in enumerate(rows):
            t.rows[i].height = Inches(hs[i])
            for j, c in enumerate(r):
                cell = t.cell(i, j); cell.margin_left = cell.margin_right = Inches(mx); cell.margin_top = cell.margin_bottom = Inches(my)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                spec = head if i == 0 else (hl or {}).get((i, j)) or ('white' if i % 2 else 'navyL')
                cell.fill.solid(); _color(cell.fill.fore_color, spec)
                al = (align[j] if align else 'l')
                for n, q in enumerate(c.split('\n')):
                    _par(cell.text_frame.paragraphs[0] if n == 0 else cell.text_frame.add_paragraph(), q, pt, 'white' if i == 0 else 'navy' if (bold1 and j == 0) else 'ink', i == 0 or (bold1 and j == 0), al)
                tc = cell._tc.get_or_add_tcPr()
                lnb = etree.Element(qn('a:lnB')); lnb.set('w', '9525'); sf = etree.SubElement(lnb, qn('a:solidFill')); sc = etree.SubElement(sf, qn('a:schemeClr')); sc.set('val', 'accent5'); lm = etree.SubElement(sc, qn('a:lumMod')); lm.set('val', '40000'); lo = etree.SubElement(sc, qn('a:lumOff')); lo.set('val', '60000')
                tc.insert(0, lnb)
        s.tab_bottom = y + sum(hs)
        return t
    # ---- готові композиції
    def fit(s, x, y, w, h, t, pt=17, minpt=14, **k):
        """Текст, кегль якого зменшується до minpt, доки не вміститься."""
        while pt > minpt and sum(nlines2(q, w, pt, k.get('bold', False)) for q in t.split('\n')) * lh(pt) > h: pt -= .5
        return s.text(x, y, w, h, t, pt, **k)
    def cards(s, items, n=None, x=X0, y=Y0, w=W, h=H, gap=.22, pt=20, hpt=20, num=False, fills=None):
        """Картки сіткою: items - [(назва, текст)], n - карток у рядку. Кегль спільний для всіх. num: True або номер першої."""
        n = n or len(items); rows = -(-len(items) // n); cw = (w - gap * (n - 1)) / n; ch = (h - gap * (rows - 1)) / rows; iw = cw - .3; o = .5 if num else 0
        ht = max(nlines2(a, iw - o, hpt, True) for a, b in items) * lh(hpt)
        if num: ht = max(ht, .4)
        while pt > 14 and any(sum(nlines2(q, iw, pt, False) for q in b.split('\n')) * lh(pt) + ht + .3 > ch for a, b in items): pt -= .5
        for i, (a, b) in enumerate(items):
            cx, cy = x + (i % n) * (cw + gap), y + (i // n) * (ch + gap); s.box(cx, cy, cw, ch, '', f=(fills[i] if fills else 'white'))
            if num: s.box(cx + .12, cy + .12, .4, .4, str(i + int(num)), 15, 'blue', None, 'white', True, 'oval', m=0)
            s.text(cx + .15 + o, cy + .12, iw - o, ht, a, hpt, 'navy', True, anchor='m' if num else 't'); s.text(cx + .15, cy + .18 + ht, iw, ch - ht - .26, b, pt)
    def flow(s, items, x=X0, y=Y0, w=W, h=.9, pt=16, gap=.32, f='blueL', ln='blueM', color='navy', bold=True, hl=None):
        """Ланцюжок фігур зі стрілками. hl: {номер: заливка}, темна заливка дає білий текст."""
        n = len(items); bw = (w - gap * (n - 1)) / n; r = []
        for i, t in enumerate(items):
            q = (hl or {}).get(i, f); dark = q in DARK
            r.append(s.box(x + i * (bw + gap), y, bw, h, t, pt, q, None if dark else ln, 'white' if dark else color, bold))
            if i: s.link(r[i - 1], r[i], 3, 1)
        return r
    def timeline(s, items, y=4.0, x=X0, w=W, pt=15, h=1.5, hl=()):
        """Шкала часу: items - [(рік, текст)], підписи по черзі згори та знизу."""
        n = len(items); st = w / n; bw = min(st * 1.6, 3.2); s.line(x, y, x + w, y, 'navy', 2.5)
        for i, (a, t) in enumerate(items):
            c = x + st * (i + .5); up = i % 2 == 0; bx = min(max(c - bw / 2, x), x + w - bw); by = y - .55 - h if up else y + .55
            s.line(c, y, c, by + h if up else by, 'gray', 1, None); s.box(c - .08, y - .08, .16, .16, '', f='orange' if i in hl else 'navy', ln=None, shape='oval')
            s.text(c - .7 if up else c - .7, y + .1 if up else y - .4, 1.4, .3, a, 16, 'orange' if i in hl else 'navy', True, 'c'); s.box(bx, by, bw, h, t, pt, 'orangeL' if i in hl else 'blueL', 'orangeM' if i in hl else 'blueM', minpt=13)
    def gantt(s, rows, n, x=X0, y=Y0, w=W, h=4.4, lab=2.6, unit='Тиждень', phases=None, ms=None, pt=15, step=1):
        """Стрічкова діаграма: rows - [(назва, початок, кінець, заливка, підпис)], n - кількість поділок,
        phases - [(назва, початок, кінець, колір)], ms - [(поділка, підпис)] для віх."""
        gx = x + lab; k = (w - lab) / n; top = y + .32
        if phases:
            for a, b, c, q in phases: s.box(gx + b * k + .02, top, (c - b) * k - .04, .42, a, 15, q, None, 'white', True, shape='rect', m=.03)
            top += .5
        bot = y + h - (.55 if ms else .05); rh = (bot - top) / len(rows)
        s.text(x, y, lab - .1, .3, unit, 13, 'gray')
        for i in range(0, n + 1): s.line(gx + i * k, top, gx + i * k, bot, 'line', .5, None)
        for i in range(0, n, step) if unit else (): s.text(gx + i * k, y, k * step, .28, str(i + 1), 13, 'gray', align='c' if step == 1 else 'l')
        for i, (a, b, c, q, t) in enumerate(rows):
            yy = top + i * rh; s.text(x, yy, lab - .12, rh, a, pt, 'navy', True, anchor='m'); s.box(gx + b * k + .02, yy + rh * .16, (c - b) * k - .04, rh * .68, t, pt - 1, q, None if q in DARK else 'blueM', 'white' if q in DARK else 'ink', shape='rect', m=.05, minpt=12)
        for a, t in ms or []: s.box(gx + a * k - .11, bot + .02, .22, .22, '', f='orange', ln=None, shape='dia'); e = a * k > w - lab - .4; s.text(x + w - 1.7 if e else gx + a * k - .9, bot + .24, 1.8, .28, t, 14, 'orange', True, 'r' if e else 'c')
    # ---- дошки, цикли, події (додано з презентацією 03)
    def arc(s, cx, cy, rx, ry, a0, a1, color='navy', w=2, head='triangle', dash=None, n=40, skip=()):
        """Дуга еліпса від кута a0 до a1 (градуси, за годинниковою стрілкою, 0 вгорі). skip - прямокутники, які дуга обходить."""
        pts = []
        for i in range(n * 4 + 1):
            a = math.radians(a0 + (a1 - a0) * i / (n * 4)); q = (cx + rx * math.sin(a), cy - ry * math.cos(a))
            if not any(x - .07 < q[0] < x + ww + .07 and y - .07 < q[1] < y + hh + .07 for x, y, ww, hh in skip): pts.append(q)
        return s.path(pts, color, w, head, dash)
    def cycle(s, items, cx, cy, rx, ry, bw=2.6, bh=.9, pt=16, f='blueL', hl=None, color='navy', start=0, labels=None, lpt=14):
        """Цикл: фігури на еліпсі, з'єднані дугами за годинниковою стрілкою. hl: {номер: заливка}; labels - підписи дуг."""
        n = len(items); r = []; bs = []
        for i in range(n):
            a = math.radians(start + 360 * i / n); bs.append((cx + rx * math.sin(a) - bw / 2, cy - ry * math.cos(a) - bh / 2, bw, bh))
        for i in range(n):
            s.arc(cx, cy, rx, ry, start + 360 * i / n, start + 360 * (i + 1) / n, 'gray', skip=(bs[i], bs[(i + 1) % n]))
            if labels and labels[i]:
                a = math.radians(start + 360 * (i + .5) / n); lx, ly = cx + (rx + .1) * math.sin(a), cy - (ry + .1) * math.cos(a); al = 'l' if math.sin(a) > .25 else 'r' if math.sin(a) < -.25 else 'c'
                s.text(lx + .08 if al == 'l' else lx - 1.98 if al == 'r' else lx - .95, ly - .16, 1.9, .32, labels[i], lpt, 'gray', align=al)
        for i, t in enumerate(items):
            q = (hl or {}).get(i, f); dark = q in DARK; r.append(s.box(*bs[i], t, pt, q, None if dark else 'line', 'white' if dark else color))
        return r
    def board(s, cols, x=X0, y=Y0, w=W, h=4.0, pt=14, hpt=15, ch=.46, ws=None, group=None, rules=None, cgap=.09):
        """Дошка: cols - [(назва, межа або None, [картки])], картка - текст або (текст, заливка).
        group - [(перша, остання, підпис)] для спільної межі, rules - правила переходу під колонками."""
        n = len(cols); ws = ws or [1] * n; k = w / sum(ws); ws = [v * k for v in ws]; rh = .72 if rules else 0; gh = .36 if group else 0; ht = .66; bh = h - rh - gh; cx = x; xs = []
        for j, (a, lim, cards) in enumerate(cols):
            cw = ws[j]; xs.append(cx); s.box(cx, y + gh, cw, bh, '', f='white', ln='gray', shape='rect')
            s.box(cx, y + gh, cw, ht, f"**{a}**" + (f"\n{lim}" if lim else ''), hpt, 'navy', None, 'white', shape='rect', m=.04, minpt=12)
            for i, c in enumerate(cards):
                t, q = c if isinstance(c, tuple) else (c, 'blueL'); yy = y + gh + ht + .1 + i * (ch + cgap)
                if yy + ch > y + gh + bh + .02: s.warn(f'дошка: картка «{t}» нижче за колонку «{a}»')
                s.box(cx + .08, yy, cw - .16, ch, t, pt, q, {'orangeL': 'orange', 'white': 'line'}.get(q, None if q in DARK else 'blueM'), 'white' if q in DARK else 'ink', shape='rect', m=.04, minpt=11.5, dash='dash' if q == 'white' else None)
            if rules and rules[j]: s.box(cx + .04, y + gh + bh + .06, cw - .08, rh - .06, rules[j], 13, 'grayL', None, 'ink', shape='rect', m=.04, minpt=11)
            cx += cw
        for a, b, t in group or []: s.box(xs[a] + .03, y, xs[b] + ws[b] - xs[a] - .06, gh - .05, t, 14, 'grayL', 'line', 'navy', True, shape='rect', minpt=12)
        return xs, ws
    def event(s, inp, course, out, y=Y0, h=3.6, heads=("Вхід", "Перебіг", "Результат"), ws=(3.2, 5.2, 3.2), pt=17, num=True):
        """Картка події: що на вході, що відбувається, що на виході."""
        gap = (W - sum(ws)) / 2; x = X0
        for i, (hd, it, cw) in enumerate(zip(heads, (inp, course, out), ws)):
            s.box(x, y, cw, .46, hd, 17, 'navy' if i == 1 else 'blue', None, 'white', True, shape='rect'); s.box(x, y + .46, cw, h - .46, '', f='white', shape='rect')
            s.stack(x + .14, y + .58, cw - .28, h - .68, [(N if num and i == 1 else B)(*it)], maxpt=pt)
            if i < 2: s.box(x + cw + .06, y + h / 2 - .16, gap - .12, .32, '', f='gray', ln=None, shape='arrow')
            x += cw + gap
    def person(s, x, y, name, sub='', pt=15, w=1.7, f='blue'):
        """Людина: x - центр, y - верх. Заповнена фігурка на відміну від actor."""
        s.box(x - .15, y, .3, .3, '', f=f, ln=None, shape='oval'); s.box(x - .27, y + .33, .54, .42, '', f=f, ln=None, r=.2); s.text(x - w / 2, y + .8, w, .3, name, pt, 'navy', True, 'c')
        if sub: s.text(x - w / 2, y + 1.1, w, .5, sub, 13, 'gray', align='c')
    # ---- осі, мережевий графік, дерево робіт (додано з презентацією 04)
    def axes(s, x, y, w, h, xs, ys, xt='', yt='', pt=14, fx=None, fy=None, grid=True, xlab=None, ylab=None):
        """Осі довільного графіка: xs, ys - (від, до, крок). Повертає перерахунок даних у дюйми px, py.
        xlab, ylab - власні позначки [(значення, підпис)] замість чисел; fx, fy - функції підпису."""
        fmt = lambda v: f'{v:g}'.replace('.', ',')
        px = lambda v: x + (v - xs[0]) * w / (xs[1] - xs[0]); py = lambda v: y + h - (v - ys[0]) * h / (ys[1] - ys[0])
        rng = lambda t: [t[0] + i * t[2] for i in range(int((t[1] - t[0]) / t[2] + 1.001))]
        for v, t in ylab if ylab is not None else [(v, (fy or fmt)(v)) for v in rng(ys)]:
            if grid: s.line(x, py(v), x + w, py(v), 'line', .75, None)
            if t: s.text(x - .95, py(v) - .15, .88, .3, t, pt, 'gray', align='r')
        for v, t in xlab if xlab is not None else [(v, (fx or fmt)(v)) for v in rng(xs)]:
            if t: s.text(px(v) - .8, y + h + .05, 1.6, .3 * (1 + t.count('\n')), t, pt, 'gray', align='c')
        s.line(x, y + h, x + w, y + h, 'gray', 1.25, None); s.line(x, y, x, y + h, 'gray', 1.25, None)
        if xt: s.text(x, y + h + .34, w, .3, xt, pt, 'gray', align='c')
        if yt: s.text(x - .1, y - .4, w, .3, yt, pt, 'gray')
        return px, py
    def node(s, x, y, name, dur='', es='', ef='', ls='', lf='', tf='', crit=False, w=1.72, h=1.2, pt=15, sub='', hl=()):
        """Робота мережевого графіка: згори ранній початок, тривалість, раннє закінчення; знизу пізній початок, резерв, пізнє закінчення.
        hl - які клітинки виділити: 'es', 'ef', 'ls', 'lf', 'tf'. Порожнє значення лишає клітинку для заповнення."""
        c = 'orange' if crit else 'navy'; k = w / 3; r = h * .3
        for i, (t, key) in enumerate(((es, 'es'), (dur, 'dur'), (ef, 'ef'))): s.box(x + i * k, y, k, r, str(t), pt, 'orangeL' if key in hl else 'white', c, 'ink' if key != 'dur' else c, key == 'dur' or key in hl, 'rect', m=0, minpt=12)
        s.box(x, y + r, w, h - 2 * r, f'**{name}**' + (f' {sub}' if sub else ''), pt + 1, c, c, 'white', shape='rect', m=.04, minpt=12)
        for i, (t, key) in enumerate(((ls, 'ls'), (tf, 'tf'), (lf, 'lf'))): s.box(x + i * k, y + h - r, k, r, str(t), pt, 'orangeL' if key in hl else 'white', c, 'ink' if key != 'tf' else c, key == 'tf' or key in hl, 'rect', m=0, minpt=12)
    def net(s, pos, edges, data, crit=(), w=1.72, h=1.2, pt=15, subs=None, hl=None):
        """Мережевий графік: pos - {код: (x, y)}, edges - [(звідки, куди)], data - {код: dict(dur, es, ef, ls, lf, tf)}, crit - критичні роботи."""
        for a, b in edges:
            q = a in crit and b in crit; s.line(pos[a][0] + w, pos[a][1] + h / 2, pos[b][0], pos[b][1] + h / 2, 'orange' if q else 'gray', 3 if q else 1.5)
        for k, (x, y) in pos.items(): s.node(x, y, k, crit=k in crit, w=w, h=h, pt=pt, sub=(subs or {}).get(k, ''), hl=(hl or {}).get(k, ()), **data.get(k, {}))
    def tree(s, root, groups, x=X0, y=Y0, w=W, h=H, pt=15, gap=.16, rh=.6, gh=.8, lh_=.55, lgap=.14, rw=3.6, hl=()):
        """Дерево розбиття: root - назва, groups - [(назва, [листки])]. hl - назви, які виділити."""
        n = len(groups); gw = (w - gap * (n - 1)) / n; cx = x + w / 2; y2 = y + rh + .5
        s.box(cx - rw / 2, y, rw, rh, root, pt + 2, 'navy', None, 'white', True, 'rect'); s.line(cx, y + rh, cx, y + rh + .25, 'gray', 1.5, None)
        s.line(x + gw / 2, y + rh + .25, x + w - gw / 2, y + rh + .25, 'gray', 1.5, None)
        for i, (g, leaves) in enumerate(groups):
            gx = x + i * (gw + gap); s.line(gx + gw / 2, y + rh + .25, gx + gw / 2, y2, 'gray', 1.5, None); q = g in hl
            s.box(gx, y2, gw, gh, g, pt, 'orange' if q else 'blue', None, 'white', True, 'rect', m=.05, minpt=12.5)
            if leaves: s.line(gx + .1, y2 + gh, gx + .1, y2 + gh + .18 + (len(leaves) - 1) * (lh_ + lgap) + lh_ / 2, 'gray', 1.25, None)
            for j, t in enumerate(leaves):
                ly = y2 + gh + .18 + j * (lh_ + lgap); s.line(gx + .1, ly + lh_ / 2, gx + .24, ly + lh_ / 2, 'gray', 1.25, None)
                q = t in hl; s.box(gx + .24, ly, gw - .24, lh_, t, pt - .5, 'orangeL' if q else 'blueL', 'orangeM' if q else 'blueM', shape='rect', m=.04, minpt=12)
                if ly + lh_ > y + h + .05: s.warn(f'дерево: «{t}» нижче за поле')
    # ---- моделі вимог: підписи ліній, сутності, стани, доріжки, потоки даних (додано з презентацією 05)
    def lab(s, cx, cy, t, pt=14, color='gray', w=None, bold=False, f='white', ital=False):
        """Підпис із білим тлом, який лягає поверх лінії: cx, cy - центр."""
        ls = t.split('\n'); w = w or max(tw(re.sub(r'\*\*|__|`', '', q), pt, bold or '**' in q) for q in ls) + .14; n = sum(nlines2(q, w, pt, bold) for q in ls); h = n * lh(pt) + .04
        b = s.s.shapes.add_shape(SH.RECTANGLE, Inches(cx - w / 2), Inches(cy - h / 2), Inches(w), Inches(h)); _noshadow(b); fill(b, f); line(b, None)
        tf = _frame(b, anchor='m')
        for i, q in enumerate(ls): _par(tf.paragraphs[0] if i == 0 else tf.add_paragraph(), q, pt, color, bold, 'c', ital=ital)
        return b
    def dep(s, x1, y1, x2, y2, t='', color='navy', pt=14, at=.5, dy=0):
        """Залежність UML: штрихова лінія з відкритою стрілкою та підписом, як у «include» та «extend»."""
        c = s.line(x1, y1, x2, y2, color, 1.5, 'arrow', dash='dash')
        if t: s.lab(x1 + (x2 - x1) * at, y1 + (y2 - y1) * at + dy, t, pt, color if color != 'navy' else 'gray')
        return c
    def gen(s, x1, y1, x2, y2, color='navy', r=.2, via=None):
        """Узагальнення UML: суцільна лінія з порожнистим трикутником біля предка (x2, y2). via - проміжні точки ламаної."""
        pts = [(x1, y1)] + list(via or []) + [(x2, y2)]; (a, b) = pts[-2]; L = math.hypot(x2 - a, y2 - b); ux, uy = (x2 - a) / L, (y2 - b) / L; bx, by = x2 - ux * r, y2 - uy * r
        s.path(pts[:-1] + [(bx, by)], color, 1.5, None); return s.path([(x2, y2), (bx - uy * r * .55, by + ux * r * .55), (bx + uy * r * .55, by - ux * r * .55)], color, 1.5, None, closed=True, f='white')
    def entity(s, x, y, w, name, attrs, pt=14, hpt=16, rh=.3, hh=.42, f='blue', keys=1, body='white', mark=''):
        """Сутність, об'єкт або клас: назва і перелік атрибутів; перші keys рядків виділено як ідентифікатор. Повертає висоту."""
        s.box(x, y, w, hh, name, hpt, f, None, 'white', True, 'rect', m=.05, minpt=12); h = rh * len(attrs) + .1; s.box(x, y + hh, w, h, '', f=body, ln=f if f in DARK else 'line', shape='rect')
        for i, a in enumerate(attrs):
            if tw(re.sub(r'\*\*|__|`', '', mark + a), pt, i < keys) > w - .2: s.warn(f'сутність «{name}»: рядок «{a}» задовгий')
            s.text(x + .1, y + hh + .05 + i * rh, w - .16, rh, (mark if i < keys else '') + a, pt, 'navy' if i < keys else 'ink', i < keys, anchor='m')
        return hh + h
    def crow(s, x, y, d, kind, color='navy', k=.2):
        """Кінець зв'язку «пташина лапка» біля сутності. (x, y) - точка на межі, d - напрям від сутності: 'l', 'r', 'u', 'd'.
        kind: '1' рівно один, '01' нуль або один, 'm' один або багато, '0m' нуль або багато."""
        ux, uy = {'r': (1, 0), 'l': (-1, 0), 'u': (0, -1), 'd': (0, 1)}[d]; vx, vy = -uy, ux
        P_ = lambda a, b: (x + ux * a + vx * b, y + uy * a + vy * b); bar = lambda a: s.line(*P_(a, -k * .55), *P_(a, k * .55), color, 1.75, None)
        ring = lambda a: s.box(P_(a, 0)[0] - k * .38, P_(a, 0)[1] - k * .38, k * .76, k * .76, '', f='white', ln=color, lw=1.75, shape='oval')
        if kind in ('m', '0m'):
            for q in (-1, 1): s.line(*P_(k, 0), *P_(0, q * k * .6), color, 1.75, None)
            bar(k * 1.35) if kind == 'm' else ring(k * 1.4)
        else:
            bar(k * .6); bar(k * 1.1) if kind == '1' else ring(k * 1.45)
    def rel(s, pts, a, b, t='', at=None, color='navy', pt=14):
        """Зв'язок між сутностями: pts - точки ламаної, a і b - вид кінців (див. crow), t - підпис, at - його центр."""
        s.path(pts, color, 1.75, None); g = lambda p, q: ('r' if q[0] > p[0] else 'l') if abs(q[0] - p[0]) > abs(q[1] - p[1]) else ('d' if q[1] > p[1] else 'u')
        if a: s.crow(*pts[0], g(pts[0], pts[1]), a, color)
        if b: s.crow(*pts[-1], g(pts[-1], pts[-2]), b, color)
        if t: i = (len(pts) - 1) // 2; at = at or ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); s.lab(*at, t, pt)
    def state(s, x, y, w, h, name, acts=None, pt=16, f='blueL', ln='blue', color='navy'):
        """Стан: заокруглений прямокутник; acts - рядки внутрішніх дій під рискою."""
        if not acts: return s.box(x, y, w, h, name, pt, f, None if f in DARK else ln, 'white' if f in DARK else color, True, r=.18, m=.04, minpt=12)
        b = s.box(x, y, w, h, '', f=f, ln=ln, r=.18); s.text(x + .05, y + .05, w - .1, .34, name, pt, color, True, 'c', 'm'); s.line(x, y + .42, x + w, y + .42, ln, 1, None)
        s.text(x + .1, y + .47, w - .16, h - .5, '\n'.join(acts), pt - 2); return b
    def trans(s, pts, t='', at=None, color='navy', pt=14, w=None, dash=None):
        """Перехід або потік: ламана зі стрілкою та підписом на білому тлі."""
        q = s.path(pts, color, 1.75, 'triangle', dash)
        if t: i = (len(pts) - 1) // 2; at = at or ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); s.lab(*at, t, pt, 'gray' if color == 'navy' else color, w)
        return q
    def lanes(s, names, x=X0, y=Y0, w=W, h=H, hh=.42, vert=True, pt=16, ws=None, f='grayL'):
        """Доріжки діаграми діяльності. Повертає межі доріжок: vert - стовпці, інакше рядки."""
        n = len(names); ws = ws or [1] * n; k = (w if vert else h) / sum(ws); r = []; c = x if vert else y
        for i, a in enumerate(names):
            z = ws[i] * k
            if vert: s.box(c, y, z, h, '', f='white', shape='rect'); s.box(c, y, z, hh, a, pt, f, 'line', 'navy', True, 'rect', minpt=12)
            else: s.box(x, c, w, z, '', f='white', shape='rect'); s.box(x, c, 1.55, z, a, pt, f, 'line', 'navy', True, 'rect', minpt=12, m=.05)
            r.append((c, z)); c += z
        return r
    def store(s, x, y, w, h, t, pt=15, no='', f='white'):
        """Сховище даних на діаграмі потоків: прямокутник без правої межі."""
        s.box(x, y, w, h, '', f=f, ln=None, shape='rect'); s.path([(x + w, y), (x, y), (x, y + h), (x + w, y + h)], 'navy', 1.5, None)
        if no: s.line(x + .45, y, x + .45, y + h, 'navy', 1.5, None); s.text(x, y, .45, h, no, pt - 1, 'navy', True, 'c', 'm')
        s.text(x + (.52 if no else .1), y, w - (.55 if no else .15), h, t, pt, 'ink', anchor='m')
    def verdict(s, x, y, w, h, ok, title, pt=16):
        """Рамка для пари «неправильно / правильно» з назвою в заголовку."""
        c = 'green' if ok else 'orange'; s.box(x, y, w, h, '', f='white', ln=c + 'M', shape='rect'); s.box(x, y, w, .42, ('✓  ' if ok else '✗  ') + title, pt, c + 'L', None, c, True, 'rect', 'l', m=.12, minpt=13)
    def sticky(s, x, y, w, h, t, f='orangeL', pt=14, ln='line', color='ink', bold=False): return s.box(x, y, w, h, t, pt, f, ln, color, bold, 'rect', m=.05, minpt=11.5)
    # ---- нотації структурного проєктування: IDEF0, DFD, IDEF3, BPMN, IDEF1X, EPC, структурна карта (додано з презентацією 06)
    def arr(s, pts, t='', at=None, color='navy', pt=15, w=1.75, head='triangle', r=.1, dash=None, f='white', tc=None, lw=None, bold=False):
        """Ламана з заокругленими під 90° кутами та підписом: стрілка IDEF0, потік, зв'язок. at - центр підпису."""
        q = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, b, c = pts[i - 1], pts[i], pts[i + 1]; la, lc = math.dist(a, b), math.dist(b, c); k = min(r, la / 2, lc / 2)
            if k < .01: q.append(b); continue
            p1 = (b[0] + (a[0] - b[0]) * k / la, b[1] + (a[1] - b[1]) * k / la); p2 = (b[0] + (c[0] - b[0]) * k / lc, b[1] + (c[1] - b[1]) * k / lc)
            for j in range(6): u = j / 5; q.append(((1 - u) ** 2 * p1[0] + 2 * u * (1 - u) * b[0] + u * u * p2[0], (1 - u) ** 2 * p1[1] + 2 * u * (1 - u) * b[1] + u * u * p2[1]))
        q.append(pts[-1]); sh = s.path(q, color, w, head, dash)
        if t:
            i = (len(pts) - 1) // 2; at = at or ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); s.lab(*at, t, pt, tc or ('ink' if color == 'navy' else color), lw, bold, f)
        return sh
    def tunnel(s, x, y, d='h', color='navy', k=.13):
        """Дужки тунелю навколо кінця стрілки: d - напрям стрілки, 'h' або 'v'."""
        for q in (-1, 1):
            pts = [(k * .55 * math.cos(math.radians(a)), q * (k * .45 + k * .5 * math.sin(math.radians(a)))) for a in range(0, 181, 20)]
            s.path([(x + a, y + b) if d == 'h' else (x + b, y + a) for a, b in pts], color, 1.75, None)
    def fbox(s, x, y, w, h, name, no='', dre='', pt=16, f='blueL', ln='blue', color='navy'):
        """Функціональний блок IDEF0: назва, номер у правому нижньому куті, під блоком посилання на дочірню діаграму."""
        b = s.box(x, y, w, h, '', f=f, ln=ln, lw=1.5, shape='rect'); s.fit(x + .06, y + .03, w - .12, h - (.24 if no else .06), name, pt, minpt=12, color=color, bold=True, align='c', anchor='m')
        if no: s.text(x + w - .5, y + h - .28, .44, .26, no, 14, color, True, 'r')
        if dre: s.text(x + w - .75, y + h + .02, .75, .26, dre, 14, 'orange', True, 'r')
        return b
    def form(s, node, title, num, x=X0, y=Y0, w=W, h=H, nw=1.6, cw=1.3):
        """Рамка діаграми IDEF0 з полями «вузол», «назва», «номер»."""
        s.box(x, y, w, h, '', f='white', ln='gray', lw=1.25, shape='rect'); yy = y + h - .38
        for a, b, t, k in ((x, nw, 'Вузол: **' + node + '**', 14), (x + nw, w - nw - cw, '**' + title + '**', 15), (x + w - cw, cw, num, 14)): s.box(a, yy, b, .38, t, k, 'grayL', 'gray', shape='rect', m=.05)
    def proc(s, x, y, w, h, no, name, pt=16, f='blueL', ln='blue'):
        """Процес DFD за Гейном і Сарсон: заокруглений прямокутник зі смугою номера."""
        b = s.box(x, y, w, h, '', f=f, ln=ln, lw=1.5, r=.14); s.text(x, y + .03, w, .28, no, 14, 'navy', True, 'c', 'm'); s.line(x, y + .33, x + w, y + .33, ln, 1.25, None); s.fit(x + .06, y + .35, w - .12, h - .38, name, pt, minpt=12, color='ink', align='c', anchor='m'); return b
    def ext(s, x, y, w, h, name, pt=16):
        """Зовнішня сутність DFD: прямокутник із тінню."""
        s.box(x + .07, y + .07, w, h, '', f='grayM', ln=None, shape='rect'); return s.box(x, y, w, h, name, pt, 'grayL', 'gray', 'navy', True, 'rect', lw=1.25, m=.05, minpt=12)
    def uob(s, x, y, w, h, name, no='', ref='', pt=16, f='blueL', ln='blue'):
        """Одиниця роботи IDEF3: назва, унизу номер і посилання на функцію."""
        b = s.box(x, y, w, h, '', f=f, ln=ln, lw=1.5, shape='rect'); yy = y + h - .3; s.fit(x + .05, y + .02, w - .1, h - .34, name, pt, minpt=12, color='navy', bold=True, align='c', anchor='m')
        s.line(x, yy, x + w, yy, ln, 1.25, None); s.line(x + w / 2, yy, x + w / 2, y + h, ln, 1.25, None); s.text(x, yy, w / 2, .3, no, 14, 'ink', align='c', anchor='m'); s.text(x + w / 2, yy, w / 2, .3, ref, 14, 'orange', True, 'c', 'm'); return b
    def junc(s, x, y, kind, name='', sync=False, w=.46, h=.72, f='white', ln='navy', below=True):
        """Перехрестя IDEF3: x - ліва межа, y - середина. Одна риска - асинхронне, дві - синхронне."""
        b = s.box(x, y - h / 2, w, h, '', f=f, ln=ln, lw=1.5, shape='rect'); s.line(x + .08, y - h / 2, x + .08, y + h / 2, ln, 1.25, None)
        if sync: s.line(x + w - .08, y - h / 2, x + w - .08, y + h / 2, ln, 1.25, None)
        s.text(x + (.08 if not sync else 0), y - .2, w - (.08 if not sync else 0), .4, kind, 19, ln, True, 'c', 'm')
        if name: s.text(x - .3, y + h / 2 + .02 if below else y - h / 2 - .3, w + .6, .28, name, 14, 'gray', align='c')
        return b
    # BPMN
    def icon(s, kind, cx, cy, k=.2, color='navy', full=False):
        """Дрібні значки BPMN: msg, clock, error, term, link, signal, cond, person, gear, script, rule, hand."""
        L = lambda *q: s.path([(cx + a * k, cy + b * k) for a, b in q], color, 1.25, None)
        F = lambda *q: s.path([(cx + a * k, cy + b * k) for a, b in q], color, 1.25, None, closed=True, f=color if full else 'white')
        if kind == 'msg': F((-.8, -.55), (.8, -.55), (.8, .55), (-.8, .55)); s.path([(cx - .8 * k, cy - .55 * k), (cx, cy + .1 * k), (cx + .8 * k, cy - .55 * k)], 'white' if full else color, 1.25, None)
        elif kind == 'clock':
            s.box(cx - .8 * k, cy - .8 * k, 1.6 * k, 1.6 * k, '', f='white', ln=color, lw=1.25, shape='oval'); L((0, -.5), (0, 0), (.4, .1))
        elif kind == 'error': F((-.75, .7), (-.2, -.6), (.2, .1), (.75, -.7), (.25, .65), (-.2, 0))
        elif kind == 'term': s.box(cx - .62 * k, cy - .62 * k, 1.24 * k, 1.24 * k, '', f=color, ln=None, shape='oval')
        elif kind == 'signal': F((0, -.75), (.75, .55), (-.75, .55))
        elif kind == 'cond': F((-.6, -.7), (.6, -.7), (.6, .7), (-.6, .7)); [L((-.4, b), (.4, b)) for b in (-.4, -.1, .2, .5)]
        elif kind == 'person': s.box(cx - .35 * k, cy - .9 * k, .7 * k, .7 * k, '', f='white', ln=color, lw=1.25, shape='oval'); F((-.75, .8), (-.75, .25), (-.4, -.12), (.4, -.12), (.75, .25), (.75, .8))
        elif kind == 'gear':
            sh = s.s.shapes.add_shape(SH.GEAR_6, Inches(cx - .95 * k), Inches(cy - .95 * k), Inches(1.9 * k), Inches(1.9 * k)); _noshadow(sh); fill(sh, 'white'); line(sh, color, 1.25)
        elif kind == 'script': F((-.5, -.8), (.8, -.8), (.45, -.2), (.7, .8), (-.7, .8), (-.4, .2)); [L((-.15, b), (.35, b)) for b in (-.4, 0, .4)]
        elif kind == 'rule': F((-.8, -.65), (.8, -.65), (.8, .65), (-.8, .65)); L((-.8, -.25), (.8, -.25)); L((-.8, .2), (.8, .2)); L((-.35, -.25), (-.35, .65))
        elif kind == 'hand': F((-.8, -.2), (-.35, -.7), (.05, -.6), (-.1, -.3), (.8, -.3), (.8, -.1), (.8, .1), (.75, .3), (.65, .55), (-.4, .6), (-.8, .4)); L((.1, -.08), (.8, -.08)); L((.1, .14), (.78, .14)); L((.1, .36), (.7, .36))
    def task(s, x, y, w, h, t, pt=16, typ=None, f='blueL', ln='blue', sub=False, call=False):
        """Завдання BPMN; typ - значок виду (icon), sub - згорнутий підпроцес, call - виклик."""
        b = s.box(x, y, w, h, '' if sub or typ else t, pt, f, ln, 'navy', shape='round', lw=3 if call else 1.5, r=.13, m=.06, minpt=12)
        if sub or typ: s.fit(x + (.08 if not typ else .1), y + (.24 if typ else .03), w - .18, h - (.27 if typ else .06) - (.24 if sub else 0), t, pt, minpt=12, color='navy', align='c', anchor='m')
        if typ: s.icon(typ.lstrip('!'), x + .22, y + .19, .13, full=typ.startswith('!'))
        if sub: s.box(x + w / 2 - .1, y + h - .23, .2, .2, '', f='white', ln=ln, shape='rect'); s.line(x + w / 2 - .06, y + h - .13, x + w / 2 + .06, y + h - .13, ln, 1.25, None); s.line(x + w / 2, y + h - .19, x + w / 2, y + h - .07, ln, 1.25, None)
        return b
    def gw(s, cx, cy, kind='x', r=.32, t='', ty=None, f='white', ln='navy', pt=14, tw_=2.2):
        """Шлюз BPMN: x винятковий, + паралельний, o включний, e за подією, * складний, порожньо - без значка."""
        b = s.box(cx - r, cy - r, 2 * r, 2 * r, '', f=f, ln=ln, lw=1.5, shape='dia'); k = r * .36
        if kind in ('x', '*'): s.line(cx - k, cy - k, cx + k, cy + k, ln, 3, None); s.line(cx - k, cy + k, cx + k, cy - k, ln, 3, None)
        if kind in ('+', '*'): k *= 1.25; s.line(cx - k, cy, cx + k, cy, ln, 3, None); s.line(cx, cy - k, cx, cy + k, ln, 3, None)
        if kind == 'o': s.box(cx - k * 1.15, cy - k * 1.15, k * 2.3, k * 2.3, '', f=f, ln=ln, lw=3, shape='oval')
        if kind == 'e':
            for q in (.56, .45): s.box(cx - r * q, cy - r * q, 2 * r * q, 2 * r * q, '', f=f, ln=ln, lw=1, shape='oval')
            s.path([(cx + r * .28 * math.sin(math.radians(72 * i)), cy - r * .28 * math.cos(math.radians(72 * i))) for i in range(5)], ln, 1, None, closed=True)
        if t: s.text(cx - tw_ / 2, cy + (r + .02 if ty is None else ty), tw_, .28 * (1 + t.count('\n')), t, pt, 'gray', align='c')
        return b
    def ev(s, cx, cy, kind='start', ic='', r=.23, t='', dash=False, full=False, ty=None, pt=14, tw_=1.6, ln='navy'):
        """Подія BPMN: start тонке коло, mid подвійне, end товсте. dash - без переривання, ic - значок."""
        s.box(cx - r, cy - r, 2 * r, 2 * r, '', f='white', ln=ln, lw=3.5 if kind == 'end' else 1.5, shape='oval', dash='dash' if dash else None)
        if kind == 'mid': q = r * .8; s.box(cx - q, cy - q, 2 * q, 2 * q, '', f='white', ln=ln, lw=1.25, shape='oval', dash='dash' if dash else None)
        if ic: s.icon(ic, cx, cy, r * .62, ln, full or kind == 'end')
        if t: s.text(cx - tw_ / 2, cy + (r + .03 if ty is None else ty), tw_, .27 * (1 + t.count('\n')), t, pt, 'gray', align='c')
    def vtext(s, x, y, w, h, t, pt=15, f='grayL', ln='gray', color='navy', bold=True):
        """Прямокутник із текстом, повернутим на 90° проти годинникової стрілки."""
        b = s.box(x, y, w, h, '', f=f, ln=ln, shape='rect', m=.02); tf = b.text_frame; tf._txBody.find(qn('a:bodyPr')).set('vert', 'vert270')
        while pt > 12 and tw(t, pt, bold) > h - .08: pt -= .5
        if tw(t, pt, bold) > h - .04: s.warn(f'вертикальний підпис «{t}» задовгий')
        _par(tf.paragraphs[0], t, pt, color, bold, 'c'); return b
    def pool(s, name, lanes, x=X0, y=Y0, w=W, h=H, nw=.42, pt=15, ws=None):
        """Пул BPMN з доріжками-рядками. Повертає [(верх, висота)] доріжок; без доріжок lanes=[]."""
        s.box(x, y, w, h, '', f='white', ln='gray', lw=1.25, shape='rect')
        if name: s.vtext(x, y, nw, h, name, pt + 1)
        if not lanes: return [(y, h)]
        n = len(lanes); ws = ws or [1] * n; c = y; r = []; lx = x + (nw if name else 0)
        for a, k in zip(lanes, ws):
            z = h * k / sum(ws); s.box(lx, c, x + w - lx, z, '', f='white', ln='gray', shape='rect'); s.vtext(lx, c, nw, z, a, pt, 'white'); r.append((c, z)); c += z
        return r
    def note_(s, x, y, w, h, t, pt=14):
        """Текстова анотація BPMN: ліва дужка і текст."""
        s.path([(x + .12, y), (x, y), (x, y + h), (x + .12, y + h)], 'gray', 1.25, None); s.text(x + .1, y, w - .1, h, t, pt, 'gray', anchor='m')
    # IDEF1X
    def e1(s, x, y, w, name, key, attrs=(), dep=False, pt=15, rh=.31, hl=(), f=None, no=''):
        """Сутність IDEF1X: назва над рамкою, ключ над рискою; dep - залежна, із заокругленими кутами. y - верх назви. Повертає (верх рамки, висота)."""
        s.text(x, y, w + .3, .32, name + (f'/{no}' if no else ''), pt + 1, 'navy', True); yy = y + .33; hk = rh * len(key) + .08; ha = rh * len(attrs) + .08 if attrs else .16; h = hk + ha
        s.box(x, yy, w, h, '', f=f or ('orangeL' if dep else 'blueL'), ln='orange' if dep else 'blue', lw=1.5, shape='round' if dep else 'rect', r=.16); s.line(x, yy + hk, x + w, yy + hk, 'orange' if dep else 'blue', 1.25, None)
        for i, a in enumerate(list(key) + list(attrs)):
            k = i < len(key); q = yy + .04 + i * rh + (0 if k else .08)
            if tw(a, pt, k or a in hl) > w - .18: s.warn(f'сутність «{name}»: рядок «{a}» задовгий')
            s.text(x + .1, q, w - .12, rh, a, pt, 'orange' if a in hl else 'navy' if k else 'ink', k or a in hl, anchor='m')
        return yy, h
    def r1(s, pts, ident=True, card='', opt=False, t='', at=None, both=False, pt=14, ca=None, color='navy'):
        """Зв'язок IDEF1X від батька (pts[0]) до дитини (pts[-1]): суцільний ідентифікуючий, штриховий ні; крапка біля дитини, card - літера кратності, opt - ромб біля батька."""
        s.path(pts, color, 1.75, None, None if ident else 'dash'); k = .085
        def end(p, q): L = math.dist(p, q); return p[0] + (q[0] - p[0]) * k / L, p[1] + (q[1] - p[1]) * k / L
        for p, q in [(pts[-1], pts[-2])] + ([(pts[0], pts[1])] if both else []): cx, cy = end(p, q); s.box(cx - k, cy - k, 2 * k, 2 * k, '', f=color, ln=None, shape='oval')
        if opt: L = math.dist(pts[0], pts[1]); q = .12; cx, cy = pts[0][0] + (pts[1][0] - pts[0][0]) * q / L, pts[0][1] + (pts[1][1] - pts[0][1]) * q / L; s.box(cx - q, cy - q, 2 * q, 2 * q, '', f='white', ln=color, lw=1.5, shape='dia')
        if card: cx, cy = ca or (pts[-1][0] + (.22 if pts[-1][0] >= pts[-2][0] else -.22) * -1, pts[-1][1] - .2); s.lab(cx, cy, card, pt, 'orange', bold=True, f=None)
        if t: i = (len(pts) - 1) // 2; at = at or ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); s.lab(*at, t, pt, 'gray')
    def cat(s, cx, cy, full=True, disc='', r=.13, w=.5):
        """Знак категоризації IDEF1X: коло з однією (неповний набір) або двома (повний) рисками. Повертає y нижньої риски."""
        s.box(cx - r, cy - r, 2 * r, 2 * r, '', f='white', ln='navy', lw=1.75, shape='oval'); s.line(cx - w / 2, cy + r + .03, cx + w / 2, cy + r + .03, 'navy', 1.75, None)
        if full: s.line(cx - w / 2, cy + r + .1, cx + w / 2, cy + r + .1, 'navy', 1.75, None)
        if disc: s.text(cx + r + .12, cy - .17, 2.4, .3, disc, 14, 'orange', True)
        return cy + r + (.1 if full else .03)
    # EPC
    def evt(s, x, y, w, h, t, pt=15, f='orangeL', ln='orangeM'):
        b = s.box(x, y, w, h, '', f=f, ln=ln, lw=1.5, shape='hex'); b.adjustments[0] = min(.5, .22 / min(w, h)); s.fit(x + .2, y + .02, w - .4, h - .04, t, pt, minpt=12, color='ink', align='c', anchor='m'); return b
    def conn(s, cx, cy, kind, r=.25):
        """Сполучник EPC: 'and', 'or', 'xor'."""
        b = s.box(cx - r, cy - r, 2 * r, 2 * r, '', f='white', ln='navy', lw=1.5, shape='oval')
        if kind == 'xor': s.text(cx - r, cy - .15, 2 * r, .3, 'XOR', 13, 'navy', True, 'c', 'm')
        else: q = -1 if kind == 'and' else 1; k = r * .45; s.path([(cx - k, cy - q * k), (cx, cy + q * k), (cx + k, cy - q * k)], 'navy', 2.25, None)
        return b
    def org(s, x, y, w, h, t, pt=14):
        b = s.box(x, y, w, h, t, pt, 'grayL', 'gray', shape='oval', minpt=12); s.line(x + w * .14, y + h * .16, x + w * .14, y + h * .84, 'gray', 1, None); return b
    # структурна карта
    def mod(s, x, y, w, h, t, lib=False, pt=16, f='blueL', ln='blue'):
        b = s.box(x, y, w, h, t, pt, f, ln, 'navy', True, 'rect', lw=1.5, m=.14 if lib else .08, minpt=12)
        if lib: [s.line(x + q, y, x + q, y + h, ln, 1.5, None) for q in (.09, w - .09)]
        return b
    def couple(s, x1, y1, x2, y2, t='', ctrl=False, side='r', pt=14):
        """Передавання на структурній карті: кружок у відправника, стрілка до отримувача; ctrl - керувальна ознака (зафарбований)."""
        c = 'orange' if ctrl else 'green'; s.line(x1, y1, x2, y2, c, 1.75); s.box(x1 - .08, y1 - .08, .16, .16, '', f=c if ctrl else 'white', ln=c, lw=1.75, shape='oval'); mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if t: ww = tw(t, pt) + .1; s.text(mx + .14 if side == 'r' else mx - .14 - ww, my - .15, ww, .3, t, pt, c, align='l' if side == 'r' else 'r')
    # ---- нотація UML 2.5.1 (додано з презентацією 07)
    @staticmethod
    def big(sh):
        """Збільшує вістря, щоб відкрите й зафарбоване було видно з останнього ряду."""
        for e in sh._element.iter(qn('a:headEnd'), qn('a:tailEnd')): e.set('w', 'lg'); e.set('len', 'lg')
        return sh
    def rows(s, x, y, w, items, pt=14, rh=.29, color='ink', hl=(), align=None):
        """Рядки відділення класу одним текстовим блоком. «_» на початку рядка підкреслює його (статичний елемент)."""
        tb = s.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(rh * len(items))); tf = _frame(tb)
        for i, a in enumerate(items):
            u = a.startswith('_') and not a.startswith('__'); a = a[1:] if u else a; k = a in hl
            if tw(re.sub(r'\*\*|__|`', '', a), pt, k) > w: s.warn(f'рядок «{a}» задовгий')
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); _par(p, a, pt, 'orange' if k else color, k, align, after=max(0, (rh - lh(pt)) * 72))
            if u:
                for r in p.runs: r.font.underline = True
        return tb
    def cls(s, x, y, w, name, attrs=None, ops=None, st='', ab=False, pt=14, hpt=16, rh=.29, f='blueL', ln='blue', hl=(), u=False, body='white', minh=0):
        """Клас UML: назва, атрибути, операції; None - відділення немає, [] - порожнє. st - стереотип, ab - абстрактний (курсив), u - підкреслена назва (об'єкт)."""
        hh = (.42 if not st else .62) + .24 * name.count('\n'); hs = [None if a is None else max(.14, rh * len(a) + .1) for a in (attrs, ops)]; h = max(minh, hh + sum(q or 0 for q in hs))
        if h == minh and hs[0] is None: hh = h
        s.box(x, y, w, h, '', f=body, ln=ln, lw=1.5, shape='rect'); b = s.box(x, y, w, hh, (f'«{st}»\n' if st else '') + name, hpt, f, ln, 'navy', True, 'rect', lw=1.5, m=.04, minpt=12)
        ps = b.text_frame.paragraphs
        for p in ps[1 if st else 0:]:
            for r in p.runs: r.font.italic = bool(ab) or None; r.font.underline = bool(u) or None
        if st:
            for r in ps[0].runs: r.font.bold = False; r.font.size = Pt(max(12, hpt - 3))
        yy = y + hh
        for a, q in zip((attrs, ops), hs):
            if q is None: continue
            s.line(x, yy, x + w, yy, ln, 1.25, None)
            if a: s.rows(x + .09, yy + .05, w - .13, a, pt, rh, hl=hl)
            yy += q
        return BX(x, y, w, h)
    def obj(s, x, y, w, name, slots=None, **k): return s.cls(x, y, w, name, slots, None, u=True, f=k.pop('f', 'grayL'), ln=k.pop('ln', 'gray'), **k)
    def dia(s, x, y, ux, uy, full, color='navy', k=.15):
        """Ромб агрегації чи композиції з вершиною в точці (x, y), лінія йде в напрямі (ux, uy). Повертає протилежну вершину."""
        q = k * .55; s.path([(x, y), (x + ux * k - uy * q, y + uy * k + ux * q), (x + 2 * ux * k, y + 2 * uy * k), (x + ux * k + uy * q, y + uy * k - ux * q)], color, 1.5, None, closed=True, f=color if full else 'white'); return x + 2 * ux * k, y + 2 * uy * k
    def urel(s, pts, kind='assoc', a='', b='', ra='', rb='', name='', at=None, color='navy', pt=14, lw=1.75, f='white', flip=(False, False)):
        """Відношення UML від pts[0] до pts[-1]. kind: assoc, nav, bi (дві стрілки), agg, comp (ромб біля pts[0]), gen, real, dep.
        a, b - кратності кінців, ra, rb - ролі, name - підпис посередині, flip - перенести кратність на інший бік лінії."""
        d = lambda p, q: ((q[0] - p[0]) / math.dist(p, q), (q[1] - p[1]) / math.dist(p, q)); p = list(pts); u0, u1 = d(p[0], p[1]), d(p[-1], p[-2]); dash = 'dash' if kind in ('real', 'dep') else None
        if kind in ('agg', 'comp', 'compnav', 'aggnav'): p[0] = s.dia(*p[0], *u0, kind.startswith('comp'), color)
        if kind in ('gen', 'real'):
            r = .22; (x, y), (ux, uy) = p[-1], u1; m = (x + ux * r, y + uy * r); s.path(p[:-1] + [m], color, lw, None, dash); q = s.path([(x, y), (m[0] - uy * r * .6, m[1] + ux * r * .6), (m[0] + uy * r * .6, m[1] - ux * r * .6)], color, 1.5, None, closed=True, f='white')
        else:
            q = s.path(p, color, lw, 'arrow' if kind in ('nav', 'dep', 'bi', 'compnav', 'aggnav') else None, dash); s.big(q)
            if kind == 'bi': _arrow(q, None, 'arrow'); s.big(q)
        for e, (t, ro, (x, y), (ux, uy)) in enumerate(((a, ra, pts[0], u0), (b, rb, pts[-1], u1))):
            off = .36 if e == 0 and kind[:3] in ('agg', 'com') else .1
            for side, v in ((-1 if not flip[e] else 1, t), (1 if not flip[e] else -1, ro)):
                if not v: continue
                z = tw(v, pt) + .06
                if abs(ux) > abs(uy): cx, cy = x + math.copysign(off + z / 2 + (.06 if e and kind in ('nav', 'bi') else 0), ux), y + side * .17
                else: cx, cy = x - side * (z / 2 + .1), y + math.copysign(off + .12, uy)
                s.text(cx - z / 2, cy - .14, z, .28, v, pt, 'ink' if v == t else 'gray', align='c', anchor='m')
        if name: i = (len(pts) - 1) // 2; at = at or ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); s.lab(*at, name, pt, 'gray' if color == 'navy' else color, f=f)
        return q
    def tr(s, pts, t='', at=None, color='navy', pt=14, w=None, dash=None, f='white', lw=1.75, tc=None):
        """Перехід автомата або потік діяльності: суцільна лінія з відкритим вістрям."""
        q = s.big(s.path(pts, color, lw, 'arrow', dash))
        if t: i = (len(pts) - 1) // 2; at = at or ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); s.lab(*at, t, pt, tc or ('ink' if color == 'navy' else color), w, f=f)
        return q
    # послідовність
    def lifes(s, names, xs, y, h, w=1.7, pt=15, hh=.48, f='blueL', ln='blue', ends=None):
        """Лінії життя; назва з «@» на початку - актор. ends: {номер: y кінця}."""
        for i, (n, x) in enumerate(zip(names, xs)):
            e = (ends or {}).get(i, y + h)
            if n is None: continue
            if n[0] == '@': s.actor(x, y - .62, n[1:], pt); s.line(x, y + .56, x, e, 'gray', 1, None, dash='dash')
            else: s.line(x, y + hh, x, e, 'gray', 1, None, dash='dash'); s.box(x - w / 2, y, w, hh, n, pt, f, ln, 'navy', True, 'rect', lw=1.5, m=.04, minpt=12)
    def act(s, x, y, h, lvl=0, f='white'):
        """Активація: вузька смуга на лінії життя; lvl - рівень вкладення."""
        return s.box(x - .07 + lvl * .07, y, .14, h, '', f=f, ln='navy', lw=1.25, shape='rect')
    def ms(s, x1, x2, y, t='', kind='sync', pt=14, pad=(.07, .07), color='navy', dy=0, tx=None, tc='ink'):
        """Повідомлення: sync зафарбоване вістря, async відкрите, ret штрихове, create штрихове, found і lost з кружком."""
        d = 1 if x2 > x1 else -1; a, b = x1 + d * pad[0], x2 - d * pad[1]
        if kind == 'found': s.box(x1 - .09, y - .09, .18, .18, '', f=color, ln=None, shape='oval')
        if kind == 'lost': s.box(x2 - .09, y - .09, .18, .18, '', f=color, ln=None, shape='oval'); b = x2 - d * .09
        q = s.big(s.line(a, y, b, y, color, 1.75, 'triangle' if kind in ('sync',) else 'arrow', dash='dash' if kind in ('ret', 'create') else None))
        if t:
            z = max(tw(v, pt) for v in re.sub(r'\*\*|__|`', '', t).split('\n')) + .08; c = tx if tx is not None else (a + b) / 2; n = 1 + t.count('\n'); s.text(c - z / 2, y - .04 - .245 * n + dy, z, .26 * n, t, pt, tc, align='c')
        return q
    def selfm(s, x, y, t, h=.28, w=.42, pt=14, kind='sync', color='navy', tc='ink'):
        """Повідомлення самому собі: петля праворуч і вкладена активація."""
        s.act(x, y + h - .06, .34, 1); q = s.big(s.path([(x + .07, y), (x + w + .07, y), (x + w + .07, y + h), (x + .14, y + h)], color, 1.75, 'triangle' if kind == 'sync' else 'arrow')); s.text(x + w + .16, y + h / 2 - .15, tw(t, pt) + .1, .3, t, pt, tc, anchor='m'); return q
    def frag(s, x, y, w, h, op, guard='', seps=(), pt=14, color='gray', f=None, lw=1.25):
        """Рамка фрагмента з оператором; seps - [(y, умова)] для наступних операндів."""
        s.box(x, y, w, h, '', f=f, ln=color, lw=lw, shape='rect'); z = max(.55, tw(op, pt, True) + .28); s.path([(x, y), (x + z, y), (x + z, y + .19), (x + z - .13, y + .32), (x, y + .32)], color, lw, None, closed=True, f='grayL'); s.text(x + .06, y, z - .15, .32, op, pt, 'navy', True, anchor='m')
        if guard: s.text(x + z + .1, y + .03, w - z - .12, .3, guard, pt, 'orange')
        for yy, g in seps: s.line(x, yy, x + w, yy, color, 1, None, dash='dash'); s.text(x + .12, yy + .03, w - .2, .3, g, pt, 'orange')
    def cross(s, x, y, k=.13, color='orange', lw=2.5):
        for q in (-1, 1): s.line(x - k, y - q * k, x + k, y + q * k, color, lw, None)
    def dur(s, x, y1, y2, t, side='r', xs=(), pt=14):
        """Обмеження тривалості: двобічна стрілка й підпис у фігурних дужках."""
        for (a, b) in xs: s.line(a, b, x, b, 'orange', .75, None)
        s.line(x, y1, x, y2, 'orange', 1.25, 'triangle', 'triangle'); z = tw(t, pt) + .1; s.text(x + .08 if side == 'r' else x - .08 - z, (y1 + y2) / 2 - .15, z, .3, t, pt, 'orange', align='l' if side == 'r' else 'r', anchor='m')
    # стани, діяльність
    def hist(s, x, y, t='H', r=.17): return s.box(x - r, y - r, 2 * r, 2 * r, t, 14 if len(t) < 2 else 12, 'white', 'navy', 'navy', True, 'oval', lw=1.5, m=0, minpt=10)
    def rh(s, x, y, r=.2, f='white', ln='navy', t='', pt=14): return s.box(x - r, y - r, 2 * r, 2 * r, t, pt, f, ln, 'navy', True, 'dia', lw=1.5)
    def action(s, x, y, w, h, t, pt=15, f='blueL', ln='blue', color='ink', bold=False): return s.box(x, y, w, h, t, pt, f, None if f in DARK else ln, 'white' if f in DARK else color, bold, r=.2, lw=1.5, m=.06, minpt=12)
    def onode(s, x, y, w, h, t, pt=14): return s.box(x, y, w, h, t, pt, 'white', 'gray', 'ink', shape='rect', lw=1.5, m=.04, minpt=12)
    def pin(s, x, y, k=.16, f='white'): return s.box(x - k / 2, y - k / 2, k, k, '', f=f, ln='navy', lw=1.5, shape='rect')
    def sig(s, x, y, w, h, t, send=True, pt=14, f=None):
        """Надсилання сигналу (опуклий п'ятикутник) або приймання (увігнутий)."""
        k = min(.25, h * .45); p = [(x, y), (x + w - k, y), (x + w, y + h / 2), (x + w - k, y + h), (x, y + h)] if send else [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x + k, y + h / 2)]
        s.path(p, 'blue', 1.5, None, closed=True, f=f or 'blueL'); s.fit(x + (.06 if send else k + .02), y + .02, w - k - .08, h - .04, t, pt, minpt=12, color='ink', align='c', anchor='m')
    def glass(s, x, y, k=.2, t='', pt=14):
        """Подія часу: пісковий годинник, x, y - центр."""
        s.path([(x - k, y - k), (x + k, y - k), (x - k, y + k), (x + k, y + k)], 'navy', 1.5, None, closed=True, f='white')
        if t: s.text(x - 1.1, y + k + .03, 2.2, .28, t, pt, 'gray', align='c')
    def ffin(s, x, y, r=.17):
        s.box(x - r, y - r, 2 * r, 2 * r, '', f='white', ln='ink', lw=1.5, shape='oval'); s.cross(x, y, r * .68, 'ink', 1.5)
    def tok(s, x, y, r=.1): return s.box(x - r, y - r, 2 * r, 2 * r, '', f='orange', ln=None, shape='oval')
    def vbar(s, x, y, h): return s.box(x, y, .07, h, '', f='ink', ln=None, shape='rect')
    # пакети, компоненти, вузли
    def pkg(s, x, y, w, h, name, text='', pt=16, f='blueL', ln='blue', tab=.26, inside=True):
        """Пакет: тека з вушком; inside - назва всередині, інакше на вушку."""
        z = max(w * .38, 0 if inside else tw(name, 14, True) + .2); s.box(x, y, z, tab, '' if inside else name, 14, f, ln, 'navy', True, 'rect', lw=1.5, m=.04, minpt=12); s.box(x, y + tab, w, h - tab, (f'**{name}**' + ('\n' + text if text else '')) if inside else text, pt, f if inside else 'white', ln, 'navy' if inside else 'ink', shape='rect', lw=1.5, minpt=12); return BX(x, y + tab, w, h - tab)
    def comp(s, x, y, w, h, name='', pt=16, f='blueL', ln='blue', top=False, st=''):
        """Компонент UML 2: прямокутник зі значком у правому верхньому куті. top - назва вгорі, всередині місце для частин."""
        s.box(x, y, w, h, '' if top else (f'«{st}»\n' if st else '') + f'**{name}**', pt, f, ln, 'navy', shape='rect', lw=1.5, m=.1, minpt=12); a, b = x + w - .36, y + .08
        s.box(a + .06, b, .2, .24, '', f='white', ln=ln, lw=1, shape='rect'); [s.box(a, b + q, .12, .06, '', f='white', ln=ln, lw=1, shape='rect') for q in (.04, .13)]
        if top: s.text(x + .1, y + .05, w - .5, .34, (f'«{st}» ' if st else '') + f'**{name}**', pt, 'navy', anchor='m')
        return BX(x, y, w, h)
    def port(s, x, y, k=.18): return s.box(x - k / 2, y - k / 2, k, k, '', f='white', ln='navy', lw=1.5, shape='rect')
    def ball(s, x, y, dx, L=.5, t='', r=.11, pt=14, dy=0, ty=None):
        """Наданий інтерфейс: кружечок на ніжці довжиною L від точки (x, y) у напрямі dx, dy."""
        cx, cy = x + dx * L, y + dy * L; s.line(x, y, cx - dx * r, cy - dy * r, 'navy', 1.5, None); s.box(cx - r, cy - r, 2 * r, 2 * r, '', f='white', ln='navy', lw=1.75, shape='oval')
        if t: s.text(cx - 1, cy - .42 if ty is None else cy + ty, 2, .28, t, pt, 'gray', align='c')
        return cx, cy
    def sock(s, x, y, dx, L=.5, t='', r=.17, pt=14, dy=0, ty=None):
        """Потрібний інтерфейс: гніздо; (x, y) - межа компонента, центр дуги на відстані L."""
        cx, cy = x + dx * L, y + dy * L; s.line(x, y, cx - dx * r, cy - dy * r, 'navy', 1.5, None); a = {(1, 0): 270, (-1, 0): 90, (0, 1): 0, (0, -1): 180}[(dx, dy)]; s.arc(cx, cy, r, r, a - 90, a + 90, 'navy', 1.75, None, n=8)
        if t: s.text(cx - 1, cy - .46 if ty is None else cy + ty, 2, .28, t, pt, 'gray', align='c')
        return cx, cy
    def cube(s, x, y, w, h, name='', st='device', d=.2, f='white', ln='gray', pt=16, hh=None):
        """Вузол діаграми розгортання: куб; x, y - верхній лівий кут передньої грані."""
        s.path([(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)], ln, 1.5, None, closed=True, f='grayL'); s.path([(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)], ln, 1.5, None, closed=True, f='grayL'); s.box(x, y, w, h, '', f=f, ln=ln, lw=1.5, shape='rect')
        s.text(x + .05, y + .05, w - .1, hh or (.58 if st else .34), (f'«{st}»\n' if st else '') + f'**{name}**', pt if not st else min(pt, 15), 'navy', align='c'); return BX(x, y, w, h)
    def art(s, x, y, w, h, name, pt=14, st='artifact'):
        """Артефакт: прямокутник зі стереотипом і значком аркуша."""
        s.box(x, y, w, h, f'«{st}»\n**{name}**', pt, 'white', 'blue', 'ink', shape='rect', m=.05, minpt=12, lw=1.25); return BX(x, y, w, h)
    def unote(s, x, y, w, h, t, pt=14, to=None):
        """Нотатка UML: аркуш із загнутим кутом; to - точка, до якої веде штрихова лінія."""
        if to: s.line(x if to[0] < x else x + w if to[0] > x + w else min(max(to[0], x), x + w), min(max(to[1], y), y + h) if not x <= to[0] <= x + w else (y if to[1] < y else y + h), *to, 'gray', 1.25, None, dash='dash')
        k = .16; s.path([(x, y), (x + w - k, y), (x + w, y + k), (x + w, y + h), (x, y + h)], 'gray', 1.25, None, closed=True, f='bg'); s.path([(x + w - k, y), (x + w - k, y + k), (x + w, y + k)], 'gray', 1.25, None); s.fit(x + .1, y + .04, w - .22, h - .08, t, pt, minpt=12, color='ink', anchor='m')
    # ---- варіанти використання
    # ---- аналіз придатності, картки CRC, графи методів і полів (додано з презентацією 08)
    def bce(s, kind, cx, cy, name='', r=.27, pt=14, w=1.7, hl=False, side='b', f=None):
        """Об'єкт аналізу придатності: b граничний, c контролер, e сутність. hl - альтернативний потік (акцент). side - де підпис: b, t, r."""
        q = 'orange' if hl else {'b': 'blue', 'c': 'navy', 'e': 'green'}[kind]; s.box(cx - r, cy - r, 2 * r, 2 * r, '', f=f or {'b': 'blueL', 'c': 'white', 'e': 'greenL'}[kind], ln=q, lw=2, shape='oval')
        if kind == 'b': s.line(cx - r * 1.62, cy - r * .85, cx - r * 1.62, cy + r * .85, q, 2.25, None); s.line(cx - r * 1.62, cy, cx - r, cy, q, 2, None)
        if kind == 'c': s.path([(cx + r * .42, cy - r * 1.36), (cx - r * .06, cy - r), (cx + r * .42, cy - r * .64)], q, 2, None)
        if kind == 'e': s.line(cx - r, cy + r + .02, cx + r, cy + r + .02, q, 2.25, None)
        if name:
            n = sum(nlines2(v, w, pt, False) for v in name.split('\n')); h = n * lh(pt) + .02
            x, y, al = {'b': (cx - w / 2, cy + r + .06, 'c'), 't': (cx - w / 2, cy - r * 1.36 - h - .02, 'c'), 'r': (cx + r + .1, cy - h / 2, 'l')}[side]
            s.text(x, y, w, h, name, pt, 'orange' if hl else 'ink', align=al)
        o = BX(cx - r, cy - r, 2 * r, 2 * r); o.kind, o.r_, o.cx, o.cy = kind, r, cx, cy; return o
    def bl(s, a, b, t='', color='gray', head=None, via=(), at=None, bad=False, w=1.75, dash=None, pt=14):
        """Зв'язок об'єктів придатності a і b (результати bce або точки): лінія обрізана по колу. bad - заборонений, із хрестом."""
        g = lambda o: (o.cx, o.cy) if hasattr(o, 'cx') else o; p = [g(a)] + list(via) + [g(b)]
        def cut(o, z):
            c = g(o); L = math.dist(c, z)
            if not hasattr(o, 'cx') or not L: return c
            k = o.r_ + .03
            if o.kind == 'b' and z[0] < c[0] and abs(z[1] - c[1]) < (c[0] - z[0]) * .8: return c[0] - o.r_ * 1.62, c[1]
            return c[0] + (z[0] - c[0]) * k / L, c[1] + (z[1] - c[1]) * k / L
        q = [cut(a, p[1])] + p[1:-1] + [cut(b, p[-2])]; s.path(q, color, w, head, dash); i = (len(q) - 1) // 2; m = at or ((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2)
        if bad: s.cross(m[0], m[1], .12)
        if t: s.lab(m[0], m[1], t, pt, 'orange' if color == 'orange' else 'gray')
    def crc(s, x, y, w, h, name, resp, coll, pt=14, k=.64):
        """Картка CRC: назва, обов'язки ліворуч, помічники праворуч."""
        s.box(x, y, w, h, '', f='white', ln='gray', lw=1.25, shape='rect'); s.box(x, y, w, .4, name, pt + 2, 'grayL', 'gray', 'navy', True, 'rect', 'l', m=.12); s.line(x + w * k, y + .4, x + w * k, y + h, 'gray', 1, None)
        s.fit(x + .12, y + .47, w * k - .2, h - .52, '\n'.join(resp), pt, 12.5); s.fit(x + w * k + .1, y + .47, w * (1 - k) - .15, h - .52, '\n'.join(coll), pt, 12.5, color='gray')
    def mf(s, meth, fields, pos, edges, calls=(), mw=1.75, fw=1.45, h=.42, pt=14, hl=()):
        """Граф методів (прямокутники) і полів (овали) для LCOM: pos - {назва: (cx, cy)}, edges - [(метод, поле)], calls - [(метод, метод)]."""
        for a, b in edges: s.line(*pos[a], *pos[b], 'grayM' if a not in hl else 'orange', 1.75, None)
        for a, b in calls:
            (x1, y1), (x2, y2) = pos[a], pos[b]; d = 1 if x2 > x1 else -1; e = abs(x2 - x1) > .3
            s.big(s.line(x1 + d * mw / 2 if e else x1, y1 if e else y1 + math.copysign(h / 2, y2 - y1), x2 - d * mw / 2 if e else x2, y2 if e else y2 - math.copysign(h / 2, y2 - y1), 'orange', 2, 'arrow', dash='dash'))
        for m in meth: x, y = pos[m]; s.box(x - mw / 2, y - h / 2, mw, h, m, pt, 'blueL', 'blue', 'navy', True, 'rect', m=.03, minpt=12)
        for m in fields: x, y = pos[m]; s.box(x - fw / 2, y - h / 2, fw, h, m, pt, 'orangeL', 'orangeM', 'ink', shape='oval', minpt=12)
    def actor(s, x, y, name, pt=15, w=1.5):
        """Дійова особа: x - центр, y - верх. Висота фігурки 0,85."""
        s.box(x - .13, y, .26, .26, '', f='white', ln='navy', lw=1.75, shape='oval'); s.line(x, y + .26, x, y + .56, w=1.75, head=None); s.line(x - .2, y + .36, x + .2, y + .36, w=1.75, head=None)
        s.line(x, y + .56, x - .17, y + .85, w=1.75, head=None); s.line(x, y + .56, x + .17, y + .85, w=1.75, head=None); s.text(x - w / 2, y + .88, w, .5, name, pt, 'navy', True, 'c')
    def usecase(s, x, y, w, h, t, pt=15, f='blueL'): return s.box(x, y, w, h, t, pt, f, 'blue', shape='oval')
    # ---- картинки
    def pic(s, file, x, y, w, h, cap=None, alt=None, fit='in', frame=True):
        p = s.d.img(file); iw, ih = Image.open(p).size
        ch = 0
        if cap: ch = nlines(cap, w, 11) * lh(11) + 0.06
        hh = h - ch; k = min(w / iw, hh / ih); pw, phh = iw * k, ih * k
        px = x + (w - pw) / 2
        sh = s.s.shapes.add_picture(p, Inches(px), Inches(y), Inches(pw), Inches(phh))
        sh._element.nvPicPr.cNvPr.set('descr', alt or cap or '')
        if frame: line(sh, 'line', 1)
        if cap: s.text(x, y + phh + 0.05, w, ch, cap, 11, 'gray', align='c')
        s.info['pics'].append(file)
        return sh
    # ---- рідні діаграми
    def chart(s, kind, cats, series, x, y, w, h, title=None, colors=None, labels=True, fmt='General', ymax=None, ymin=None, xt=None, yt=None, legend=None, log=False, gap=60, points=None, pt=12, overlap=None, smooth=False, dash=(), below=()):
        types = {'bar': XL_CHART_TYPE.BAR_CLUSTERED, 'col': XL_CHART_TYPE.COLUMN_CLUSTERED, 'line': XL_CHART_TYPE.LINE_MARKERS, 'radar': XL_CHART_TYPE.RADAR_MARKERS, 'stack': XL_CHART_TYPE.COLUMN_STACKED, 'bstack': XL_CHART_TYPE.BAR_STACKED, 'plain': XL_CHART_TYPE.LINE, 'area': XL_CHART_TYPE.AREA_STACKED, 'xy': XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS}
        if kind == 'xy':
            cd = XyChartData()
            for n, pts in series:
                q = cd.add_series(n)
                for a, b in pts: q.add_data_point(a, b)
        else:
            cd = CategoryChartData(number_format=fmt); cd.categories = cats
            for n, v in series: cd.add_series(n, v)
        gf = s.s.shapes.add_chart(types[kind], Inches(x), Inches(y), Inches(w), Inches(h), cd); ch = gf.chart
        ch.font.size = Pt(pt); _color(ch.font.color, 'ink')
        ch.has_title = bool(title)
        if title:
            tf = ch.chart_title.text_frame; _par(tf.paragraphs[0], title, pt + 1, 'navy', True); ch.chart_title.include_in_layout = False
        ch.has_legend = legend if legend is not None else len(series) > 1
        if ch.has_legend: ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(pt)
        colors = colors or ['blue', 'orange', 'green', 'purple']
        pl = ch.plots[0]
        if kind in ('bar', 'col', 'stack', 'bstack'):
            pl.gap_width = gap
            if overlap is not None: pl.overlap = overlap
        for i, se in enumerate(pl.series):
            if kind in ('line', 'plain', 'radar', 'xy'):
                se.format.line.fill.solid(); _color(se.format.line.color, colors[i]); se.format.line.width = Pt(2.5)
                if i in dash: se.format.line.dash_style = MSO_LINE.DASH
                if kind != 'radar': se.smooth = smooth
                if kind in ('line', 'radar'):
                    se.marker.style = XL_MARKER_STYLE.CIRCLE; se.marker.size = 8; se.marker.format.fill.solid(); _color(se.marker.format.fill.fore_color, colors[i]); se.marker.format.line.fill.background()
            else: se.format.fill.solid(); _color(se.format.fill.fore_color, colors[i])
            if points and i == 0:
                for j, c in points.items(): q = se.points[j]; q.format.fill.solid(); _color(q.format.fill.fore_color, c)
        if labels and kind not in ('radar', 'xy', 'plain', 'area'):
            pl.has_data_labels = True; dl = pl.data_labels; dl.font.size = Pt(pt); dl.number_format = fmt; dl.number_format_is_linked = False; dl.show_value = True
            if kind in ('bar', 'col'): dl.position = XL_LABEL_POSITION.OUTSIDE_END
            elif kind == 'line':
                dl.position = XL_LABEL_POSITION.ABOVE
                for i in below:
                    q = pl.series[i].data_labels; q.show_value = True; q.position = XL_LABEL_POSITION.BELOW; q.font.size = Pt(pt); q.number_format = fmt; q.number_format_is_linked = False
            else: dl.position = XL_LABEL_POSITION.CENTER; _color(dl.font.color, 'white')
        if kind != 'radar':
            va, ca = ch.value_axis, ch.category_axis
            va.major_gridlines.format.line.fill.solid(); _color(va.major_gridlines.format.line.color, 'line'); va.major_gridlines.format.line.width = Pt(.5)
            va.format.line.fill.background(); ca.format.line.fill.solid(); _color(ca.format.line.color, 'gray')
            if hasattr(ca, 'has_major_gridlines'): ca.has_major_gridlines = False
            if kind in ('bar', 'bstack'): ca.reverse_order = True; va.visible = False; va.has_major_gridlines = False
            if ymax is not None: va.maximum_scale = ymax
            if ymin is None and kind in ('bar', 'col', 'stack', 'bstack') and not log: ymin = 0   # стовпці завжди від нуля
            if ymin is not None: va.minimum_scale = ymin
            ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
            if log:
                sc = va._element.find(qn('c:scaling')); lb = etree.Element(qn('c:logBase')); lb.set('val', '10'); sc.insert(0, lb)
            for ax, t in ((ca, xt), (va, yt)):
                if t: ax.has_title = True; _par(ax.axis_title.text_frame.paragraphs[0], t, pt, 'gray')
        else:
            va = ch.value_axis
            if ymax: va.maximum_scale = ymax
            va.minimum_scale = 0; va.tick_labels.font.size = Pt(10); va.major_gridlines.format.line.fill.solid(); _color(va.major_gridlines.format.line.color, 'line')
        lg = etree.Element(qn('c:lang')); lg.set('val', 'uk-UA'); d0 = ch._chartSpace.find(qn('c:date1904')); (d0.addnext(lg) if d0 is not None else ch._chartSpace.insert(0, lg))
        gf._element.nvGraphicFramePr.cNvPr.set('descr', title or 'діаграма')
        return ch

def nlines2(q, w, p, bold): 
    n = len(WARN); r = nlines(q, w, p, bold); del WARN[n:]; return r

# ---------------------------------------------------------------- презентація
class Deck:
    def __init__(s, meta, root):
        s.meta, s.root, s.slides, s.section_, s.sections = meta, root, [], '', []
        s.prs = Presentation(); s._theme(); s._layouts()
    def img(s, f): return os.path.join(s.root, 'рисунки', f)
    def _theme(s):
        prs = s.prs; prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
        m = prs.slide_master
        part = [r.target_part for r in m.part.rels.values() if r.reltype.endswith('/theme')][0]
        x = etree.fromstring(part.blob); A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
        x.set('name', THEME['name']); cs = x.find(f'.//{A}clrScheme'); cs.set('name', THEME['name'])
        for k, v in THEME['colors'].items():
            e = cs.find(A + k)
            for c in list(e): e.remove(c)
            etree.SubElement(e, A + 'srgbClr').set('val', v)
        fs = x.find(f'.//{A}fontScheme')
        for tag, f in (('majorFont', THEME['head']), ('minorFont', THEME['body'])): fs.find(A + tag).find(A + 'latin').set('typeface', f)
        part._blob = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
        bg = m.background.fill; bg.solid(); bg.fore_color.theme_color = TC.BACKGROUND_1
    def _layouts(s):
        prs = s.prs; L = prs.slide_layouts
        keep = {'Title Slide': 'Титул', 'Section Header': 'Розділ', 'Title Only': 'Зміст'}
        for l in list(L):
            if l.name not in keep: L.remove(l)
        m = prs.slide_master
        for ph in list(m.placeholders):
            if ph.placeholder_format.type in (15, 16, 13): ph._element.getparent().remove(ph._element)
        def place(ph, x, y, w, h, pt, col, anchor, bold=True):
            ph.left, ph.top, ph.width, ph.height = [Inches(v) for v in (x, y, w, h)]
            tf = ph.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            bp = tf._txBody.find(qn('a:bodyPr'))
            for c in list(bp): bp.remove(c)
            etree.SubElement(bp, qn('a:normAutofit'))
            ls = tf._txBody.find(qn('a:lstStyle'))
            for c in list(ls): ls.remove(c)
            l1 = etree.SubElement(ls, qn('a:lvl1pPr')); l1.set('algn', 'l'); l1.set('marL', '0'); l1.set('indent', '0'); etree.SubElement(l1, qn('a:buNone'))
            d = etree.SubElement(l1, qn('a:defRPr')); d.set('sz', str(int(pt * 100))); d.set('b', '1' if bold else '0'); d.set('cap', 'none')
            sf = etree.SubElement(d, qn('a:solidFill')); etree.SubElement(sf, qn('a:schemeClr')).set('val', col)
        place(m.placeholders[0], X0, .56, W, .62, 28, 'tx2', MSO_ANCHOR.MIDDLE)
        for b in m.placeholders:
            if b.placeholder_format.type == 2: b.left, b.top, b.width, b.height = [Inches(v) for v in (X0, Y0, W, H)]
        s.L = {}
        for l in L:
            nm = keep[l.name]; l.name = nm; s.L[nm] = l
            for ph in list(l.placeholders):
                if ph.placeholder_format.type in (15, 16, 13): ph._element.getparent().remove(ph._element)
            if nm == 'Зміст':
                place(l.placeholders[0], X0, .56, W, .62, 28, 'tx2', MSO_ANCHOR.MIDDLE)
                s._foot(l, 'gray')
            else:
                bg = l.background.fill; bg.solid(); bg.fore_color.theme_color = TC.BACKGROUND_1
                ph = list(l.placeholders)
                if nm == 'Титул':
                    place(ph[0], .8, 2.1, 6.9, 1.9, 40, 'tx2', MSO_ANCHOR.BOTTOM); place(ph[1], .8, 4.2, 6.9, 1.3, 20, 'accent5', MSO_ANCHOR.TOP, False)
                else:
                    place(ph[0], .8, 2.2, 6.6, 1.7, 40, 'tx2', MSO_ANCHOR.BOTTOM); place(ph[1], .8, 4.1, 6.6, 1.9, 20, 'accent5', MSO_ANCHOR.TOP, False)
                    s._foot(l, 'gray')
    def _foot(s, l, col):
        def tb(x, w, al):
            sp = copy.deepcopy(s._proto()); l.shapes._spTree.append(sp); return sp
        from pptx.shapes.autoshape import Shape
        for x, w, al, txt in ((X0 + 4.5, W - 5.1, 'r', s.meta['footer']), (12.23, .55, 'r', None)):
            sp = tb(x, w, al); sh = Shape(sp, l.shapes); sh.left, sh.top, sh.width, sh.height = Inches(x), Inches(7.02), Inches(w), Inches(.26)
            tf = _frame(sh, anchor='m'); p = tf.paragraphs[0]
            if txt: _par(p, txt, 11, col, align=al); sh.name = 'Назва курсу'
            else:
                p.alignment = PP_ALIGN.RIGHT; sh.name = 'Номер слайда'
                f = etree.SubElement(p._p, qn('a:fld')); f.set('id', '{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}'); f.set('type', 'slidenum')
                rp = etree.SubElement(f, qn('a:rPr')); rp.set('lang', 'uk-UA'); rp.set('sz', '1100'); rp.set('b', '1'); sf = etree.SubElement(rp, qn('a:solidFill')); sc = etree.SubElement(sf, qn('a:schemeClr')); sc.set('val', 'accent5' if col == 'gray' else 'bg2')
                etree.SubElement(f, qn('a:t')).text = '‹№›'
        for i, e in enumerate(l.shapes._spTree.iter(qn('p:cNvPr'))): e.set('id', str(i + 2))
    def _proto(s):
        if not hasattr(s, '_pr'):
            sl = s.prs.slides.add_slide(s.L.get('Зміст') or s.prs.slide_layouts[0]); s._pr = copy.deepcopy(sl.shapes.add_textbox(0, 0, 100, 100)._element)
            ids = s.prs.slides._sldIdLst; s.prs.part.drop_rel(ids[-1].rId); ids.remove(ids[-1])
        return s._pr
    # ---- слайди
    def _add(s, layout, title, notes, idea, src, vis):
        sl = s.prs.slides.add_slide(s.L[layout]); n = len(s.slides) + 1
        sl.shapes.title.text_frame.text = title
        info = dict(n=n, title=title, notes=notes.strip(), idea=idea, src=src, vis=vis, section=s.section_, pics=[], id=sl.slide_id)
        s.slides.append(info)
        if notes: sl.notes_slide.notes_text_frame.text = re.sub(r'[ \t]*\n[ \t]*', '\n', notes.strip())
        else: WARN.append(f'слайд {n}: немає нотаток')
        return Slide(s, sl, info)
    def slide(s, title, notes='', idea='', src='', vis='', tag=None):
        sl = s._add('Зміст', title, notes, idea, src, vis)
        if tw(title, 28, True) > W: WARN.append(f'слайд {sl.info["n"]}: заголовок задовгий ({tw(title, 28, True):.1f} д.)')
        sl.text(X0, .3, 9, .26, tag or s.section_, 12, 'blue', True, name='Розділ')
        if src: sl.text(X0, 7.02, 4.4, .26, 'Джерела: ' + src, 11, 'gray', anchor='m', name='Джерела')
        return sl
    def begin(s, num, name, sub, notes, idea=''):
        s.section_ = f'{num}. {name}' if num else name; s.sections.append((s.section_, len(s.slides)))
        sl = s._add('Розділ', name, notes, idea or 'Перехід до нового розділу', '', 'Титул розділу')
        sl.s.placeholders[1].text_frame.text = sub
        if num: sl.text(.8, 1.2, 3, .9, f'Розділ {num}', 24, 'gray', True)
        return sl
    def title(s, title, sub, notes):
        s.section_ = 'Вступ'; s.sections.append(('Вступ', 0))
        sl = s._add('Титул', title, notes, 'Тема і місце лекції в курсі', '', 'Титул'); sl.s.placeholders[1].text_frame.text = sub; return sl
    def save(s, path):
        ids = [i['id'] for i in s.slides]; P14 = 'http://schemas.microsoft.com/office/powerpoint/2010/main'
        pr = s.prs.part._element; ext = pr.find(qn('p:extLst'))
        if ext is None: ext = etree.SubElement(pr, qn('p:extLst'))
        e = etree.SubElement(ext, qn('p:ext')); e.set('uri', '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}')
        sl = etree.SubElement(e, f'{{{P14}}}sectionLst', nsmap={'p14': P14})
        import uuid
        for k, (n, a) in enumerate(s.sections):
            b = s.sections[k + 1][1] if k + 1 < len(s.sections) else len(ids)
            q = etree.SubElement(sl, f'{{{P14}}}section'); q.set('name', n); q.set('id', '{' + str(uuid.uuid5(uuid.NAMESPACE_DNS, n)).upper() + '}')
            l = etree.SubElement(q, f'{{{P14}}}sldIdLst')
            for i in ids[a:b]: etree.SubElement(l, f'{{{P14}}}sldId').set('id', str(i))
        cp = s.prs.core_properties; cp.title, cp.author, cp.subject, cp.language = s.meta['title'], s.meta['author'], s.meta['course'], 'uk-UA'; cp.keywords = ''; cp.comments = ''; cp.last_modified_by = s.meta['author']
        for sd in s.prs.slides:
            for r in sd._element.iter(qn('a:rPr')): r.set('lang', 'uk-UA')
        s.prs.save(path)
