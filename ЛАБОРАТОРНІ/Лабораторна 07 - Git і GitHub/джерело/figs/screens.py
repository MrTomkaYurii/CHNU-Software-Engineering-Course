# -*- coding: utf-8 -*-
"""Сеанси/*.ansi -> знімки термінала. python screens.py. Рядки від-до беруться з таблиці W."""
import os, re
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.realpath(__file__)); S = os.path.join(H, '..', 'сеанси'); O = os.path.join(H, '..', '..', 'рисунки')
FD = '/usr/share/fonts/truetype/dejavu/'; K = 2; SZ = 15 * K
F0, F1 = ImageFont.truetype(FD + 'DejaVuSansMono.ttf', SZ), ImageFont.truetype(FD + 'DejaVuSansMono-Bold.ttf', SZ)
COL = {30: '#24292F', 31: '#B42318', 32: '#1A7F37', 33: '#8A6100', 34: '#0A4FB0', 35: '#7A3E9D', 36: '#0B6E77', 37: '#57606A'}; INK = '#24292F'
W = {'init': 'Крок 2: перший коміт', 'oblasti': 'Крок 2: досвід із трьома станами', 'threeway': 'Крок 4: тристороннє злиття', 'kstart': 'Крок 5: тренажер', 'kmerge': 'Крок 5: конфлікт', 'reflog': 'Крок 6: порятунок через reflog', 'tprotect': 'Крок 8: прямий push відхилено', 'tconf2': 'Крок 11: розв\'язання у власній гілці'}
PART = {'oblasti': (0, 28), 'init': (4, 99), 'threeway': (10, 99), 'kmerge': (0, 99), 'reflog': (0, 28)}
def draw(name, title):
    L = open(f'{S}/{name}.ansi', encoding='utf-8').read().rstrip('\n').split('\n'); a, b = PART.get(name, (0, 99)); L = L[a:b]
    cw = F0.getlength('M'); lh = int(SZ * 1.38); wmax = 96; rows = []
    for ln in L:
        ln = ln.expandtabs(8); cur = []; col, bold, n = INK, False, 0
        for tok in re.split(r'(\x1b\[[0-9;]*m)', ln):
            m = re.fullmatch(r'\x1b\[([0-9;]*)m', tok)
            if m:
                for c in [int(x or 0) for x in m[1].split(';')]:
                    if c == 0: col, bold = INK, False
                    elif c == 1: bold = True
                    elif c == 2: col = '#6E7781'
                    elif c in COL: col = COL[c]
                continue
            for ch in tok:
                if n == wmax: rows.append(cur); cur = []; n = 0
                cur.append((n, ch, col, bold)); n += 1
        rows.append(cur)
    width = max(60, max((r[-1][0] + 1 for r in rows if r), default=0)); px, py, th = 18 * K, 14 * K, 30 * K
    im = Image.new('RGB', (int(px * 2 + width * cw), th + py * 2 + lh * len(rows)), '#FFFFFF'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width - 1, im.height - 1], fill='#FBFCFD', outline='#AEB8C2', width=K); d.rectangle([0, 0, im.width - 1, th], fill='#E6EBF0', outline='#AEB8C2', width=K)
    d.text((px, th / 2), title, font=ImageFont.truetype(FD + 'DejaVuSans.ttf', 13 * K), fill='#1F3A5F', anchor='lm')
    for i, r in enumerate(rows):
        for n, ch, col, bold in r: d.text((px + n * cw, th + py + i * lh), ch, font=F1 if bold else F0, fill=col)
    im.save(f'{O}/t_{name}.png', dpi=(220, 220)); return im.size
if __name__ == '__main__':
    for k, v in W.items(): print(k, draw(k, v))
