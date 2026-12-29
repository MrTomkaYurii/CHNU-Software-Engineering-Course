# -*- coding: utf-8 -*-
"""Виконує команди лабораторної насправді й записує екран: NAME.txt для тексту, NAME.ansi з кольорами для рисунків.
Рядки сеансу:  $ команда   виконати й показати;   ! команда   виконати мовчки;   # текст   показати як пояснення."""
import os, re, shutil, subprocess
H = os.path.dirname(os.path.realpath(__file__)); HOME = '/home/olena'; T0 = 1793606400  # 02.11.2026, 10:00 за Києвом
class Shell:
    def __init__(s, cwd=HOME, who='olena', clock=None): s.cwd = cwd; s.home = '/home/' + who; s.clock = clock or [T0]; s.host = who; os.makedirs(s.home, exist_ok=True)
    def run(s, cmd):
        s.clock[0] += 240; d = f'{s.clock[0]} +0200'
        env = {'PATH': os.environ['PATH'], 'HOME': s.home, 'LANG': 'C.UTF-8', 'LANGUAGE': 'en', 'TZ': 'Europe/Kyiv', 'TERM': 'xterm-256color', 'GIT_AUTHOR_DATE': d, 'GIT_COMMITTER_DATE': d, 'GIT_PAGER': 'cat', 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_EDITOR': 'true',
               'GIT_CONFIG_COUNT': '1', 'GIT_CONFIG_KEY_0': 'color.ui', 'GIT_CONFIG_VALUE_0': 'always'}
        p = subprocess.run(['bash', '-c', cmd + '\n__r=$?; echo; echo "@@CWD@@$PWD"; exit $__r'], cwd=s.cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        o, _, c = re.sub(r'[^\n]*\r', '', p.stdout.decode()).rpartition('\n@@CWD@@'); s.cwd = c.strip() or s.cwd; return o, p.returncode
    def session(s, name, text, code=None):
        out = []
        for ln in text.strip('\n').split('\n'):
            k, c = ln[:1], ln[2:]
            if k == '#': out.append('\x1b[2m# ' + c + '\x1b[0m')
            elif k == '$':
                o, r = s.run(c); out.append('\x1b[1;34m$\x1b[0m ' + c); o = o.rstrip('\n')
                if o: out += o.split('\n')
            elif k == '!':
                o, r = s.run(c)
                if r: raise SystemExit(f'{name}: «{c}» → {r}\n{o}')
            elif not k: out.append('')
        a = '\n'.join(out) + '\n'; a = re.sub(r'\x1b\[K', '', a)
        open(f'{H}/{name}.ansi', 'w', encoding='utf-8').write(a); open(f'{H}/{name}.txt', 'w', encoding='utf-8').write(re.sub(r'\x1b\[[0-9;]*m', '', a))
        print('=' * 8, name); print(open(f'{H}/{name}.txt', encoding='utf-8').read())
def fresh(*homes):
    for h in homes: shutil.rmtree(h, ignore_errors=True)
