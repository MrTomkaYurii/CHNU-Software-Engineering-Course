"""Переклад написів у схемах із Wikimedia Commons і перетворення на PNG через Chrome без вікна."""
import os, re, subprocess, tempfile, pathlib
from PIL import Image, ImageChops
H = pathlib.Path(__file__).resolve().parent; O = H / 'оригінали'; R = H.parent.parent / 'рисунки'
CHROME = next(p for p in (r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe') if os.path.exists(p))
TR = {
    'decorator': {'Decorator pattern': 'Патерн Decorator', 'ConcreteComponent and Decorator extend Component': 'ConcreteComponent і Decorator успадковують Component', 'Decorator has a Component': 'Decorator містить Component', 'CocreteDecorator extends Decorator': 'ConcreteDecorator успадковує Decorator'},
    'composite': {'Composite pattern': 'Патерн Composite', 'Leaf and Composite extend Component': 'Leaf і Composite успадковують Component', 'Composite has no or plural Components. The role of Composite is "parent" and the other is "child".': 'Composite містить будь-яку кількість Component: він «батько», вони «діти»', '>parent<': '>батько<', '>child<': '>діти<'},
    'proxy': {'delegate': 'передає далі'}, 'abstract': {'«instantiate»': '«створює»', '«import»': '«знає»'}, 'state': {}, 'observer': {}}
SIZE = {'decorator': (960, 760), 'composite': (960, 620), 'observer': (854, 353), 'abstract': (677, 448), 'proxy': (439, 245), 'state': (475, 175)}
tmp = pathlib.Path(tempfile.mkdtemp())
for n, words in TR.items():
    t = (O / f'{n}.svg').read_text(encoding='utf-8')
    for a, b in words.items(): assert a in t, (n, a); t = t.replace(a, b)
    (tmp / f'{n}.svg').write_text(t, encoding='utf-8'); w, h = SIZE[n]
    (tmp / f'{n}.html').write_text(f'<body style="margin:0;background:#fff"><img src="{n}.svg" style="width:{w}px;height:{h}px">', encoding='utf-8')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={tmp / "p"}', '--hide-scrollbars', f'--window-size={w},{h}', f'--force-device-scale-factor={max(2, round(1900 / w))}', f'--screenshot={tmp / n}.png', (tmp / f'{n}.html').as_uri()], capture_output=True, timeout=60)
    im = Image.open(tmp / f'{n}.png').convert('RGB'); b = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).getbbox()
    im.crop((max(b[0] - 20, 0), max(b[1] - 20, 0), min(b[2] + 20, im.width), min(b[3] + 20, im.height))).save(R / f'web_{n}.png')
Image.open(O / 'adapter.jpg').convert('RGB').resize((1920, 720), Image.LANCZOS).save(R / 'web_adapter.png')
