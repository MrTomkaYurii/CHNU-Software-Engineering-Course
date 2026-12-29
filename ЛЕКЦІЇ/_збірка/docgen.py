# -*- coding: utf-8 -*-
"""Розмітка (text/*.md) -> Word. Усе оформлення живе у стилях, а не в абзацах.

# / ## / ###       заголовки 1–3 (номер ставить стиль)      #! заголовок без номера
- / 1.             списки                                   ```  код
::: означення|правило|приклад|кейс|увага|історія|картка  Назва  ... :::
![Підпис {#id}](файл.png|ширина_см)       Таблиця: Підпис {#id} {w=2,3,4} і далі | таблиця |
{рис:id} {табл:id} — перехресні посилання   \\pagebreak — розрив сторінки
"""
import re, os, sys, glob, datetime
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_BREAK
from docx.enum.style import WD_STYLE_TYPE as ST
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

FONT = 'Times New Roman'; MONO = 'Consolas'; NAVY = RGBColor(0x1F, 0x3A, 0x5F)
TEXT_W = 17.0  # см: A4 мінус поля 2.5 і 1.5
BOX = {'картка': ('Запах', '7A5C00', 'FBF6E3'), 'означення': ('Означення', '1F3A5F', 'EAF0F7'), 'правило': ('Правило', '2E7D4F', 'E9F5EE'),
       'приклад': ('Приклад', '8A6D1B', 'FBF5E3'), 'кейс': ('Кейс', '6A4C93', 'F2EDF8'),
       'увага': ('Увага', 'B5482A', 'FCEEE9'), 'історія': ('Історія', '5B6770', 'F0F2F4')}

def el(tag, **kw):
    e = OxmlElement(tag)
    for k, v in kw.items(): e.set(qn('w:' + k), str(v))
    return e

class Doc:
    def __init__(s, num, title, subject, imgdir, plan=False):
        s.plan = plan; s.head = title if plan else f'Лекція {num}. {title}'; s.n = num; s.img = imgdir; s.d = Document(); s.title = title
        s.ids = {}; s.cnt = {'рис': 0, 'табл': 0}; s.bm = 100; s.warn = []; s.used = set(); s.nl = None
        cp = s.d.core_properties
        cp.title = s.head; cp.subject = subject; cp.author = 'Томка Ю. Я.'; cp.language = 'uk-UA'
        cp.comments = ''; cp.keywords = 'ТСПП'
        s.styles(); s.numbering(); s.page(); s.cover(subject)

    # ---------- стилі ----------
    def mk(s, name, base='Normal', kind=ST.PARAGRAPH):
        try: st = s.d.styles[name]
        except KeyError: st = s.d.styles.add_style(name, kind)
        if base and name != 'Normal': st.base_style = s.d.styles[base]
        st.hidden = False; st.quick_style = True
        return st

    def font(s, st, size=None, bold=None, italic=None, color=None, name=FONT):
        f = st.font; f.name = name
        rf = st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(rf.attrib):
            if 'Theme' in a or 'theme' in a: del rf.attrib[a]
        for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'): rf.set(qn('w:' + a), name)
        if size: f.size = Pt(size)
        if bold is not None: f.bold = bold
        if italic is not None: f.italic = italic
        if color is not None: f.color.rgb = color

    def par(s, st, before=0, after=0, first=None, left=None, al=None, keep=None, together=None, line=1.0):
        p = st.paragraph_format; p.space_before = Pt(before); p.space_after = Pt(after); p.line_spacing = line
        if first is not None: p.first_line_indent = Cm(first)
        if left is not None: p.left_indent = Cm(left)
        if al is not None: p.alignment = al
        if keep is not None: p.keep_with_next = keep
        if together is not None: p.keep_together = together

    def styles(s):
        b = RGBColor(0, 0, 0)
        n = s.mk('Normal'); s.font(n, 12, color=b); s.par(n); n.paragraph_format.widow_control = True
        lang = el('w:lang', val='uk-UA', eastAsia='uk-UA'); n.element.rPr.append(lang)
        t = s.mk('Body Text'); s.font(t, 12); s.par(t, 0, 4, 1.25, 0, AL.JUSTIFY)
        for i, (sz, bf, af) in enumerate([(16, 18, 8), (14, 14, 6), (12, 10, 4)], 1):
            h = s.mk(f'Heading {i}'); s.font(h, sz, True, False, NAVY); s.par(h, bf, af, 0, 0, AL.LEFT, True, True)
        h = s.mk('Заголовок без номера', 'Normal'); s.font(h, 16, True, False, NAVY); s.par(h, 18, 8, 0, 0, AL.LEFT, True, True)
        h.element.get_or_add_pPr().append(el('w:outlineLvl', val=0))
        x = s.mk('Title'); s.font(x, 22, True, False, NAVY); s.par(x, 6, 10, 0, 0, AL.LEFT)
        bd = x.element.pPr.find(qn('w:pBdr'))
        if bd is not None: x.element.pPr.remove(bd)
        x = s.mk('Subtitle'); s.font(x, 12, False, False, RGBColor(0x55, 0x5F, 0x69)); s.par(x, 0, 2, 0, 0, AL.LEFT)
        c = s.mk('Caption'); s.font(c, 11, False, False, b); s.par(c, 4, 10, 0, 0, AL.CENTER, together=True)
        c = s.mk('Підпис таблиці', 'Caption'); s.font(c, 11); s.par(c, 8, 4, 0, 0, AL.LEFT, True, True)
        c = s.mk('Рисунок'); s.par(c, 8, 0, 0, 0, AL.CENTER, True)
        c = s.mk('Текст таблиці'); s.font(c, 10.5); s.par(c, 1.5, 1.5, 0, 0, AL.LEFT)
        c = s.mk('Шапка таблиці', 'Текст таблиці'); s.font(c, 10.5, True, color=RGBColor(255, 255, 255)); s.par(c, 2, 2, 0, 0, AL.LEFT, True)
        c = s.mk('Код'); s.font(c, 9.5, name=MONO); s.par(c, 0, 0, 0, 0.3, AL.LEFT)
        s.shade(c, 'BFC7CF', 'F5F6F8'); c.element.rPr.append(el('w:noProof'))
        c = s.mk('Література'); s.font(c, 11); s.par(c, 0, 3, -0.9, 0.9, AL.LEFT)
        for k, (nm, col, bg) in BOX.items():
            c = s.mk('Блок ' + nm); s.font(c, 11.5); s.par(c, 0, 0, 0, 0.35, AL.JUSTIFY); c.paragraph_format.right_indent = Cm(0.2); s.shade(c, col, bg)
            z = s.mk('Блок ' + nm + ' назва', 'Блок ' + nm); s.font(z, 11.5, True, color=RGBColor.from_string(col)); s.par(z, 8, 0, 0, 0.35, AL.LEFT, True); z.next_paragraph_style = c
        for nm in ('List Bullet', 'List Number', 'List Bullet 2'):
            c = s.mk(nm); s.font(c, 12); s.par(c, 0, 2, al=AL.JUSTIFY)
        c = s.mk('Код у тексті', None, ST.CHARACTER); s.font(c, 10.5, name=MONO)
        for i, l in ((1, 0), (2, .6), (3, 1.2)):
            c = s.mk(f'TOC {i}'); s.font(c, 11, i == 1); s.par(c, 3 if i == 1 else 0, 1, 0, l, AL.LEFT)
            tb = el('w:tabs'); tb.append(el('w:tab', val='right', leader='dot', pos=int(TEXT_W * 567))); c.element.get_or_add_pPr().insert(0, tb)
        for nm in ('Title', 'Heading 1', 'Heading 2', 'Heading 3', 'Заголовок без номера', 'Шапка таблиці', 'Рисунок', 'Код'):
            s.d.styles[nm].element.get_or_add_pPr().insert_element_before(el('w:suppressAutoHyphens'), 'w:spacing', 'w:ind', 'w:contextualSpacing', 'w:jc', 'w:outlineLvl')
        for nm in ('Header', 'Footer'):
            c = s.mk(nm); s.font(c, 9.5, color=RGBColor(0x55, 0x5F, 0x69))
        t = s.d.styles.add_style('ТСПП Таблиця', ST.TABLE); t.base_style = s.d.styles['Normal Table']
        t.element.append(parse_xml(f'<w:tblPr {nsdecls("w")}><w:tblStyleRowBandSize w:val="1"/><w:tblBorders>' + ''.join(
            f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="AEB8C2"/>' for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')) +
            '</w:tblBorders><w:tblCellMar><w:left w:w="85" w:type="dxa"/><w:right w:w="85" w:type="dxa"/></w:tblCellMar></w:tblPr>'))
        t.element.append(parse_xml(f'<w:tblStylePr {nsdecls("w")} w:type="firstRow"><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="1F3A5F"/></w:tcPr></w:tblStylePr>'))
        t.element.append(parse_xml(f'<w:tblStylePr {nsdecls("w")} w:type="band2Horz"><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="F4F6F9"/></w:tcPr></w:tblStylePr>'))

    def shade(s, st, col, bg):
        pp = st.element.get_or_add_pPr()
        pp.insert_element_before(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="6" w:color="{col}"/></w:pBdr>'),
                                 'w:shd', 'w:tabs', 'w:suppressAutoHyphens', 'w:spacing', 'w:ind', 'w:jc', 'w:outlineLvl')
        pp.insert_element_before(el('w:shd', val='clear', color='auto', fill=bg), 'w:tabs', 'w:suppressAutoHyphens', 'w:spacing', 'w:ind', 'w:jc', 'w:outlineLvl')

    def numbering(s):
        nb = s.d.part.numbering_part.element
        for c in list(nb): nb.remove(c)
        def abst(i, lv, multi='multilevel'):
            nb.append(parse_xml(f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{i}"><w:multiLevelType w:val="{multi}"/>{lv}</w:abstractNum>'))
        h = ''
        for i, t in enumerate(('%1.', '%1.%2', '%1.%2.%3')):
            h += (f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading{i+1}"/><w:suff w:val="space"/>'
                  f'<w:lvlText w:val="{t}"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:lvl>')
        abst(1, h)
        bl = lambda i, st, ch, l: (f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="bullet"/>{st}<w:lvlText w:val="{ch}"/><w:lvlJc w:val="left"/>'
                                   f'<w:pPr><w:ind w:left="{l}" w:hanging="340"/></w:pPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr></w:lvl>')
        abst(2, bl(0, '<w:pStyle w:val="ListBullet"/>', '•', 1050) + bl(1, '<w:pStyle w:val="ListBullet2"/>', '–', 1600))
        abst(3, '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="ListNumber"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="1110" w:hanging="400"/></w:pPr></w:lvl>')
        for i in (1, 2, 3): nb.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="{i}"><w:abstractNumId w:val="{i}"/></w:num>'))
        s.nextnum = 10
        for st, num, lvl in (('Heading 1', 1, 0), ('Heading 2', 1, 1), ('Heading 3', 1, 2), ('List Bullet', 2, 0), ('List Bullet 2', 2, 1), ('List Number', 3, 0)):
            pp = s.d.styles[st].element.get_or_add_pPr()
            o = pp.find(qn('w:numPr'));
            if o is not None: pp.remove(o)
            if s.plan and st.startswith('Heading'): continue
            ip = pp.find(qn('w:ind'))
            if ip is not None: pp.remove(ip)
            np = el('w:numPr'); np.append(el('w:ilvl', val=lvl)); np.append(el('w:numId', val=num))
            pp.insert_element_before(np, 'w:suppressLineNumbers', 'w:pBdr', 'w:shd', 'w:tabs', 'w:suppressAutoHyphens', 'w:spacing', 'w:ind', 'w:contextualSpacing', 'w:jc', 'w:outlineLvl')

    def page(s):
        c = s.d.sections[0]; c.page_width = Cm(21); c.page_height = Cm(29.7)
        c.left_margin = Cm(2.5); c.right_margin = Cm(1.5); c.top_margin = Cm(2); c.bottom_margin = Cm(2)
        c.header_distance = Cm(1); c.footer_distance = Cm(1)
        c.header.paragraphs[0].text = f'ТСПП · {s.head}'
        p = c.footer.paragraphs[0]; p.alignment = AL.CENTER; s.field(p, 'PAGE', '1')
        s.d.settings.element.append(el('w:autoHyphenation', val='true'))

    def field(s, p, code, res='', bold=False):
        for k in ('begin', None, 'separate', 'r', 'end'):
            r = p.add_run()
            if bold: r.bold = True
            if k is None:
                i = OxmlElement('w:instrText'); i.set(qn('xml:space'), 'preserve'); i.text = f' {code} '; r._r.append(i)
            elif k == 'r': r.text = res
            else: r._r.append(el('w:fldChar', fldCharType=k))

    def cover(s, subject):
        s.d.add_paragraph('Технологія створення програмних продуктів', 'Subtitle')
        s.d.add_paragraph(s.head, 'Title')
        s.d.add_paragraph(subject, 'Subtitle')

    # ---------- текст ----------
    TOK = re.compile(r'(\*\*.+?\*\*|\*[^*\s][^*]*?\*|`[^`]+`|\{(?:рис|табл):[\w-]+\}|<https?://[^>]+>|\^\{[^}]+\})')
    def runs(s, p, t):
        t = re.sub(r'(?<=[ («\u00a0])([авзійоуяАВЗІЙОУЯ]|на|до|за|із|зі|та|не|що|як|це|чи|по|від|або|для|при|без|під|над) ', lambda m: m[1] + '\u00a0', ' ' + t)[1:]
        t = re.sub(r'(?<![\d.,])(\d{1,3}) (?=\d{3}(?!\d))', '\\1\u00a0', t); t = re.sub(r'(\d) (?=(?:%|год|км|млн|млрд|грн|тис)\b|%)', '\\1\u00a0', t)
        t = re.sub(r"(?<=\w)'(?=\w)", '’', t); t = re.sub(r'([Рр]ис|[Тт]абл)\. \{', '\\1.\u00a0{', t)
        t = re.sub(r' (–|—) ', '\u00a0\\1 ', t); t = re.sub(r'(\d) (%|грн|с\.|рр?\.|осіб|днів|год|млн|млрд|тис\.)', '\\1\u00a0\\2', t)
        t = re.sub(r'(№|рис\.|табл\.|с\.|п\.) (\d)', '\\1\u00a0\\2', t)
        for x in s.TOK.split(t):
            if not x: continue
            if x.startswith('**'):
                n = len(p.runs); s.runs(p, x[2:-2])
                for r in p.runs[n:]: r.bold = True
            elif x.startswith('^{'): p.add_run(x[2:-1]).font.superscript = True
            elif x[0] == '`': p.add_run(x[1:-1].replace('\u00a0', ' '), style='Код у тексті')
            elif x[0] == '*' and len(x) > 2: p.add_run(x[1:-1]).italic = True
            elif re.fullmatch(r'\{(рис|табл):[\w-]+\}', x):
                k = x[1:-1]; s.used.add(k); s.field(p, f'REF {s.bid(k)} \\h', s.ids.get(k, '??'))
                if k not in s.ids: s.warn.append('немає цілі ' + k)
            elif x.startswith('<http'): s.link(p, x[1:-1])
            else: p.add_run(x)
        return p

    def bid(s, k): return '_Ref_' + ('F' if k[0] == 'р' else 'T') + '_' + re.sub(r'\W', '_', k.split(':')[1])

    def link(s, p, url):
        rid = p.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
        h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rid)
        r = parse_xml(f'<w:r {nsdecls("w")}><w:rPr><w:color w:val="1F5FA8"/><w:u w:val="single"/></w:rPr><w:t></w:t></w:r>'); r.find(qn('w:t')).text = url
        h.append(r); p._p.append(h)

    def caption(s, kind, text, k, style):
        s.cnt[kind] += 1; lab = 'Рисунок' if kind == 'рис' else 'Таблиця'
        p = s.d.add_paragraph(style=style); s.bm += 1
        p.add_run(lab + '\u00a0')
        if k: p._p.append(el('w:bookmarkStart', id=s.bm, name=s.bid(f'{kind}:{k}')))
        p.add_run(f'{s.n}.'); s.field(p, f'SEQ {lab} \\* ARABIC', str(s.cnt[kind]))
        if k: p._p.append(el('w:bookmarkEnd', id=s.bm))
        p.add_run(' — '); s.runs(p, text); return p

    def scan(s, src):
        c = {'рис': 0, 'табл': 0}
        for m in re.finditer(r'(?m)^(?:!\[|(Таблиця: ))(.*)$', src):
            k = 'табл' if m[1] else 'рис'; c[k] += 1; i = re.search(r'\{#([\w-]+)\}', m[2])
            if i:
                if f'{k}:{i[1]}' in s.ids: s.warn.append('повтор id ' + i[1])
                s.ids[f'{k}:{i[1]}'] = f'{s.n}.{c[k]}'

    def table(s, rows, w):
        nc = len(rows[0]); w = w or [1] * nc
        if any(len(r) != nc for r in rows) or len(w) != nc: s.warn.append(f'стовпці таблиці: {rows[0]}')
        tot = sum(w); w = [x / tot * TEXT_W for x in w]
        t = s.d.add_table(len(rows), nc, style='ТСПП Таблиця'); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        lk = t._tbl.tblPr.find(qn('w:tblLook'))
        if lk is not None: t._tbl.tblPr.remove(lk)
        t._tbl.tblPr.append(el('w:tblLook', val='0420', firstRow=1, lastRow=0, firstColumn=0, lastColumn=0, noHBand=0, noVBand=1))
        for j, g in enumerate(t._tbl.tblGrid.findall(qn('w:gridCol'))): g.set(qn('w:w'), str(int(w[j] * 567)))
        for i, r in enumerate(rows):
            tr = t.rows[i]; pr = tr._tr.get_or_add_trPr(); pr.append(el('w:cantSplit'))
            if i == 0: pr.append(el('w:tblHeader'))
            for j in range(nc):
                c = tr.cells[j]; c.width = Cm(w[j]); parts = (r[j] if j < len(r) else '').split('<br>')
                for q, x in enumerate(parts):
                    p = c.paragraphs[0] if q == 0 else c.add_paragraph()
                    p.style = 'Шапка таблиці' if i == 0 else 'Текст таблиці'; s.runs(p, x.strip())
                    if len(rows) <= 12 and i < len(rows) - 1: p.paragraph_format.keep_with_next = True
        sp = s.d.add_paragraph(style='Normal'); sp.paragraph_format.line_spacing = Pt(8)

    def picture(s, f, w, alt):
        path = os.path.join(s.img, f)
        p = s.d.add_paragraph(style='Рисунок')
        if not os.path.exists(path): s.warn.append('немає ' + f); p.add_run('[' + f + ']'); return
        from PIL import Image
        im = Image.open(path); W, H = im.size; w = min(w, TEXT_W)
        if w * H / W > 20: w = 20 * W / H
        shp = p.add_run().add_picture(path, width=Cm(w)); shp._inline.docPr.set('descr', alt); shp._inline.docPr.set('title', alt[:80])

    def toc(s):
        s.d.add_paragraph('Зміст', 'Заголовок без номера').style = s.mk('Зміст назва', 'Normal')
        z = s.d.styles['Зміст назва']; s.font(z, 14, True, color=NAVY); s.par(z, 12, 6, 0, 0, AL.LEFT, True)
        s.field(s.d.add_paragraph(style='Normal'), 'TOC \\o "1-2" \\h \\z \\u', 'Оновіть зміст: F9')

    def build(s, src):
        s.scan(src); L = src.split('\n'); i = 0; first = {}
        while i < len(L):
            t = L[i].rstrip(); i += 1
            if not t.strip() or t.startswith('<!--'): s.nl = s.nl if not t.strip() else None; continue
            if not re.match(r'\d+\. ', t): s.nl = None
            if t == '\\pagebreak': s.newpage = True
            elif t == '\\toc': s.toc()
            elif t.startswith('#! '):
                p = s.d.add_paragraph(style='Заголовок без номера'); s.runs(p, t[3:])
                if getattr(s, 'newpage', False): p.paragraph_format.page_break_before = True; s.newpage = False
            elif m := re.match(r'(#{1,3}) (.*)', t): s.runs(s.d.add_paragraph(style=f'Heading {len(m[1])}'), m[2])
            elif t.startswith('```'):
                while not L[i].startswith('```'):
                    p = s.d.add_paragraph(L[i], 'Код'); i += 1
                    if not L[i].startswith('```'): p.paragraph_format.keep_with_next = True
                i += 1; s.d.add_paragraph(style='Normal').paragraph_format.line_spacing = Pt(8)
            elif t.startswith('::: '):
                k, _, nm = t[4:].partition(' '); lab = BOX[k][0]; st = 'Блок ' + lab
                p = s.d.add_paragraph(style=st + ' назва'); s.runs(p, f'{lab}. {nm}' if nm else lab)
                body = []
                while L[i].strip() != ':::': body.append(L[i]); i += 1
                i += 1; body = [b for b in body if b.strip()]
                for q, b in enumerate(body):
                    p = s.d.add_paragraph(style=st)
                    s.runs(p, ('•\u00a0' + b[2:]) if b.startswith('- ') else b)
                    if len(body) < 9 and q < len(body) - 1: p.paragraph_format.keep_with_next = True
                    p.paragraph_format.keep_together = True
                s.d.add_paragraph(style='Normal').paragraph_format.line_spacing = Pt(8)
            elif t.startswith('!['):
                m = re.match(r'!\[(.*?)(?: \{#([\w-]+)\})?\]\(([^|)]+)\|?([\d.]*)\)', t)
                s.picture(m[3], float(m[4] or 16), m[1]); s.caption('рис', m[1], m[2], 'Caption')
            elif t.startswith('Таблиця: '):
                w = re.search(r'\{w=([\d.,]+)\}', t); k = re.search(r'\{#([\w-]+)\}', t)
                cap = re.sub(r'\s*\{[#w][^}]*\}', '', t[9:]); s.caption('табл', cap, k and k[1], 'Підпис таблиці'); rows = []
                while not L[i].strip(): i += 1
                while i < len(L) and L[i].startswith('|'):
                    if not re.match(r'^\|[\s:|-]+\|$', L[i]): rows.append([c.strip().replace('¦', '|') for c in L[i].strip()[1:-1].split('|')])
                    i += 1
                s.table(rows, w and [float(x) for x in w[1].split(',')])
            elif t.startswith('|'):  # таблиця без підпису
                m = re.search(r'\{w=([\d.,]+)\}', L[i - 2]) if i > 1 else None; rows = []; i -= 1
                while i < len(L) and L[i].startswith('|'):
                    if not re.match(r'^\|[\s:|-]+\|$', L[i]): rows.append([c.strip() for c in L[i].strip()[1:-1].split('|')])
                    i += 1
                s.table(rows, m and [float(x) for x in m[1].split(',')])
            elif t.startswith('  - '): s.runs(s.d.add_paragraph(style='List Bullet 2'), t[4:])
            elif t.startswith('- '): s.runs(s.d.add_paragraph(style='List Bullet'), t[2:])
            elif m := re.match(r'(\d+)\. (.*)', t):
                if s.nl is None or m[1] == '1':
                    s.nextnum += 1; s.nl = s.nextnum; nb = s.d.part.numbering_part.element
                    nb.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="{s.nl}"><w:abstractNumId w:val="3"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="{m[1]}"/></w:lvlOverride></w:num>'))
                p = s.d.add_paragraph(style='List Number'); np = el('w:numPr'); np.append(el('w:ilvl', val=0)); np.append(el('w:numId', val=s.nl))
                p._p.get_or_add_pPr().append(np); s.runs(p, m[2])
            elif m := re.match(r'\[(\d+)\] (.*)', t):
                p = s.d.add_paragraph(style='Література'); p.add_run(f'{m[1]}.\u2002'); s.runs(p, m[2])
            else:
                p = s.runs(s.d.add_paragraph(style='Body Text'), t.strip())
                if re.match(r'\*\*\d+\.\*\* ', t): p.paragraph_format.keep_with_next = True
        for k in s.ids:
            if k not in s.used: s.warn.append('немає посилання на ' + k)

    def save(s, path): s.d.save(path)
