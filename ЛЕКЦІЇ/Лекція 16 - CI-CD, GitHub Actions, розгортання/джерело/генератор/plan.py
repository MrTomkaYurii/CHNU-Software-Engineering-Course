# -*- coding: utf-8 -*-
"""python plan.py — збирає «Загальний план лекцій» (.docx і .pdf) з теки «ПЛАН ЛЕКЦІЙ»."""
import sys, os, glob, re
sys.stdout.reconfigure(encoding='utf-8'); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from docgen import Doc
from build import pdf
R = os.path.dirname(H); F = sorted(glob.glob(os.path.dirname(R) + '/ПЛАН ЛЕКЦІЙ/[0-9][0-9] - *.md')); assert len(F) == 18, len(F)
T = [open(f, encoding='utf-8').read().strip() for f in F]
W = ['1,10.6,2.4,3', '2,15', '4,3,1,4,5', '1.8,8.6,1.6,3.6,2.4']; k = iter(W)
def tables(t):  # ширини стовпців для таблиць загального файлу
    return re.sub(r'(?m)(?<!\|\n)^\|', lambda m: '<!-- {w=' + next(k) + '} -->\n|', t)
o = re.sub(r'\[([^\]]+)\]\(<[^>]+>\)', r'\1', T[0]); o = tables(re.sub(r'^# .*', '# Огляд курсу', o))
o, src = o.split('## Коди джерел')
body = '\\toc\n\\pagebreak\n' + o + ''.join('\n\n\\pagebreak\n' + t for t in T[1:]) + '\n\n\\pagebreak\n# Додаток. Коди джерел' + src
body = re.sub(r'(?m)^> ?', '', body); body = body.replace('---\n', '')
x = Doc(0, 'Загальний план лекцій', 'Деталізований план 17 лекцій', '', plan=True); x.build(body)
out = R + '/Загальний план лекцій'; x.save(out + '.docx')
for w in x.warn: print('!', w)
print('сторінок', pdf(out + '.docx', out + '.pdf'))
