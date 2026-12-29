# -*- coding: utf-8 -*-
"""Збирає презентацію: PPTX, PDF і план слайдів за один запуск.

    python build.py 01            # PPTX + PDF + план
    python build.py 01 --no-pdf   # лише PPTX і план (швидка перевірка)
    python build.py 01 --part r5  # лише один розділ, у теку _перевірка (для чернеток)
    python build.py 01 --png      # ще й картинка кожного слайда в теці _перевірка

На Windows PDF робить Microsoft PowerPoint, на Linux і macOS - LibreOffice.
"""
import argparse, glob, importlib.util, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import deckkit

def to_pdf(src, dst):
    if sys.platform == 'win32':
        import win32com.client
        app = win32com.client.DispatchEx('PowerPoint.Application')
        try:
            p = app.Presentations.Open(src, ReadOnly=True, Untitled=False, WithWindow=False); p.SaveAs(dst, 32); p.Close()
        finally: app.Quit()
        return
    exe = shutil.which('soffice') or '/Applications/LibreOffice.app/Contents/MacOS/soffice'
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(src, os.path.join(t, 'deck.pptx'))
        os.makedirs(os.path.join(t, 'prof', 'user'))   # українська локаль: десяткова кома на діаграмах
        open(os.path.join(t, 'prof', 'user', 'registrymodifications.xcu'), 'w').write('<?xml version="1.0" encoding="UTF-8"?><oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><item oor:path="/org.openoffice.Setup/L10N"><prop oor:name="ooSetupSystemLocale" oor:op="fuse"><value>uk-UA</value></prop></item></oor:items>')
        r = subprocess.run([exe, '-env:UserInstallation=file://' + t + '/prof', '--headless', '--convert-to', 'pdf', '--outdir', t, os.path.join(t, 'deck.pptx')], capture_output=True, text=True, timeout=900)
        if not os.path.exists(os.path.join(t, 'deck.pdf')): raise SystemExit('LibreOffice не створив PDF: ' + r.stderr[-500:])
        shutil.copy(os.path.join(t, 'deck.pdf'), dst)

def write_plan(deck, path):
    o = [f'# План презентації. {deck.meta["title"]}', '', 'Файл створює `build.py` зі `джерело/slides.py`, тому план завжди збігається з презентацією.', '',
         f'Слайдів: {len(deck.slides)}. Номери джерел відповідають списку літератури на останніх слайдах.', '']
    sec = None
    for i in deck.slides:
        if i['section'] != sec: sec = i['section']; o += [f'## {sec}', '']
        o += [f'### {i["n"]}. {i["title"]}', '']
        for k, n in (('idea', 'Думка слайда'), ('vis', 'Схема або рисунок'), ('src', 'Джерела')):
            if i[k]: o.append(f'- **{n}:** {i[k]}')
        t = deck.texts.get(i['n'])
        if t: o.append(f'- **На слайді:** {t}')
        o += [f'- **Озвучити:** {" ".join(i["notes"].split())}', '']
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(o))

def slide_texts(prs):
    out = {}
    for n, s in enumerate(prs.slides, 1):
        r = []
        for sh in s.shapes:
            if sh.is_placeholder or sh.name in ('Розділ', 'Джерела'): continue
            if sh.has_text_frame and len(sh.text_frame.text) > 60: r.append(' '.join(sh.text_frame.text.split()))
            elif getattr(sh, 'has_table', False) and sh.has_table: r.append('таблиця «' + ' | '.join(c.text for c in sh.table.rows[0].cells) + f'», рядків: {len(sh.table.rows) - 1}')
        out[n] = ' / '.join(r)
    return out

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('num'); a.add_argument('--no-pdf', action='store_true'); a.add_argument('--png', action='store_true'); a.add_argument('--part', help='лише розділи, назва файлу яких починається так'); a = a.parse_args()
    root = glob.glob(os.path.join(os.path.dirname(HERE), f'Презентація {a.num} - *'))
    if not root: raise SystemExit(f'Немає теки «Презентація {a.num} - …»')
    root = root[0]; meta = json.load(open(os.path.join(root, 'джерело', 'meta.json'), encoding='utf-8'))
    sys.path.insert(0, os.path.join(root, 'джерело'))
    deck = deckkit.Deck(meta, root)
    import slides
    if a.part:
        slides.PARTS = [p for p in slides.PARTS if p.startswith(tuple(a.part.split(',')))]; os.makedirs(os.path.join(HERE, '_перевірка'), exist_ok=True)
    slides.build(deck)
    name = os.path.join(root, meta['file']) if not a.part else os.path.join(HERE, '_перевірка', f'{a.num}_{a.part}'); deck.save(name + '.pptx'); deck.texts = slide_texts(deck.prs)
    if not a.part: write_plan(deck, os.path.join(root, 'План слайдів.md'))
    print(f'{len(deck.slides)} слайдів -> {os.path.basename(name)}.pptx')
    for w in deckkit.WARN: print('  !', w)
    if not a.no_pdf: to_pdf(os.path.abspath(name + '.pptx'), os.path.abspath(name + '.pdf')); print('PDF готовий')
    if a.png:
        import fitz
        d = os.path.join(HERE, '_перевірка', a.num); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        for i, p in enumerate(fitz.open(name + '.pdf'), 1): p.get_pixmap(dpi=100).save(os.path.join(d, f'{i:03d}.png'))
        print('Картинки:', d)
if __name__ == '__main__': main()
