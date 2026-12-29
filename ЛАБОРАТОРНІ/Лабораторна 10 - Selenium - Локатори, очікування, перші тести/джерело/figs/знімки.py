# -*- coding: utf-8 -*-
"""Рисунки з тексту справжніх прогонів («прогони/*.txt»). python знімки.py
Потрібні Chrome, chromedriver і pip-пакет selenium. Знімки вікна браузера (window, order, confirm, prompt,
dev_el, dev_con) зроблено з екрана під час роботи застосунку лабораторної 8 на порту 5080."""
import glob, html, os, re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', '..', 'рисунки')
o = webdriver.ChromeOptions(); [o.add_argument(a) for a in ('--headless=new', '--no-sandbox', '--window-size=1100,900', '--force-device-scale-factor=2.2')]
d = webdriver.Chrome(options=o, service=Service(os.environ['SE_CHROMEDRIVER']) if 'SE_CHROMEDRIVER' in os.environ else None)
def paint(l):
    e = html.escape(l)
    if l.startswith('PS '): return f'<b>{e}</b>'
    if re.search(r'^  Passed|Passed!|Successful|зелені|20 із 20', l): return f'<i class=g>{e}</i>'
    if re.search(r'Failed|OpenQA|Error Message|  0 із 20|  4 із 20| 10 із 20|50\d\d мс', l): return f'<i class=r>{e}</i>'
    return e
for f in glob.glob(os.path.join(H, '..', 'прогони', '*.txt')):
    n = os.path.basename(f)[:-4]; w = 620 if n == 'run_ten' else 1000
    t = '\n'.join(map(paint, open(f, encoding='utf-8').read().rstrip().split('\n')))
    page = f'''<meta charset=utf-8><style>body{{margin:0}}div{{width:{w}px;box-sizing:border-box;border:1px solid #aab2c0;border-radius:6px;overflow:hidden}}
h4{{margin:0;padding:7px 14px;font:13px Arial,'Liberation Sans';color:#444;background:#EEF1F4;border-bottom:1px solid #aab2c0}}
pre{{margin:0;padding:12px 14px;font:12.6px/1.42 'DejaVu Sans Mono',Consolas;white-space:pre-wrap;color:#1B2430}}i{{font-style:normal}}.g{{color:#1d6b3a}}.r{{color:#b3261e}}</style><div><h4>PowerShell</h4><pre>{t}</pre></div>'''
    p = os.path.join('/tmp', n + '.html'); open(p, 'w', encoding='utf-8').write(page); d.get('file://' + p)
    d.find_element(By.TAG_NAME, 'div').screenshot(os.path.join(OUT, n + '.png'))
d.quit()
