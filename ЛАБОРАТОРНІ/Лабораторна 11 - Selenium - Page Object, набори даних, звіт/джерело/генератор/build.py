# -*- coding: utf-8 -*-
"""python build.py            Word і PDF лабораторної роботи та заготовка звіту
   python build.py --figs     ще й перемалювати схеми

Розмітка та сама, що в лекціях (ЛЕКЦІЇ/_збірка/docgen.py), і ще чотири рядки:
@@file шлях                    повний текст файлу з теки «код»
@@lib шлях                     повний текст файлу з теки «приклад-бібліотека»
@@src шлях                     повний текст файлу з теки роботи (заготовки, проміжні стани)
@@without шлях Метод Метод     файл із теки «код» без названих методів: їх додають у пізнішому кроці
PDF робить Microsoft Word, а де його немає, LibreOffice."""
import sys, os, re, glob, json, subprocess
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(os.path.dirname(H)); CODE = os.path.join(LAB, 'код'); LIB = os.path.join(LAB, 'приклад-бібліотека')
sys.path.insert(0, os.path.join(LAB, '..', '..', 'ЛЕКЦІЇ', '_збірка'))
import docgen
from docgen import Doc, Pt, AL, el

class Lab(Doc):
    """Лекційне оформлення з назвою «Лабораторна робота N» і дрібнішим кодом."""
    def cover(s, subject):
        s.head = f'Лабораторна робота {s.n}. {s.title}'; s.d.core_properties.title = s.head
        s.d.sections[0].header.paragraphs[0].text = f'ТСПП · {s.head}'
        s.d.styles['Код'].font.size = Pt(8.5)
        f = s.mk('Назва файлу'); s.font(f, 10.5, True, color=docgen.NAVY); s.par(f, 8, 3, 0, 0, AL.LEFT, True)
        super().cover(subject)
    def toc(s):
        """Зміст із готовими рядками: PDF від LibreOffice його не рахує, а у Word усе оновить F9."""
        super().toc(); rows = getattr(s, 'pages', None)
        if not rows: return
        p = s.d.paragraphs[-1]; R = p.runs; R[3]._r.getparent().remove(R[3]._r); end = R[4]._r
        for k, (level, text, page) in enumerate(rows):
            if k: p = s.d.add_paragraph()
            p.style = f'TOC {level}'; p.add_run(f'{text}\t{page}')
        p._p.append(end)
    def loosen(s):
        """Довгий код може перейти на іншу сторінку; разом тримаємо лише по три рядки з країв."""
        P = s.d.paragraphs; i = 0
        for p in P:
            if p.style.name.startswith('Блок '): p.alignment = AL.LEFT
        while i < len(P):
            j = i
            while j < len(P) and P[j].style.name == 'Код': j += 1
            if j - i > 22:
                for q in range(i + 3, j - 3): P[q].paragraph_format.keep_with_next = False
            i = max(j, i + 1)
    def runs(s, p, t):
        if t.startswith('§файл '): p.style = 'Назва файлу'; t = t[6:]
        return super().runs(p, t)

def fence(text): return '```\n' + text.rstrip('\n') + '\n```'

def without(m):
    """Члени класу відокремлено порожнім рядком: викидаємо ті, що починаються з названого імені."""
    path, *names = m[1].split(); text = open(os.path.join(CODE, path), encoding='utf-8-sig').read()
    parts = text.rstrip('\n').split('\n\n'); keep = [p for p in parts if not any(re.search(rf'\b{n}\(', p.split('{')[0].split('=>')[0]) for n in names)]
    assert len(parts) - len(keep) == len(names), (path, names)
    return f'§файл Файл `{path}`\n' + fence('\n\n'.join(keep))

def expand(src):
    def show(root):
        return lambda m: f'§файл Файл `{m[1]}`\n' + fence(open(os.path.join(root, m[1]), encoding='utf-8-sig').read())
    src = re.sub(r'(?m)^@@file (\S+)$', show(CODE), src); src = re.sub(r'(?m)^@@lib (\S+)$', show(LIB), src)
    src = re.sub(r'(?m)^@@without (.+)$', without, src)
    src = re.sub(r'(?m)^@@src (\S+)$', lambda m: fence(open(os.path.join(LAB, m[1]), encoding='utf-8-sig').read()), src)
    return src.replace('```ps\n', '```\n')

def to_pdf(docx, pdf):
    """Повертає номери сторінок для змісту, якщо PDF робив LibreOffice."""
    try: import win32com.client
    except ImportError:
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', os.path.dirname(pdf), docx], check=True, capture_output=True); return
    app = win32com.client.DispatchEx('Word.Application'); app.Visible = False; app.DisplayAlerts = 0
    try:
        d = app.Documents.Open(docx); d.Fields.Update()
        for t in d.TablesOfContents: t.Update()
        d.Save(); d.ExportAsFixedFormat(pdf, 17, CreateBookmarks=1); d.Close(False)
    finally: app.Quit()

if __name__ == '__main__':
    if '--figs' in sys.argv: subprocess.run([sys.executable, os.path.join(LAB, 'джерело', 'figs', 'figs.py')], check=True)
    meta = json.load(open(os.path.join(LAB, 'джерело', 'meta.json'), encoding='utf-8'))
    src = expand('\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(os.path.join(glob.escape(LAB), 'джерело', 'text', '*.md')))))
    out = os.path.join(LAB, 'Лабораторна 11 - ' + meta['file']); pages = None
    import pymupdf
    for step in range(4):
        x = Lab(11, meta['title'], meta['subject'], os.path.join(LAB, 'рисунки')); x.pages = pages; x.build(src); x.loosen(); x.save(out + '.docx')
        to_pdf(out + '.docx', out + '.pdf'); d = pymupdf.open(out + '.pdf')
        found = [(l, t.strip(), p) for l, t, p in d.get_toc() if l < 3]
        if os.name == 'nt' or found == pages: break   # Word рахує зміст сам; без Word повторюємо, доки сторінки не усталяться
        pages = found
    for w in x.warn: print('!', w)
    print('сторінок', len(d), '| рисунків', x.cnt['рис'], '| таблиць', x.cnt['табл'], '| проходів', step + 1)
    zv = Lab(11, 'Звіт', meta['title'], os.path.join(LAB, 'рисунки'))
    zv.build(open(os.path.join(LAB, 'джерело', 'zvit.md'), encoding='utf-8').read()); os.makedirs(os.path.join(LAB, 'заготовки'), exist_ok=True)
    zv.save(os.path.join(LAB, 'заготовки', 'Звіт ЛР 11 - заготовка.docx'))
