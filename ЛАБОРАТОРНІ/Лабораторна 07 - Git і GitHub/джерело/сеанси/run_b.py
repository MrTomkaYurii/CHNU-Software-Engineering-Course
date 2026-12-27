# -*- coding: utf-8 -*-
"""Крок 5: конфлікт у тренажері. python run_b.py (після run_a.py)"""
from runner import *
K = os.path.join(H, '..', '..', 'заготовки', 'тренажер')
s = Shell('/home/olena/tspp07'); s.clock[0] += 86400; S = s.session
fresh('/home/olena/tspp07/conflict-lab'); shutil.copytree(K, '/home/olena/tspp07/trainer', dirs_exist_ok=True)
S('kstart', '''
$ cd ~/tspp07
$ bash trainer/start.sh conflict
$ cd conflict-lab
$ git lg
$ sh check.sh
''')
S('kmerge', '''
$ git merge feat/SZ-21-longer-reserve
$ git status
$ cat shop.conf
''')
S('kabort', '''
$ git merge --abort
$ git status
$ grep reserve shop.conf
''')
s.run('git merge feat/SZ-21-longer-reserve')
S('kbase', '''
$ git ls-files -u
$ git show :1:shop.conf | grep reserve
$ git show :2:shop.conf | grep reserve
$ git show :3:shop.conf | grep reserve
$ git log --merge --format="%h %an: %s%n%n%b"
''')
S('ksolve', '''
! printf '%s\\n' '# Параметри магазину' 'reserve_minutes=60' '' 'pickup_code_digits=4' '' 'return_days=14' > shop.conf
# у редакторі лишили один рядок reserve_minutes=60, маркери прибрано
$ git diff
$ sh check.sh
$ git add shop.conf
$ git status --short
$ git commit -m "Merge branch 'feat/SZ-21-longer-reserve'" -m "Погоджено 60 хвилин: строк назвав власник мережі, 45 було нашою оцінкою."
$ git lg -4
''')
