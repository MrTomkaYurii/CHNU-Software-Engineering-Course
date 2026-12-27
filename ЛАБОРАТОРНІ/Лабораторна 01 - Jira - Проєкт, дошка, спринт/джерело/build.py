# -*- coding: utf-8 -*-
"""python build.py           Word + PDF лабораторної (LibreOffice, працює і в Linux)
   python build.py --check   ще й сторінки у PNG (тека _перегляд, у сховище не йде)

Вигляд сторінок спільний із лекціями: ЛЕКЦІЇ/_збірка/docgen.py. Текст: text/*.md, знімки: ../рисунки."""
import sys, os, glob, json, re, subprocess, tempfile, shutil
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(H); ROOT = os.path.dirname(os.path.dirname(LAB))
sys.path.insert(0, os.path.join(ROOT, 'ЛЕКЦІЇ', '_збірка'))
from docgen import Doc, el, qn, OxmlElement

class Lab(Doc):
    def styles(s):
        s.head = f'Лабораторна робота {s.n}. {s.title}'; s.d.core_properties.title = s.head
        s.heads = []; s.tocp = None; super().styles()

    def toc(s):
        super().toc(); s.tocp = s.d.paragraphs[-1]

    def fill_toc(s, pages=None):
        """Готовий зміст із номерами сторінок, щоб він читався й без оновлення полів."""
        c = [0, 0]; s.heads = []
        for p in s.d.paragraphs:
            n = p.style.name; t = p.text.replace('\u00a0', ' ')
            if n == 'Heading 1': c = [c[0] + 1, 0]; s.heads.append((1, f'{c[0]}. {t}'))
            elif n == 'Heading 2': c[1] += 1; s.heads.append((2, f'{c[0]}.{c[1]} {t}'))
            elif n == 'Заголовок без номера' and s.heads: s.heads.append((1, t))
        for q in getattr(s, 'tocps', []): q._p.getparent().remove(q._p)
        s.tocps = []; a = s.tocp; a.clear()
        for i, (lv, t) in enumerate(s.heads):
            q = a.insert_paragraph_before(style=f'TOC {lv}'); s.tocps.append(q)
            if i == 0:
                for k in ('begin', None, 'separate'):
                    r = q.add_run()
                    if k: r._r.append(el('w:fldChar', fldCharType=k))
                    else:
                        x = OxmlElement('w:instrText'); x.set(qn('xml:space'), 'preserve'); x.text = ' TOC \\o "1-2" \\h \\z \\u '; r._r.append(x)
            q.add_run(f'{t}\t{(pages or {}).get(i, 0)}')
        s.tocps[-1].add_run()._r.append(el('w:fldChar', fldCharType='end'))

def pdf(src, outdir):
    prof = tempfile.mkdtemp()
    subprocess.run(['soffice', f'-env:UserInstallation=file://{prof}', '--headless', '--convert-to', 'pdf', '--outdir', outdir, src], check=True, capture_output=True)
    shutil.rmtree(prof, ignore_errors=True)
    return os.path.join(outdir, os.path.splitext(os.path.basename(src))[0] + '.pdf')

if __name__ == '__main__':
    import pymupdf
    meta = json.load(open(f'{H}/meta.json', encoding='utf-8'))
    src = '\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(f'{H}/text/*.md')))
    x = Lab(1, meta['title'], meta['subject'], f'{LAB}/рисунки'); x.build(src)
    out = os.path.join(LAB, f"Лабораторна 01 - {meta['file']}.docx")
    norm = lambda t: re.sub(r'\W+', '', t.replace('\u00ad', '')).lower()
    pages = None
    for _ in range(3):
        x.fill_toc(pages); x.save(out); res = pdf(out, tempfile.gettempdir()); d = pymupdf.open(res)
        body = [norm(p.get_text()) for p in d]; new = {}; at = 1 if len(d) > 1 else 0
        at = next((i for i, p in enumerate(d) if x.heads and '\n' in p.get_text() and i > 0), 0)
        for i, (lv, t) in enumerate(x.heads):
            k = norm(t)
            for j in range(at, len(d)):
                if k in body[j]: new[i] = j + 1; at = j; break
            else: x.warn.append('зміст: не знайдено ' + t)
        if new == pages: break
        pages = new
    shutil.copyfile(res, out[:-5] + '.pdf')
    for w in sorted(set(x.warn)): print('!', w)
    print('сторінок', len(d), '| рисунків', x.cnt['рис'], '| таблиць', x.cnt['табл'], '| знаків', len(src))
    if '--check' in sys.argv:
        q = f'{H}/_перегляд'; shutil.rmtree(q, ignore_errors=True); os.makedirs(q)
        for i, p in enumerate(d, 1): p.get_pixmap(dpi=70).save(f'{q}/{i:03}.png')
