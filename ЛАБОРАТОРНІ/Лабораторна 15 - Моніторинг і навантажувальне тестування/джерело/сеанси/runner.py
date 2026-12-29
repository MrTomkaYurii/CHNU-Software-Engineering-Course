# -*- coding: utf-8 -*-
"""Виконує команди лабораторної насправді, у PowerShell, і записує екран:
НАЗВА.txt для тексту інструкції, НАЗВА.ansi з кольорами для рисунків.
Рядки сеансу:  > команда   виконати й показати;   ! команда   виконати мовчки (bash);   # текст   пояснення;
               >> команда  виконати й показати лише рядки, що збігаються з виразом після « ~ »."""
import os, re, pty, sys, fcntl, struct, termios, subprocess, select, pyte
H = os.path.dirname(os.path.realpath(__file__)); W = 128
NAMES = {'black': 30, 'red': 31, 'green': 32, 'brown': 33, 'yellow': 33, 'blue': 34, 'magenta': 35, 'cyan': 36, 'white': 0, 'default': 0}

def screen(cmd, cwd, width):
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(cwd); os.environ.update(TERM='xterm-256color', LANG='C.UTF-8'); os.execvp('pwsh', ['pwsh', '-c', cmd])
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', 60, width, 0, 0))
    scr = pyte.HistoryScreen(width, 60, history=5000, ratio=.5); st = pyte.ByteStream(scr)
    while True:
        try: d = os.read(fd, 65536)
        except OSError: break
        if not d: break
        st.feed(d)
    _, code = os.waitpid(pid, 0)
    rows = [r for r in scr.history.top] + [scr.buffer[y] for y in range(60)]; out = []
    for r in rows:
        s = ''; last = None
        for x in range(width):
            c = r[x]; key = (NAMES.get(c.fg.replace('bright', ''), 0) if not re.fullmatch('[0-9a-f]{6}', c.fg) else 0, c.bold)
            if key != last: s += '\x1b[0m' + ('\x1b[1m' if key[1] else '') + (f'\x1b[{key[0]}m' if key[0] else ''); last = key
            s += c.data
        plain = re.sub(r'\x1b\[[0-9;]*m', '', s); n = len(plain.rstrip()); k = 0; cut = ''
        for t in re.split(r'(\x1b\[[0-9;]*m)', s):
            if t.startswith('\x1b'): cut += t; continue
            cut += t[:max(0, n - k)]; k += len(t)
        out.append(re.sub(r'(\x1b\[[0-9;]*m)+$', '', cut) + '\x1b[0m')
    while out and not re.sub(r'\x1b\[[0-9;]*m', '', out[-1]).strip(): out.pop()
    return out[1:] if out and not re.sub(r'\x1b\[[0-9;]*m', '', out[0]).strip() else out, os.waitstatus_to_exitcode(code)

def session(name, text, cwd=os.environ.get('SHOP', '/tspp/shop'), width=W, keep=False):
    past = []                      # keep: повторює попередні присвоєння, бо кожна команда це новий PowerShell
    out = []
    for ln in text.strip('\n').split('\n'):
        if ln.startswith('# '): out.append('\x1b[2m' + ln + '\x1b[0m')
        elif ln.startswith('! '):
            p = subprocess.run(['bash', '-c', ln[2:]], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True)
            if p.returncode: raise SystemExit(f'{name}: «{ln[2:]}» → {p.returncode}\n{p.stdout}')
        elif ln.startswith('cd '): cwd = ln[3:]
        elif ln.startswith('>'):
            rx = None; show = ln.startswith('>>'); c = ln.lstrip('>').strip()
            if show: c, _, rx = c.partition(' ~ ')
            o, r = screen('; '.join(past + [c]), cwd, width); past += [c] if keep and re.match(r'\$\w+ = ', c) else []; out.append('\x1b[1;34mPS>\x1b[0m ' + c)
            if rx: o = [l for l in o if re.search(rx, re.sub(r'\x1b\[[0-9;]*m', '', l))]
            out += o
        elif not ln: out.append('')
    a = '\n'.join(out) + '\n'; plain = re.sub(r'\x1b\[[0-9;]*m', '', a); plain = '\n'.join(l.rstrip() for l in plain.split('\n'))
    open(f'{H}/{name}.ansi', 'w', encoding='utf-8').write(a); open(f'{H}/{name}.txt', 'w', encoding='utf-8').write(plain)
    print('=' * 6, name); print(plain)

def drop(name, *starts):
    for e in ('txt', 'ansi'):
        p = f'{H}/{name}.{e}'; L = open(p, encoding='utf-8').read().split('\n')
        open(p, 'w', encoding='utf-8').write('\n'.join(l for l in L if not re.sub(r'\x1b\[[0-9;]*m', '', l).startswith(starts)))
