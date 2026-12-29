"""Схеми з відкритих джерел: перетворення на PNG і переклад написів (накладаємо поверх: частки ширини й висоти, текст, колір, розмір).
GitHub Docs (CC BY 4.0), Argo Rollouts і Argo CD (Apache 2.0), SLSA (Community Specification License 1.0), Вікісховище (CC BY-SA 4.0); знімки власні."""
import os, re, subprocess, tempfile, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageChops
H = pathlib.Path(__file__).resolve().parent; O = H / 'оригінали'; R = H.parent.parent / 'рисунки'; T = pathlib.Path(tempfile.mkdtemp())
CHROME = os.environ.get('CHROME') or next(p for p in (r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe') if os.path.exists(p))
B, W, G, D, N = '#111111', '#FFFFFF', '#555555', '#1F4B47', '#0F2741'
def font(size, bold): return ImageFont.truetype(r'C:\Windows\Fonts\arial%s.ttf' % ('bd' if bold else ''), max(6, int(size)))
def patch(im, items, bold=True):
    d = ImageDraw.Draw(im); w, h = im.size
    for x0, y0, x1, y1, text, color, k, *al in items:
        x0, x1, y0, y1 = x0 * w, x1 * w, y0 * h, y1 * h; fill = al[1] if len(al) > 1 else im.getpixel((int(x0) + 1, int(y0) + 1)); al = al[0] if al else 'm'
        d.rectangle((x0, y0, x1, y1), fill=fill)
        size = 200
        while size > 6:
            b = d.multiline_textbbox((0, 0), text, font=font(size, bold), align='center', spacing=size * .15)
            if b[2] - b[0] <= (x1 - x0) * .97 and b[3] - b[1] <= (y1 - y0) * k: break
            size -= 1
        if al == 'l': d.multiline_text((x0, (y0 + y1) / 2), text, font=font(size, bold), fill=color, anchor='lm', spacing=size * .15)
        else: d.multiline_text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=font(size, bold), fill=color, anchor='mm', align='center', spacing=size * .15)
    return im
def flat(p):
    im = Image.open(p).convert('RGBA'); b = Image.new('RGBA', im.size, 'white'); b.alpha_composite(im); return b.convert('RGB')
def svg(name, w, h, k, text=None):
    s = text or (O / f'{name}.svg').read_text(encoding='utf-8'); s = s[s.index('<svg'):]
    (T / f'{name}.html').write_text(f'<meta charset="utf-8"><style>*{{margin:0}}svg{{width:{w}px;height:{h}px;display:block}}</style>{s}', encoding='utf-8')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={T / "p"}', f'--force-device-scale-factor={k}', f'--window-size={w},{h}', f'--screenshot={T / name}.png', (T / f'{name}.html').as_uri()], capture_output=True, timeout=60)
    return flat(T / f'{name}.png')
def trim(im, pad=16):
    b = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).getbbox()
    return im.crop((max(0, b[0] - pad), max(0, b[1] - pad), min(im.width, b[2] + pad), min(im.height, b[3] + pad)))

# Послідовність Continuous Delivery
s = (O / 'cd_proc.svg').read_text(encoding='utf-8')
for a, b in {'Delivery team': 'Команда', 'Version control': 'Сховище коду', 'Build &amp; unit': 'Збірка й', 'Automated': 'Автоматичні', 'acceptance tests': 'приймальні тести', 'User acceptance': 'Приймання', 'tests': 'тести', 'Release': 'Випуск', 'Check in': 'Зміна', 'Trigger': 'Запуск', 'Feedback': 'Результат', 'Approval': 'Дозвіл'}.items(): s = s.replace(f'>{a}<', f'>{b}<')
s = re.sub(r'(id="tspan4498"[^>]*>)тести<', r'\1людьми<', s); s = re.sub(r'>\s*Build & unit\s*<', '>Збірка й<', s)
svg('cd_proc', 780, 559, 2.4, s).save(R / 'web_cd.png')

# Загрози ланцюга постачання
im = svg('slsa', 784, 485, 2.6); w, h = 784, 485
def px(x0, y0, x1, y1, t, c, k, *al): return (x0 / w, y0 / h, x1 / w, y1 / h, t, c, k, *al)
K = 784 / 784
im = patch(im, [px(70, 9, 215, 25, 'ЗАГРОЗИ КОДУ', D, .8), px(390, 9, 512, 25, 'ЗАГРОЗИ ЗБІРКИ', D, .8), px(645, 9, 762, 25, 'ЗАГРОЗИ СПОЖИВАННЯ', D, .8), px(310, 351, 475, 366, 'ЗАГРОЗИ ЗАЛЕЖНОСТЕЙ', D, .8),
    px(12, 141, 98, 164, 'Автор', B, .75), px(176, 142, 252, 164, 'Код', B, .75), px(367, 143, 419, 164, 'Збірка', B, .75), px(518, 142, 622, 164, 'Розповсюдження', B, .75), px(686, 141, 774, 164, 'Споживач', B, .75), px(330, 272, 456, 294, 'Залежності', B, .75)])
im = patch(im, [px(57, 404, 268, 424, 'Сам автор', B, .75, 'l'), px(57, 431, 268, 451, 'Написання й рецензія', B, .75, 'l'), px(57, 458, 268, 478, 'Сховище коду', B, .75, 'l'), px(297, 404, 510, 424, 'Зовнішні параметри збірки', B, .75, 'l'), px(297, 431, 510, 451, 'Процес збірки', B, .75, 'l'),
    px(297, 458, 510, 478, 'Публікація артефакту', B, .75, 'l'), px(537, 404, 770, 424, 'Канал розповсюдження', B, .75, 'l'), px(537, 431, 770, 451, 'Вибір пакета', B, .75, 'l'), px(537, 458, 770, 478, 'Використання', B, .75, 'l')], False)
im.save(R / 'web_slsa.png')

# Модель GitHub Actions
im = flat(O / 'gh_overview-actions-simple.png'); im = im.crop((0, 0, 1420, 538)); w, h = 1420, 538
L = lambda x, y, t: px(x, y - 16, x + 90, y + 16, t, B, .72, 'l'); V = lambda x, y, t: px(x, y - 16, x + 165, y + 16, t, G, .52 if t == 'команда' else .68, 'l')
rows = [(228, 'дія'), (298, 'команда'), (368, 'команда'), (438, 'дія')]
it = [px(55, 58, 300, 104, 'Подія', W, .62, 'l'), px(565, 58, 850, 104, 'Виконавець 1', W, .62, 'l'), px(1058, 58, 1345, 104, 'Виконавець 2', W, .62, 'l'), px(570, 138, 790, 178, 'Завдання 1', B, .62, 'l'), px(1063, 138, 1290, 178, 'Завдання 2', B, .62, 'l')]
for i, (y, t) in enumerate(rows): it += [L(588, y, f'Крок {i + 1}:'), V(682, y, t)] + ([L(1081, y, f'Крок {i + 1}:'), V(1176, y, t)] if i < 3 else [])
patch(im, it).save(R / 'web_model.png')

# OIDC
im = flat(O / 'gh_oidc-architecture.png'); w, h = im.size; k = 1405 / 840; q = lambda x0, y0, x1, y1, t, c, s, fill: px(x0 * k, y0 * k, x1 * k, y1 * k, t, c, s, 'm', fill)
blue, pale = '#%02X%02X%02X' % im.getpixel((22, 440)), '#%02X%02X%02X' % im.getpixel((90, 330))
patch(im, [q(28, 20, 215, 58, 'Хмара', W, .6, blue), q(40, 85, 200, 122, 'Довіра OIDC', B, .55, pale), q(40, 152, 200, 190, 'Ресурси', B, .55, pale), q(40, 218, 200, 256, 'Ролі', B, .55, pale), q(394, 36, 598, 95, 'Токен JWT\nі назва ролі', B, .7, '#FFFFFF'), q(272, 138, 432, 174, 'Тимчасовий ключ', B, .7, '#FFFFFF'), q(640, 32, 832, 100, 'Завдання\nGitHub Actions', W, .6, blue), q(640, 122, 832, 190, 'GitHub\nвидає токени', B, .6, pale)]).save(R / 'web_oidc.png')

# Синьо-зелене й канарка поряд
def strategy(name, titles, parts):
    im = flat(O / f'{name}.png').resize((1800, 2328), Image.LANCZOS); f = 1800 / 418
    global w, h; w, h = im.size; q = lambda x0, y0, x1, y1, t, c, s, al='m': px(x0 * f, y0 * f, x1 * f, y1 * f, t, c, s, al)
    it = []
    for (yt, yl, yb, yu), t, apps in zip(((31.5, 75, 91, 122.5), (167, 210, 226, 257), (301, 342, 358, 392), (437.5, 481, 497, 528)), titles, parts):
        it += [q(39, yt - 6, 250, yt + 6, t, N, .85, 'l'), q(131, yl - 5.5, 175, yl + 5.5, 'Запити', N, .8), q(202, yb - 12, 233, yb + 12, 'Балан-\nсувач', N, .7), q(60, yu - 5, 95, yu + 5, 'Покупці', N, .85)]
        it += [q(325, y - 11, 375, y + 11, f'Версія\n{v}', W, .85) for y, v in apps]
    return patch(im, it)
a = strategy('blue-green-deployments', ('ПОЧАТОК', 'НОВУ ВЕРСІЮ РОЗГОРНУТО', 'ПЕРЕМИКАННЯ', 'КІНЕЦЬ'), (((92, 34),), ((189, 34), (233, 35)), ((327, 34), (370, 35)), ((500, 35),)))
b = strategy('canary-deployments', ('ПОЧАТОК', 'НОВА ВЕРСІЯ ДЛЯ 10 % ПОКУПЦІВ', 'НОВА ВЕРСІЯ ДЛЯ 33 % ПОКУПЦІВ', 'НОВА ВЕРСІЯ ДЛЯ ВСІХ'), (((92, 34),), ((192, 34), (235, 35)), ((329, 34), (373, 35)), ((490, 35),)))
S = Image.new('RGB', (3700, 2450), 'white'); S.paste(a, (0, 122)); S.paste(b, (1900, 122)); d = ImageDraw.Draw(S)
d.text((60, 60), 'Синьо-зелене', font=font(84, True), fill=N, anchor='lm'); d.text((1960, 60), 'Канаркове', font=font(84, True), fill=N, anchor='lm'); d.line((1850, 20, 1850, 2430), fill='#BBBBBB', width=5); S.save(R / 'web_strategii.png')

# Знімки запусків
flat(O / 'ci_ok.png').crop((30, 295, 2030, 1215)).save(R / 'zn_ok.png'); flat(O / 'ci_fail.png').crop((30, 295, 2030, 1560)).save(R / 'zn_fail.png')
print('web ok')
