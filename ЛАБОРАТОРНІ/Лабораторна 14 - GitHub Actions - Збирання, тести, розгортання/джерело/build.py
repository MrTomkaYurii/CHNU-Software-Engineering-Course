# -*- coding: utf-8 -*-
"""python build.py [--figs]   збирає Word, PDF і бланк звіту лабораторної 14.

--figs  перемальовує схеми, місця для знімків і знімки термінала
Сеанси термінала записують сеанси/run_*.py (Linux, Docker, kind, PowerShell). Журнали завдань (log_*.txt) знято в act,
програмі, яка виконує ті самі файли workflow на своєму комп'ютері: сеанси/logs.py.
Розмітка лекційна (ЛЕКЦІЇ/_збірка/docgen.py) і ще два записи:
@@file шлях               повний текст файлу з теки «код»
@@job шлях завдання       одне завдання з файлу workflow (для tests ще й початок файлу)
```сеанс  НАЗВА  ```      справжній вивід із сеанси/НАЗВА.txt; «НАЗВА 1-9» це рядки, «НАЗВА @текст 5» від рядка з текстом, п'ять рядків.
Щоб вставити справжні знімки, замініть рисунки/znimokN.png і приберіть «Місце для знімка N:» з підписів.
PDF робить Microsoft Word, а де його немає, LibreOffice."""
import sys, os, re, glob, json, shutil, subprocess, tempfile
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.realpath(__file__)); LAB = os.path.dirname(D); CODE = os.path.join(LAB, 'код')
sys.path.insert(0, os.path.join(LAB, '..', '..', 'ЛЕКЦІЇ', '_збірка'))
import docgen as G
G.BOX['перевірка'] = ('Перевірте себе', '2E7D4F', 'E9F5EE')
NAME = 'Лабораторна 14 - GitHub Actions'

class Lab(G.Doc):
    HEAD = 'Лабораторна робота 14. GitHub Actions: збирання, тести, розгортання'; SUB = 'Блок Г. Випуск і супровід. Лекція 16'; pages = None
    def cover(s, subject):
        s.head = s.HEAD; s.d.core_properties.title = s.head; s.d.sections[0].header.paragraphs[0].text = 'ТСПП · ' + s.head
        s.d.styles['Код'].font.size = G.Pt(8.5)
        f = s.mk('Назва файлу'); s.font(f, 10.5, True, color=G.NAVY); s.par(f, 8, 3, 0, 0, G.AL.LEFT, True)
        super().cover(subject)
    def runs(s, p, t):
        if t.startswith('§файл '): p.style = 'Назва файлу'; t = t[6:]
        return super().runs(p, t)
    def build(s, src):
        """довгий код може перейти на іншу сторінку, але з кожного краю лишається по чотири рядки; сеанс рветься перед командою"""
        super().build(src); P = list(s.d.paragraphs); code = lambda p: p.style.name == 'Код'; i = 0
        for p in P:
            if p.style.name.startswith('Блок '): p.alignment = G.AL.LEFT
        while i < len(P):
            if not code(P[i]):
                if P[i].style.name == 'Рисунок' and i and P[i - 1].style.name == 'List Number': P[i - 1].paragraph_format.keep_with_next = True
                i += 1; continue
            if i and not P[i - 1].style.name.startswith('Блок'): P[i - 1].paragraph_format.keep_with_next = True
            j = i
            while j < len(P) and code(P[j]): j += 1
            ses = any(P[k].text.startswith('PS>') for k in range(i, j))
            for k in range(i + 4, j - 3):
                if not ses or P[k].text.startswith('PS>'): P[k - 1].paragraph_format.keep_with_next = False
            i = j
    def toc(s):
        """зміст із готовими номерами сторінок: LibreOffice його не рахує, а у Word усе оновить F9"""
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

def tidy(l):
    """у сеансі стискаємо проміжок перед часом справа й скорочуємо 64-значні ідентифікатори; решту не чіпаємо"""
    l = re.sub(r' {4,}(\d+\.\d+s)$', r'  \1', l); l = re.sub(r'^ {40,}i Info.*$', '', l)
    return re.sub(r'\b([0-9a-f]{12})[0-9a-f]{52}\b', r'\1…', l)

def unwrap(L):
    """екран мав 128 знаків: рядок рівно такої довжини продовжується в наступному"""
    out = []; full = False
    for l in L:
        if full: out[-1] += l
        else: out.append(l)
        full = len(l) == 128
    return out

def expand(src):
    def ses(m):
        nm, _, rg = m[1].strip().partition(' '); L = [x.replace('/tmp/try14/', '') for x in unwrap(open(f'{D}/сеанси/{nm}.txt', encoding='utf-8').read().rstrip('\n').split('\n'))]
        if rg.startswith('@'):
            q = re.fullmatch(r'@(.*?)(?: (\d+))?', rg); i = next(k for k, l in enumerate(L) if l.startswith('PS> ' + q[1])); L = L[i:i + int(q[2])] if q[2] else L[i:]
        elif rg: a, _, b = rg.partition('-'); L = L[int(a) - 1:int(b) if b else None]
        out = [tidy(x) for x in L]; out = [x for x, y in zip(out, L) if x or not y]
        return '```\n' + '\n'.join(x or ' ' for x in out) + '\n```'
    def file(m):
        p = os.path.normpath(os.path.join(CODE, m[1])); shown = os.path.relpath(p, LAB) if m[1].startswith('..') else m[1]
        return f'§файл Файл `{shown}`\n' + '```\n' + open(p, encoding='utf-8-sig').read().rstrip('\n') + '\n```'
    def job(m):
        L_ = open(os.path.join(CODE, m[1]), encoding='utf-8').read().split('\n'); a = L_.index(f'  {m[2]}:'); b = next((k for k in range(a + 1, len(L_)) if re.match(r'  \S', L_[k])), len(L_))
        first = L_.index('jobs:') if m[2] == 'tests' else a          # перше завдання показуємо разом із початком файлу
        out = L_[:first + 1] + L_[a:b] if m[2] == 'tests' else L_[a:b]
        return f'§файл Файл `{m[1]}`' + (', початок' if m[2] == 'tests' else f', завдання `{m[2]}`') + '\n```\n' + '\n'.join(out).rstrip('\n') + '\n```'
    src = re.sub(r'(?m)^@@job (\S+) (\S+)$', job, src)
    src = re.sub(r'```сеанс\n(.*?)\n```', ses, src); src = re.sub(r'(?m)^@@file (\S+)$', file, src)
    return src.replace('```ps\n', '```\n')

def pdf(docx, out):
    try: import win32com.client
    except ImportError:
        t = tempfile.mkdtemp()
        subprocess.run(['soffice', '--headless', f'-env:UserInstallation=file://{t}/p', '--convert-to', 'pdf:writer_pdf_Export:{"ExportBookmarks":{"type":"boolean","value":"true"},"UseTaggedPDF":{"type":"boolean","value":"true"}}', '--outdir', t, docx], check=True, capture_output=True)
        shutil.copyfile(glob.glob(glob.escape(t) + '/*.pdf')[0], out); shutil.rmtree(t); return
    app = win32com.client.DispatchEx('Word.Application'); app.Visible = False; app.DisplayAlerts = 0
    try:
        d = app.Documents.Open(docx); d.Fields.Update()
        for t in d.TablesOfContents: t.Update()
        d.Save(); d.ExportAsFixedFormat(out, 17, CreateBookmarks=1); d.Close(False)
    finally: app.Quit()

def make(src, out, cls=Lab, topdf=True):
    import pymupdf
    pages = None
    for _ in range(4 if '\\toc' in src else 1):
        x = cls(14, cls.HEAD, cls.SUB, LAB + '/рисунки'); x.pages = pages; x.build(src); x.save(out + '.docx')
        if not topdf: return x, 0
        pdf(out + '.docx', out + '.pdf'); d = pymupdf.open(out + '.pdf'); new = [(l, t.strip(), p) for l, t, p in d.get_toc() if l <= 2]
        if new == pages or os.name == 'nt': break
        pages = new
    return x, d.page_count

if __name__ == '__main__':
    if '--figs' in sys.argv:
        for f in ('figs', 'screens'): subprocess.run([sys.executable, f'{D}/figs/{f}.py'], check=True, stderr=subprocess.DEVNULL)
    src = expand('\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(glob.escape(D) + '/text/0*.md'))))
    x, n = make(src, os.path.join(LAB, NAME))
    for w in x.warn: print('!', w)
    print('сторінок', n, '| рисунків', x.cnt['рис'], '| таблиць', x.cnt['табл'], '| знаків', len(src))
    class Zvit(Lab): HEAD = 'Звіт до лабораторної роботи 14'; SUB = 'GitHub Actions'
    z, _ = make(open(D + '/text/zvit.md', encoding='utf-8').read(), LAB + '/заготовки/Звіт ЛР 14 - заготовка', Zvit, False)
    for w in z.warn:
        if 'посилан' not in w: print('! звіт:', w)
