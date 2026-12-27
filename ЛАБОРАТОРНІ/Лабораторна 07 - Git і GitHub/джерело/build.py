# -*- coding: utf-8 -*-
"""python build.py [--runs] [--figs] [--check]   збирає Word, PDF і заготовку звіту лабораторної 7.

--runs  наново виконує всі команди (Linux; створює /home/olena, /home/taras, /srv/git) і записує сеанси/*.txt та *.ansi
--figs  перемальовує схеми, місця для знімків і знімки термінала
Блок ```сеанс  у тексті бере справжній вивід із сеанси/НАЗВА.txt; «НАЗВА 1-17» або «НАЗВА 35-» означає рядки.
Оформлення зі спільного ЛЕКЦІЇ/_збірка/docgen.py. PDF робить LibreOffice (soffice).
Щоб вставити справжні знімки, замініть файли рисунки/znimokN.png і приберіть слова «Місце для знімка» з підписів."""
import sys, os, glob, re, shutil, subprocess, tempfile
D = os.path.dirname(os.path.realpath(__file__)); LAB = os.path.dirname(D); ROOT = os.path.dirname(os.path.dirname(LAB))
sys.path.insert(0, os.path.join(ROOT, 'ЛЕКЦІЇ', '_збірка'))
import docgen as G
G.BOX['перевірка'] = ('Перевірте себе', '2E7D4F', 'E9F5EE')
NAME = 'Лабораторна 07 - Git і GitHub'

class Lab(G.Doc):
    HEAD = 'Лабораторна робота 7. Git і GitHub'; SUB = 'Блок В. Створення і якість'; pages = None
    def page(s):
        s.head = s.HEAD; s.d.core_properties.title = s.head; super().page()
        s.d.sections[0].header.paragraphs[0].text = 'ТСПП · Лабораторна робота 7. Git і GitHub'
    def build(s, src):
        """довгий сеанс можна розірвати між сторінками, але лише перед новою командою; рядок із двокрапкою тримається свого блоку"""
        super().build(src); P = list(s.d.paragraphs); code = lambda p: p.style.name == 'Код'; i = 0
        while i < len(P):
            if not code(P[i]): i += 1; continue
            if i and P[i - 1].text.endswith((':', '?')): P[i - 1].paragraph_format.keep_with_next = True
            j = i
            while j < len(P) and code(P[j]): j += 1
            for k in range(i + 4, j - 3):
                if P[k].text.startswith(('$ ', '# ')) and not P[k - 1].text.startswith('# '): P[k - 1].paragraph_format.keep_with_next = False
            i = j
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

def sessions(src):
    def f(m):
        nm, _, rg = m[1].strip().partition(' '); L = open(f'{D}/сеанси/{nm}.txt', encoding='utf-8').read().rstrip('\n').split('\n')
        if rg: a, _, b = rg.partition('-'); L = L[int(a) - 1:int(b) if b else None]
        return '```\n' + '\n'.join(x.expandtabs(4) or ' ' for x in L) + '\n```'
    return re.sub(r'```сеанс\n(.*?)\n```', f, src)

def pdf(docx, out):
    t = tempfile.mkdtemp()
    subprocess.run(['soffice', '--headless', f'-env:UserInstallation=file://{t}/p', '--convert-to', 'pdf:writer_pdf_Export:{"ExportBookmarks":{"type":"boolean","value":"true"},"UseTaggedPDF":{"type":"boolean","value":"true"}}', '--outdir', t, docx], check=True, capture_output=True)
    shutil.copyfile(glob.glob(t + '/*.pdf')[0], out); shutil.rmtree(t)

def make(src, out, img, cls=Lab, topdf=True):
    import pymupdf
    pages = None
    for _ in range(3 if '\\toc' in src else 1):
        x = cls(7, cls.HEAD, cls.SUB, img); x.pages = pages; x.build(src); x.save(out + '.docx')
        if not topdf: return x, 0
        pdf(out + '.docx', out + '.pdf'); d = pymupdf.open(out + '.pdf'); new = [tuple(e) for e in d.get_toc() if e[0] <= 2]
        if new == pages: break
        pages = new
    return x, d.page_count

if __name__ == '__main__':
    py = lambda f: subprocess.run([sys.executable, f], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    if '--runs' in sys.argv: [py(f'{D}/сеанси/run_{k}.py') for k in 'abc']
    if '--figs' in sys.argv: py(D + '/figs/figs.py'); py(D + '/figs/screens.py')
    src = sessions('\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(D + '/text/0*.md'))))
    x, n = make(src, os.path.join(LAB, NAME), LAB + '/рисунки')
    for w in x.warn: print('!', w)
    print('сторінок', n, '| рисунків', x.cnt['рис'], '| таблиць', x.cnt['табл'], '| знаків', len(src))
    class Zvit(Lab): HEAD = 'Звіт до лабораторної роботи 7'; SUB = 'Git і GitHub'
    z, _ = make(open(D + '/text/zvit.md', encoding='utf-8').read(), LAB + '/заготовки/Звіт ЛР 7 - заготовка', LAB + '/рисунки', Zvit, False)
    for w in z.warn:
        if 'посилання' not in w: print('! заготовка:', w)
    if '--check' in sys.argv:
        import pymupdf; q = tempfile.gettempdir() + '/lab7'; shutil.rmtree(q, ignore_errors=True); os.makedirs(q)
        for i, p in enumerate(pymupdf.open(os.path.join(LAB, NAME + '.pdf')), 1): p.get_pixmap(dpi=80).save(f'{q}/{i:03}.png')
