# -*- coding: utf-8 -*-
"""python build.py [--figs] [--check]   збирає Word, PDF і заготовку звіту лабораторної 2.

--figs    перемалювати схеми (figs/figs.py)      --check   ще й сторінки у PNG (тека _перегляд, у сховище не йде)
Оформлення спільне з лекціями: ЛЕКЦІЇ/_збірка/docgen.py. PDF робить LibreOffice (soffice).
Щоб вставити справжній знімок, замініть рисунки/znimokN.png і приберіть «Місце для знімка:» з підпису.
Після заміни не запускайте --figs або приберіть відповідний рядок shot(...) у figs.py."""
import sys, os, glob, re, shutil, subprocess, tempfile
sys.dont_write_bytecode = True
D = os.path.dirname(os.path.realpath(__file__)); LAB = os.path.dirname(D); ROOT = os.path.dirname(os.path.dirname(LAB))
sys.path.insert(0, os.path.join(ROOT, 'ЛЕКЦІЇ', '_збірка'))
import docgen as G
G.BOX['перевірка'] = ('Перевірте себе', '2E7D4F', 'E9F5EE')
NAME = 'Лабораторна 02 - Jira, дефекти, запити, звіти'; TITLE = 'Jira. Процеси, запити, звіти, дефекти'

class Lab(G.Doc):
    HEAD = 'Лабораторна робота 2. ' + TITLE; SUB = 'Лекції 3, 4, 11 · Блок А. Процес'; pages = None
    def page(s):
        s.head = s.HEAD; s.d.core_properties.title = s.head; super().page()
    def toc(s):
        """зміст із готовими номерами сторінок, щоб його не треба було оновлювати вручну"""
        z = s.mk('Зміст назва', 'Normal'); s.font(z, 14, True, color=G.NAVY); s.par(z, 12, 6, 0, 0, G.AL.LEFT, True); s.d.add_paragraph('Зміст', z)
        L = s.pages or [(1, 'Зміст', 1)]
        for i, (lv, t, pg) in enumerate(L):
            p = s.d.add_paragraph(style=f'TOC {lv}')
            if i == 0:
                for k in ('begin', None, 'separate'):
                    r = p.add_run()
                    if k: r._r.append(G.el('w:fldChar', fldCharType=k))
                    else:
                        q = G.OxmlElement('w:instrText'); q.set(G.qn('xml:space'), 'preserve'); q.text = ' TOC \\o "1-2" \\h \\z \\u '; r._r.append(q)
            p.add_run(f'{t}\t{pg}')
            if i == len(L) - 1: p.add_run()._r.append(G.el('w:fldChar', fldCharType='end'))

class Zvit(Lab): HEAD = 'Звіт до лабораторної роботи 2'; SUB = TITLE

def nbh(t):
    """нерозривний дефіс у номерах SZ-7, ФВ-3.1; у запитах (моноширинний текст) дефіс лишається звичайним, щоб їх можна було копіювати"""
    return ''.join(p if p.startswith('`') else re.sub(r'\b(SZ|ФВ|ВВ|НФВ)-(?=\d)', '\\1\u2011', p) for p in re.split(r'(```.*?```|`[^`\n]+`)', t, flags=re.S))

def glue(x):
    """абзац-вступ не відривається від списку під ним"""
    P = x.d.paragraphs
    for a, b in zip(P, P[1:]):
        if a.style.name == 'Body Text' and b.style.name.startswith('List') and a._p.getnext() is b._p: a.paragraph_format.keep_with_next = True

def pdf(docx, out):
    t = tempfile.mkdtemp()
    subprocess.run(['soffice', '--headless', f'-env:UserInstallation=file://{t}/p', '--convert-to', 'pdf:writer_pdf_Export:{"ExportBookmarks":{"type":"boolean","value":"true"},"UseTaggedPDF":{"type":"boolean","value":"true"}}', '--outdir', t, docx], check=True, capture_output=True)
    shutil.copyfile(glob.glob(t + '/*.pdf')[0], out); shutil.rmtree(t)

if __name__ == '__main__':
    import pymupdf
    if '--figs' in sys.argv: subprocess.run([sys.executable, D + '/figs/figs.py'], check=True)
    src = '\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(D + '/text/0*.md')))
    out = os.path.join(LAB, NAME); pages = None
    for _ in range(3):
        x = Lab(2, Lab.HEAD, Lab.SUB, LAB + '/рисунки'); x.pages = pages; x.build(nbh(src)); glue(x); x.save(out + '.docx'); pdf(out + '.docx', out + '.pdf')
        d = pymupdf.open(out + '.pdf'); new = [tuple(e) for e in d.get_toc() if e[0] <= 2]
        if new == pages: break
        pages = new
    for w in x.warn: print('!', w)
    print('сторінок', d.page_count, '| рисунків', x.cnt['рис'], '| таблиць', x.cnt['табл'], '| знаків', len(src))
    z = Zvit(2, Zvit.HEAD, Zvit.SUB, LAB + '/рисунки'); z.build(open(D + '/text/zvit.md', encoding='utf-8').read()); os.makedirs(LAB + '/заготовки', exist_ok=True); z.save(LAB + '/заготовки/Звіт ЛР 2 - заготовка.docx')
    for w in z.warn:
        if 'посилання' not in w: print('! заготовка:', w)
    if '--check' in sys.argv:
        q = D + '/_перегляд'; shutil.rmtree(q, ignore_errors=True); os.makedirs(q)
        for i, p in enumerate(d, 1): p.get_pixmap(dpi=75).save(f'{q}/{i:03}.png')
