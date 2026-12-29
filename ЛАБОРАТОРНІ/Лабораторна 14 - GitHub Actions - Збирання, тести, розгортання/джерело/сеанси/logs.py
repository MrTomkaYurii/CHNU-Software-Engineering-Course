# -*- coding: utf-8 -*-
"""Журнали завдань із запису act:  python logs.py ЖУРНАЛ
Лишаємо тільки те, що надрукував сам крок: так само виглядає розгорнутий крок на сторінці GitHub."""
import re, sys, os
H = os.path.dirname(os.path.realpath(__file__))
def step(log, job, name, out, keep=None, drop=None):
    on = False; R = []
    for l in open(log, encoding='utf-8', errors='replace'):
        m = re.match(r'\[([^\]]*)\]\s*(.*)', l.rstrip('\n'))
        if not m or m[1].split('/', 1)[1].strip() != job: continue
        t = m[2]
        if 'Run Main' in t or 'Run Post' in t: on = name in t; continue
        if on and t.startswith('|'):
            t = re.sub(r'\x1b\[[0-9;]*m', '', t[2:]).rstrip()
            if (not keep or re.search(keep, t)) and not (drop and re.search(drop, t)): R.append(t)
    open(f'{H}/{out}.txt', 'w', encoding='utf-8').write('\n'.join(R) + '\n'); print('=====', out); print('\n'.join(R)[:3500])
