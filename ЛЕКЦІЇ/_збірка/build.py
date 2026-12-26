# -*- coding: utf-8 -*-
"""python build.py 01            Word + PDF
   python build.py 01 --figs     ще й перемалювати рисунки
   python build.py 01 --check    ще й сторінки у PNG для перегляду (тека _перегляд)

Копія в «Лекція NN/джерело/генератор» збирає лише свою лекцію: зібрати.cmd [--figs] [--check]

Тека лекції «Лекція NN - Назва»: готові .docx і .pdf, рисунки/ (PNG), джерело/ (text/*.md, figs/, meta.json)."""
import sys, os, shutil, tempfile, glob, subprocess, json, re, time
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
TOOLS = os.path.expanduser('~/.tspp-tools')

def puml(d, out):
    fs = glob.glob(f'{d}/figs/*.puml')
    if not fs: return
    java = glob.glob(TOOLS + '/jre/*/bin/java.exe')[0]; dot = glob.glob(TOOLS + '/gv*/*/bin/dot.exe')[0]
    r = subprocess.run([java, '-Dfile.encoding=UTF-8', '-jar', TOOLS + '/plantuml.jar', '-charset', 'UTF-8', '-graphvizdot', dot, '-tpng', '-o', out, *fs], capture_output=True, text=True)
    if r.returncode: print('PlantUML:', r.stdout, r.stderr); sys.exit(1)

def pdf(src, dst):
    import win32com.client as w
    app = w.DispatchEx('Word.Application'); app.Visible = False; app.DisplayAlerts = 0
    try:
        d = app.Documents.Open(src, ReadOnly=False)
        d.Fields.Update()
        for t in d.TablesOfContents:
            t.Update(); q = t.Range.ParagraphFormat; q.SpaceBeforeAuto = q.SpaceAfterAuto = 0; q.SpaceBefore = 0; q.SpaceAfter = 2; q.LineSpacingRule = 0
        d.Repaginate(); n = d.ComputeStatistics(2); d.Save()
        d.ExportAsFixedFormat(dst, 17, OpenAfterExport=False, OptimizeFor=0, CreateBookmarks=1, DocStructureTags=True)
        d.Close(False); return n
    finally: app.Quit()

if __name__ == '__main__':
    own = os.path.basename(H) == 'генератор'   # копія всередині теки лекції
    L = os.path.dirname(os.path.dirname(H)) if own else (glob.glob(f'{os.path.dirname(H)}/Лекція {sys.argv[1]} - */') or sys.exit('немає теки лекції'))[0].rstrip('/\\')
    n = os.path.basename(L).split()[1]; d = L + '/джерело'; img = L + '/рисунки'; os.makedirs(img, exist_ok=True); meta = json.load(open(f'{d}/meta.json', encoding='utf-8'))
    if not own and os.path.isdir(d + '/генератор'):   # оновити копію генератора в теці лекції
        for f in ('build.py', 'docgen.py', 'figlib.py', 'umllib.py'): shutil.copyfile(f'{H}/{f}', f'{d}/генератор/{f}')
    if '--figs' in sys.argv:
        puml(d, img); subprocess.run([sys.executable, f'{d}/figs/figs.py'], check=True)
    from docgen import Doc
    src = '\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(f'{d}/text/*.md')))
    x = Doc(int(n), meta['title'], meta['subject'], img); x.build(src)
    out = os.path.join(L, f"Лекція {n} - {meta['file']}"); x.save(out + '.docx')
    for w in x.warn: print('!', w)
    tmp = os.path.join(tempfile.gettempdir(), f'tspp_{n}.pdf'); pages = pdf(os.path.abspath(out + '.docx'), tmp)
    try: shutil.copyfile(tmp, out + '.pdf')
    except PermissionError: print('! PDF відкрито в іншій програмі, нова версія лежить тут:', tmp)
    print('сторінок', pages, '| рисунків', x.cnt['рис'], '| таблиць', x.cnt['табл'], '| знаків', len(src))
    if '--check' in sys.argv:
        import pymupdf; q = f'{H}/_перегляд'; os.makedirs(q, exist_ok=True)
        for f in glob.glob(q + '/*.png'): os.remove(f)
        for i, p in enumerate(pymupdf.open(tmp), 1): p.get_pixmap(dpi=70).save(f'{q}/{i:03}.png')
