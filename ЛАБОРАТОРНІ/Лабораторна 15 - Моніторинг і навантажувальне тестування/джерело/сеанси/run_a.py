# -*- coding: utf-8 -*-
"""Прогони k6 до і після виправлення (кроки 8–10, завдання 3). Потрібні образи shop-api:1.2 і 1.3 та дані goods.sql.
python run_a.py [частина…]   знімки панелі робить shot.mjs, шлях до нього в змінній SHOT"""
import os, re, subprocess, sys, time
from runner import session
S = os.environ.get('SHOP', '/tspp/shop'); SHOT = os.environ.get('SHOT'); PIC = os.environ.get('PIC', '/tmp')
def tag(v):
    p = S + '/.env'; s = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(re.sub(r'(?m)^SHOP_TAG=.*', 'SHOP_TAG=' + v, s))
    subprocess.run('docker compose up -d --wait', shell=True, cwd=S, capture_output=True, check=True); time.sleep(5)
def shot(name, start, h=1200):
    if SHOT: subprocess.run(['node', SHOT, f'http://localhost:3000/d/shop?kiosk&theme=light&from={start}&to={int(time.time() * 1000)}', f'{PIC}/{name}.png', '1500', str(h), '5000'], cwd=os.path.dirname(SHOT))
def k6(name, args, title):
    t = int(time.time() * 1000) - 20000; session(title, f'> docker compose run --rm -e NAME={name} {args}'); time.sleep(8); shot('p_' + title, t, 1700)
P = {}
P['before'] = lambda: (tag('1.2'), k6('before-1', 'k6 run load.js', 'before'))
P['stress1'] = lambda: (tag('1.2'), k6('stress-before', 'k6 run stress.js', 'stress1'))
P['after'] = lambda: (tag('1.3'), k6('after-1', 'k6 run load.js', 'after'))
P['stress2'] = lambda: (tag('1.3'), k6('stress-after', 'k6 run stress.js', 'stress2'))
P['spike2'] = lambda: (tag('1.3'), k6('spike-after', 'k6 run spike.js', 'spike2'))
P['spike1'] = lambda: (tag('1.2'), k6('spike-before', 'k6 run spike.js', 'spike1'))
if __name__ == '__main__':
    for x in sys.argv[1:] or P: print('#' * 10, x, time.strftime('%T'), flush=True); P[x]()
