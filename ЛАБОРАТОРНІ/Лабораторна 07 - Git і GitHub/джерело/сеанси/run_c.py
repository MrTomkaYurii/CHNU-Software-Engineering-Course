# -*- coding: utf-8 -*-
"""Кроки 7–11: робота двох людей. Роль GitHub грає порожнє сховище /srv/git/shop-team.git. python run_c.py"""
from runner import *
R = '/srv/git/shop-team.git'; G = os.path.join(H, '..', '..', 'заготовки', 'командний репозиторій')
fresh('/srv/git', '/home/taras', '/home/olena/shop-team', '/tmp/github'); clock = [T0 + 7 * 86400]
o = Shell('/home/olena', 'olena', clock); t = Shell('/home/taras', 'taras', clock); g = Shell('/home/olena', 'olena', clock)
CONF = 'git config --global init.defaultBranch main; git config --global pull.rebase true; git config --global merge.conflictStyle zdiff3; git config --global core.quotepath false; git config --global core.editor true; git config --global alias.lg "log --oneline --graph --all"'
o.run(CONF); t.run(CONF + '; git config --global user.name "Тарас Мельник"; git config --global user.email taras@example.com')
def gh(cmd):
    r = g.run(cmd)
    if r[1]: raise SystemExit(cmd + '\n' + r[0])
gh(f'mkdir -p /srv/git && git init -q --bare -b main {R} && git clone -q {R} /tmp/github 2>/dev/null; cd /tmp/github && echo "# shop-team" > README.md && git add . && git commit -qm "Initial commit" && git push -q origin HEAD:main')
GLOS = '''# Глосарій

- **Оформлене**: замовлення, на яке система тримає товар і чекає оплати.
- **Скасоване**: замовлення, яке припинили до видачі.
- **Видане**: замовлення, яке покупець забрав за кодом.
'''
open('/tmp/glos.md', 'w', encoding='utf-8').write(GLOS)
o.session('tclone', f'''
$ git clone {R}
$ cd shop-team
$ git remote -v
! cp -r "{G}/." . && mkdir docs && cp /tmp/glos.md docs/glossary.md
# скопійовано заготовки, створено docs/glossary.md
$ git add .
$ git status --short
$ git commit -m "chore: add project skeleton"
$ git push
$ git status
''')
t.run(f'git clone -q {R}; cd shop-team')
HOOK = '''#!/bin/sh
while read old new ref; do
  [ "$ref" = refs/heads/main ] || continue
  echo "У main лише через pull request."; exit 1
done
'''
open(R + '/hooks/pre-receive', 'w', encoding='utf-8').write(HOOK); os.chmod(R + '/hooks/pre-receive', 0o755)
def merge(branch, msg):
    """те, що робить кнопка Squash and merge"""
    os.chmod(R + '/hooks/pre-receive', 0o644)
    gh(f'cd /tmp/github && git fetch -q && git switch -q main && git reset -q --hard origin/main && git merge -q --squash origin/{branch} && git commit -qm "{msg}" && git push -q origin main && git push -q origin --delete {branch}')
    os.chmod(R + '/hooks/pre-receive', 0o755)
o.session('tprotect', '''
$ git commit --allow-empty -m "test: push straight to main"
$ git push
$ git status -sb
$ git reset --hard origin/main
''')
t.run('git switch -q -c feat/SZ-17-expired-orders')   # Тарас почав від того самого main
o.session('tbranch', '''
$ git switch main && git pull
$ git switch -c feat/SZ-11-cancel-rules
! mkdir docs/use-cases; printf '%s\\n' '# ВВ-7. Скасувати замовлення' '' 'Актор: покупець. Передумова: замовлення не видано.' '' '1. Покупець відкриває замовлення й вибирає «Скасувати».' '2. Система просить підтвердити.' '3. Покупець підтверджує.' '4. Система знімає резерв і переводить замовлення у стан «скасоване».' > docs/use-cases/cancel.md
# створено docs/use-cases/cancel.md: опис ВВ-7
$ git add docs/use-cases/cancel.md
$ git commit -m "feat: describe order cancellation (SZ-11)"
! sed -i 's/^- \\*\\*Скасоване.*/- **Скасоване**: замовлення, яке покупець припинив до видачі; сплачене повертають./' docs/glossary.md
# у docs/glossary.md уточнено рядок «Скасоване»
$ git commit -am "docs: refund is part of cancellation (SZ-11)"
$ git log --oneline origin/main..HEAD
$ git diff --stat origin/main...HEAD
$ git push -u origin feat/SZ-11-cancel-rules
''')
o.session('tfix', '''
! printf '%s\\n' '' '**2а. Замовлення вже видане.** Система відмовляє й пояснює, як оформити повернення. Кінець без успіху.' >> docs/use-cases/cancel.md
# дописано відхилення 2а, про яке спитав рецензент
$ git commit -am "docs: add refusal for issued orders (SZ-11)"
$ git push
''')
# Тарас тим часом
t.run(r"sed -i 's/^- \*\*Скасоване.*/- **Скасоване**: замовлення, яке припинив покупець або система через 30 хвилин без оплати./' docs/glossary.md; git commit -qam 'docs: system cancels unpaid orders (SZ-17)'; git push -q -u origin feat/SZ-17-expired-orders")
merge('feat/SZ-11-cancel-rules', 'feat: describe order cancellation (SZ-11) (#1)')
o.session('tclean', '''
$ git switch main
$ git pull
$ git log --oneline -3
$ git fetch --prune
$ git branch -vv
$ git branch -d feat/SZ-11-cancel-rules
$ git branch -D feat/SZ-11-cancel-rules
''')
t.session('tconf', '''
$ git fetch
$ git lg
$ git rebase origin/main
$ git status
$ cat docs/glossary.md
''')
t.session('tconf2', '''
! printf '%s\\n' '# Глосарій' '' '- **Оформлене**: замовлення, на яке система тримає товар і чекає оплати.' '- **Скасоване**: замовлення, яке до видачі припинив покупець або система (30 хвилин без оплати); сплачене повертають.' '- **Видане**: замовлення, яке покупець забрав за кодом.' > docs/glossary.md
# у редакторі об'єднано обидва уточнення, маркери прибрано
$ git add docs/glossary.md
$ git rebase --continue
$ git lg
$ git push
$ git push --force-with-lease
''')
merge('feat/SZ-17-expired-orders', 'docs: system cancels unpaid orders (SZ-17) (#2)')
o.session('tfinal', '''
$ git pull
$ git log --oneline
$ git log --oneline --grep=SZ-11
$ git blame -s -L "/Скасоване/,+1" docs/glossary.md
''')
# чи приймає сервер SHA-1 репозиторій SHA-256 (Git 3.0)
o.run('rm -rf /tmp/s256; git init -q --object-format=sha256 /tmp/s256; cd /tmp/s256; git commit -q --allow-empty -m x')
z = Shell('/tmp/s256', 'olena', clock); z.session('sha256', f'''
$ git rev-parse --show-object-format
$ git push {R} HEAD:refs/heads/x
''')
