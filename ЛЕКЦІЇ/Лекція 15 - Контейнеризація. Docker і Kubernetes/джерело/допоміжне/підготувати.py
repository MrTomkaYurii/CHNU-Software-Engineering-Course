"""Схеми з документації Kubernetes (CC BY 4.0) і Docker (Apache 2.0): перетворення на PNG і переклад написів.
Написи в оригіналах є контурами, тож переклад накладаємо зверху: частки ширини й висоти, текст, колір, розмір."""
import os, re, subprocess, tempfile, pathlib, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont, ImageChops
H = pathlib.Path(__file__).resolve().parent; O = H / 'оригінали'; R = H.parent.parent / 'рисунки'; T = pathlib.Path(tempfile.mkdtemp())
CHROME = next(p for p in (r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe') if os.path.exists(p))
B, W, G = '#111111', '#FFFFFF', '#555555'
XML = {'k8s-arch': {'>CLUSTER<': '>КЛАСТЕР<', '>CONTROL PLANE<': '>КЕРУВАЛЬНИЙ ВУЗОЛ<', '>Node 1<': '>Вузол\u00a01<', '>Node 2<': '>Вузол\u00a02<', '>CLOUD PROVIDER API<': '>API ХМАРИ<'}}
P = {
    'k8s-evolution': [
        (.01, .87, .25, .985, 'Фізичний сервер', B, 1), (.32, .87, .56, .985, 'Віртуальні машини', B, 1), (.70, .87, .935, .985, 'Контейнери', B, 1),
        (.045, .725, .225, .82, 'Обладнання', W, .9), (.045, .585, .225, .68, 'Операційна система', W, .85),
        (.305, .725, .57, .82, 'Обладнання', W, .9), (.305, .585, .57, .68, 'Операційна система', W, .9), (.305, .44, .57, .54, 'Гіпервізор', W, .9),
        (.67, .725, .97, .82, 'Обладнання', W, .9), (.67, .585, .97, .68, 'Операційна система', W, .9), (.67, .44, .97, .54, 'Середовище виконання', W, .9)],
    'k8s-pod': [(.09, .06, .40, .185, 'Джерело\nданих', G, .75), (.55, .08, .87, .155, 'Клієнти', G, .8), (.275, .455, .445, .56, 'Качає\nфайли', W, .85), (.645, .455, .825, .56, 'Веб-\nсервер', W, .85), (.37, .755, .60, .83, 'Том', W, .7)],
    'services-iptables-overview': [(.29, .475, .59, .615, 'IP-адреса\nсервісу', B, .7), (.18, .265, .5, .33, 'Pod клієнта', B, .6), (.735, .665, .845, .73, 'Вузол', B, .8), (.59, .03, .8, .085, 'API-сервер', B, .8)],
    'gateway-request-flow': [(.03, .42, .1, .7, 'клієнт', B, .6), (.127, .34, .213, .52, 'запит', B, .8), (.127, .57, .213, .78, 'HTTP', B, .65), (.575, .43, .69, .72, 'правило', B, .6)],
}
WEBP = {
    'container-layers': [(.19, .06, .62, .145, 'Тонкий шар для запису', B, .8), (.77, .08, 1, .16, 'Шар\nконтейнера', B, .8), (.86, .46, 1, .625, 'Шари\nобразу\n(лише\nчитання)', B, .85), (.2, .85, .72, .96, 'Контейнер на основі образу ubuntu:15.04', B, .8)],
    'sharing-layers': [(x, .055, x + .17, .115, 'шар запису', B, .8) for x in (.035, .282, .535, .785)],
}

def font(size): return ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', size)
def patch(im, items):
    d = ImageDraw.Draw(im); w, h = im.size
    for x0, y0, x1, y1, text, color, k in items:
        x0, x1, y0, y1 = x0 * w, x1 * w, y0 * h, y1 * h
        d.rectangle((x0, y0, x1, y1), fill=im.getpixel((int(x0) + 1, int(y0) + 1)))
        size = 200
        while True:
            b = d.multiline_textbbox((0, 0), text, font=font(size), align='center', spacing=size * .15)
            if b[2] - b[0] <= (x1 - x0) * .97 * k ** .3 and b[3] - b[1] <= (y1 - y0) * .95 * k: break
            size -= 1
        d.multiline_text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=font(size), fill=color, anchor='mm', align='center', spacing=size * .15)
    return im

def render(n):
    t = (O / f'{n}.svg').read_text(encoding='utf-8')
    for a, b in XML.get(n, {}).items(): assert a in t, (n, a); t = t.replace(a, b)
    vb = [float(x) for x in re.search(r'viewBox="([^"]*)"', t)[1].split()]; k = 1000 / vb[2]; w, h = 1000, round(vb[3] * k)
    (T / f'{n}.svg').write_text(t, encoding='utf-8')
    (T / f'{n}.html').write_text(f'<body style="margin:0;background:#fff"><img src="{n}.svg" style="width:{w}px;height:{h}px">', encoding='utf-8')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={T / ("p" + n)}', '--hide-scrollbars', f'--window-size={w},{h}', '--force-device-scale-factor=2', f'--screenshot={T / n}.png', (T / f'{n}.html').as_uri()], capture_output=True, timeout=90)
    return n, patch(Image.open(T / f'{n}.png').convert('RGB'), P.get(n, []))

roll = [f'module_06_rollingupdates{i}' for i in (1, 2, 3, 4)]
with cf.ThreadPoolExecutor(3) as pool: done = dict(pool.map(render, ['k8s-evolution', 'k8s-arch', 'k8s-pod', 'module_04_labels', 'services-iptables-overview', 'gateway-request-flow'] + roll))
for n in done:
    if n not in roll: done[n].save(R / f'web_{n}.png')
frames = [done[n].resize((950, round(950 * done[n].height / done[n].width)), Image.LANCZOS) for n in roll]
h = max(f.height for f in frames); sheet = Image.new('RGB', (1940, 2 * h + 60), 'white'); d = ImageDraw.Draw(sheet)
for i, f in enumerate(frames): x, y = i % 2 * 980, i // 2 * (h + 40); sheet.paste(f, (x, y)); d.text((x + 20, y + 10), str(i + 1), font=font(64), fill='#1F3A5F')
sheet.save(R / 'web_rolling.png')
for n, items in WEBP.items():
    im = Image.open(O / f'{n}.webp').convert('RGB'); patch(im.resize((im.width * 2, im.height * 2), Image.LANCZOS), items).save(R / f'web_{n}.png')
