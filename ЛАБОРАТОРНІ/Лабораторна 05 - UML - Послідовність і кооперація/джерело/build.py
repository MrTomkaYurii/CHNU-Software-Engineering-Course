# -*- coding: utf-8 -*-
"""python build.py [--figs] [--check]   збирає Word, PDF і заготовку звіту лабораторної 5.

Оформлення береться зі спільного ЛЕКЦІЇ/_збірка/docgen.py. PDF робить LibreOffice (soffice).
Щоб вставити справжні знімки, замініть файли рисунки/znimokN.png і приберіть слова «Місце для знімка» з підписів."""
import sys, os, glob, shutil, subprocess, tempfile
D = os.path.dirname(os.path.realpath(__file__)); LAB = os.path.dirname(D); ROOT = os.path.dirname(os.path.dirname(LAB))
sys.path.insert(0, os.path.join(ROOT, 'ЛЕКЦІЇ', '_збірка'))
import docgen as G
G.BOX['перевірка'] = ('Перевірте себе', '2E7D4F', 'E9F5EE')
NAME = 'Лабораторна 05 - Послідовність і комунікація'; HEAD = 'Лабораторна робота 5. UML: послідовність і комунікація'

class Lab(G.Doc):
    HEAD = HEAD; SUB = 'Блок Б. Аналіз і проєктування'; pages = None
    def page(s):
        s.head = s.HEAD; cp = s.d.core_properties; cp.title = s.head; super().page()
        h = s.d.sections[0].header.paragraphs[0]; h.text = 'ТСПП · ' + s.HEAD.split('.')[0] + '. Послідовність і комунікація'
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

def pdf(docx, out):
    t = tempfile.mkdtemp()
    subprocess.run(['soffice', '--headless', f'-env:UserInstallation=file://{t}/p', '--convert-to', 'pdf:writer_pdf_Export:{"ExportBookmarks":{"type":"boolean","value":"true"},"UseTaggedPDF":{"type":"boolean","value":"true"}}', '--outdir', t, docx], check=True, capture_output=True)
    shutil.copyfile(glob.glob(t + '/*.pdf')[0], out); shutil.rmtree(t)

def make(src, out, img, cls=Lab, topdf=True):
    import pymupdf
    pages = None
    for _ in range(3 if '\\toc' in src else 1):
        x = cls(5, cls.HEAD, cls.SUB, img); x.pages = pages; x.build(src); x.save(out + '.docx')
        if not topdf: return x, 0
        pdf(out + '.docx', out + '.pdf'); d = pymupdf.open(out + '.pdf'); new = [tuple(e) for e in d.get_toc() if e[0] <= 2]
        if new == pages: break
        pages = new
    return x, d.page_count

if __name__ == '__main__':
    if '--figs' in sys.argv: subprocess.run([sys.executable, D + '/figs/figs.py'], check=True, stderr=subprocess.DEVNULL)
    T = {os.path.basename(f): open(f, encoding='utf-8').read() for f in sorted(glob.glob(D + '/text/0*.md'))}; src = '\n'.join(T.values())
    x, n = make(src, os.path.join(LAB, NAME), LAB + '/рисунки')
    for w in x.warn: print('!', w)
    print('сторінок', n, '| рисунків', x.cnt['рис'], '| таблиць', x.cnt['табл'], '| знаків', len(src))
    class Zvit(Lab): HEAD = 'Звіт до лабораторної роботи 5'; SUB = 'UML: послідовність і комунікація'
    z, _ = make(open(D + '/text/zvit.md', encoding='utf-8').read(), LAB + '/заготовки/Звіт ЛР 5 - заготовка', LAB + '/рисунки', Zvit, False)
    for w in z.warn:
        if 'посилання' not in w: print('! заготовка:', w)
    if '--check' in sys.argv:
        import pymupdf; q = tempfile.gettempdir() + '/lab5'; shutil.rmtree(q, ignore_errors=True); os.makedirs(q)
        for i, p in enumerate(pymupdf.open(os.path.join(LAB, NAME + '.pdf')), 1): p.get_pixmap(dpi=75).save(f'{q}/{i:03}.png')
