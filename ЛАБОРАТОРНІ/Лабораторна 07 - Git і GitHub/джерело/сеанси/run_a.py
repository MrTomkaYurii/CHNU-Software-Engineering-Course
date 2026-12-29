# -*- coding: utf-8 -*-
"""Частина А: сеанси кроків 1–6. python run_a.py"""
from runner import *
fresh('/home/olena'); s = Shell(); S = s.session
S('config', '''
$ git --version
$ git config --global user.name "Олена Гнатюк"
$ git config --global user.email olena@example.com
$ git config --global init.defaultBranch main
$ git config --global pull.rebase true
$ git config --global merge.conflictStyle zdiff3
$ git config --global core.quotepath false
$ git config --global core.editor "code --wait"
$ git config --global alias.lg "log --oneline --graph --all"
$ git config --global --list
''')
S('init', '''
$ mkdir -p ~/tspp07/shop && cd ~/tspp07/shop
$ git init
! mkdir messages; printf '%s\\n' '# Параметри магазину' 'reserve_minutes=30' '' 'pickup_code_digits=4' '' 'return_days=14' > shop.conf; echo 'Замовлення № {order} оформлено. Оплатіть його протягом {reserve_minutes} хвилин.' > messages/placed.txt
# у редакторі створено shop.conf і messages/placed.txt
$ git status
$ git add shop.conf
$ git status --short
$ git add messages/placed.txt
$ git commit -m "feat: add shop settings and first message"
$ git log --oneline
''')
S('oblasti', '''
! sed -i 's/reserve_minutes=30/reserve_minutes=45/' shop.conf
# у shop.conf записано reserve_minutes=45
$ git add shop.conf
! sed -i 's/reserve_minutes=45/reserve_minutes=60/' shop.conf
# передумали: у shop.conf записано reserve_minutes=60
$ git status --short
$ git diff
$ git diff --staged
$ git commit -m "feat: extend reserve to 45 minutes"
$ git show HEAD:shop.conf
$ git status --short
''')
S('restore', '''
$ git restore shop.conf
$ grep reserve shop.conf
$ git status
''')
S('ignore1', '''
! mkdir logs; echo '2026-11-02 10:12 ok' > logs/app.log; echo 'db_password=Shop-2026' > shop.local.conf
# програма створила журнал, а ви файл із паролем до бази
$ git status --short
! printf '%s\\n' '# журнали' '*.log' '' '# місцеві налаштування з паролями' '*.local.conf' > .gitignore
# у редакторі створено .gitignore
$ cat .gitignore
$ git status --short
$ git check-ignore -v shop.local.conf logs/app.log
$ git add .gitignore
$ git commit -m "chore: ignore logs and local settings"
''')
S('ignore2', '''
! echo 'Запитати про строк резерву' > notes.txt
# створено особисті нотатки notes.txt, і їх випадково зафіксовано
$ git add notes.txt
$ git commit -m "docs: add notes"
! echo notes.txt >> .gitignore; echo 'І про код видачі' >> notes.txt
# notes.txt дописано в .gitignore, а в самі нотатки додано рядок
$ git status --short
$ git rm --cached notes.txt
$ git add .gitignore
$ git commit -m "chore: stop tracking notes"
$ git status --short
$ ls
''')
S('history', '''
$ git log --oneline
$ git log --stat -1
$ git log --oneline -- shop.conf
$ git log --oneline -S "reserve_minutes=45"
$ git show HEAD~3 --format="%h %an%n%s"
''')
S('ff', '''
$ git switch -c feat/ready-message
! echo 'Замовлення № {order} готове. Код видачі: {code}.' > messages/ready.txt
# створено messages/ready.txt
$ git add messages/ready.txt
$ git commit -m "feat: add ready message"
$ git switch main
$ ls messages
$ git merge feat/ready-message
$ ls messages
$ git branch -d feat/ready-message
''')
S('threeway', '''
$ git switch -c feat/return-message
! echo 'Повернути товар можна протягом {return_days} днів.' > messages/return.txt
# створено messages/return.txt
$ git add messages/return.txt
$ git commit -m "feat: add return message"
$ git switch main
! sed -i 's/^return_days=/# день видачі не рахуємо\\nreturn_days=/' shop.conf
# тим часом у main до shop.conf додано коментар
$ git commit -am "docs: explain return period"
$ git merge feat/return-message -m "Merge branch 'feat/return-message'"
$ git lg -5
$ git log -1 --format="батьки: %p"
$ git branch -d feat/return-message
''')

S('staged', """
! echo 'Замовлення № {order} скасовано.' > messages/cancelled.txt; cp shop.local.conf backup.txt
# створено messages/cancelled.txt, а поруч лишилася копія налаштувань backup.txt
$ git add .
$ git status --short
$ git restore --staged backup.txt
$ git status --short
! rm backup.txt
# зайву копію backup.txt видалено
$ git commit -m "feat: add canceled mesage"
""")
S('amend', """
$ git log --oneline -1
$ git commit --amend -m "feat: add cancelled message"
$ git log --oneline -1
$ git reflog -3
""")
S('revert', """
! sed -i 's/^pickup_code_digits=.*/pickup_code_digits=6/' shop.conf; git commit -qam "feat: use six digits in pickup code"; echo 'Кошти за замовлення № {order} повернуто.' > messages/refunded.txt; git add -A; git commit -qm "feat: add refunded message"
# зроблено ще два коміти; перший із них виявився помилкою
$ git log --oneline -3
$ git revert --no-edit HEAD~1
$ git log --oneline -4
$ grep digits shop.conf
$ ls messages
""")
S('soft', """
$ git reset --soft HEAD~1
$ git status --short
$ git log --oneline -2
$ git commit -m "revert: go back to four digits, cash desks accept no more"
""")
S('mixed', """
$ git reset HEAD~1
$ git status --short
$ git add shop.conf
$ git commit -m "revert: go back to four digits, cash desks accept no more"
""")
S('reflog', """
$ git reset --hard HEAD~2
$ git log --oneline -2
$ ls messages
# refunded.txt зник, обидва коміти теж
$ git reflog -5
$ git switch -c rescue "HEAD@{1}"
$ git log --oneline -3
$ ls messages
$ git switch main
$ git merge rescue
$ git branch -d rescue
""")
