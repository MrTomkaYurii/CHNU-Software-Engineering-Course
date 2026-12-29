"""Переклад двох схем із документації Selenium (Apache License 2.0) і обрізання власних знімків."""
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, 'оригінали'); Z = os.path.join(H, '..', '..', 'приклади', 'знімки'); R = os.path.join(H, '..', '..', 'рисунки')
def F(s, b=True): return ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf', s)
def put(d, box, text, size, fill, bg, b=True):
    d.rectangle(box, fill=bg); d.multiline_text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), text, font=F(size, b), fill=fill, anchor='mm', align='center', spacing=3)
im = Image.open(os.path.join(O, 'components.png')).convert('RGBA'); w = Image.new('RGBA', im.size, 'white'); w.alpha_composite(im); im = w.convert('RGB'); d = ImageDraw.Draw(im)
for box, t in (((85, 408, 180, 440), 'Клієнт'), ((340, 326, 452, 353), 'Router'), ((492, 100, 655, 142), 'Session Queue'), ((785, 60, 945, 90), 'Distributor'), ((970, 298, 1055, 323), 'Nodes'), ((500, 533, 645, 560), 'Session Map'), ((785, 533, 900, 560), 'Event Bus')):
    names = {'Router': 'Маршрутизатор', 'Session Queue': 'Черга сесій', 'Distributor': 'Розподільник', 'Nodes': 'Вузли', 'Session Map': 'Карта сесій', 'Event Bus': 'Шина подій'}
    put(d, box, names.get(t, t), 20 if t != 'Router' else 17, 'black', 'white')
im.save(os.path.join(R, 'web_grid.png'))
im = Image.open(os.path.join(O, 'test_framework.png')).convert('RGB'); im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS); d = ImageDraw.Draw(im); px = im.getpixel
Y = px((80, 260)); d.rectangle((150, 130, 340, 190), fill=Y); d.rectangle((78, 182, 405, 240), fill=Y); d.multiline_text((242, 187), 'ПРОГРАМА\nТЕСТІВ', font=F(40), fill='black', anchor='mm', align='center'); put(d, (1010, 150, 1400, 215), 'МАШИНА З БРАУЗЕРОМ', 38, 'black', px((1010, 240)))
put(d, (136, 335, 350, 455), 'WebDriver\n', 34, 'white', px((140, 330))); d.multiline_text((243, 420), 'бібліотека\nмовою тестів', font=F(24, False), fill='white', anchor='mm', align='center')
put(d, (500, 330, 706, 465), 'Сервер\nSelenium\nабо Grid', 34, 'white', px((500, 320))); put(d, (900, 335, 1102, 440), 'Драйвер\n', 34, 'white', px((900, 325))); d.text((1000, 415), 'ChromeDriver', font=F(26, False), fill='white', anchor='mm')
put(d, (1262, 365, 1460, 425), 'Браузер', 36, 'white', px((1262, 350)))
im.save(os.path.join(R, 'web_shema.png'))
def crop(src, dst, box): Image.open(os.path.join(Z, src)).convert('RGB').crop(box).save(os.path.join(R, dst))
crop('крамниця.png', 'kramnytsia.png', (0, 0, 1650, 800)); crop('кошик.png', 'koshyk.png', (0, 0, 1500, 1290)); crop('grid.png', 'gridui.png', (0, 0, 1300, 740)); crop('траса-Playwright.png', 'trasa.png', (0, 0, 2100, 1150))
