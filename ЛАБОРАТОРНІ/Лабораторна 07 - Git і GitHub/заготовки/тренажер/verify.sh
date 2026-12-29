#!/usr/bin/env bash
# Перевірка тренажера лабораторної 7. Запускайте з теки, у якій лежать conflict-lab та undo-lab.
#   bash verify.sh conflict
#   bash verify.sh undo
# Сценарій лише читає репозиторії й нічого в них не змінює.
fails=0; F=0
t() { local name=$1; shift; if "$@" >/dev/null 2>&1; then echo "  так  $name"; else echo "  НІ   $name"; F=1; fi; }
no() { ! "$@"; }
same() { [ "$1" = "$2" ]; }
clean() { [ -z "$(git status --porcelain)" ]; }
has() { git cat-file -e "$1"; }                # has HEAD:файл
grab() { git show "$1" 2>/dev/null; }
open() { F=0; echo "$2"; cd "$1" 2>/dev/null || { echo "  НІ   немає теки $1"; fails=$((fails + 1)); return 1; }; }
shut() { [ $F = 0 ] || fails=$((fails + 1)); cd "$top"; }
top=$PWD

conflict() {
  open conflict-lab "conflict-lab" || return
  t "ви на гілці main, усе зафіксовано" eval 'same "$(git branch --show-current)" main && clean'
  for b in feat/SZ-21-longer-reserve feat/SZ-24-shop-address feat/SZ-25-opening-hours refactor/SZ-27-rename-reserve feat/SZ-28-reminder; do
    t "влито $b" git merge-base --is-ancestor "$b" main
  done
  t "маркерів конфлікту немає" eval '! git grep -nE "^(<<<<<<<|=======|>>>>>>>)" main -- shop.conf messages'
  t "резерв 60 хвилин, під новою назвою" eval 'grab main:shop.conf | grep -qx "reserve_min=60" && ! grab main:shop.conf | grep -q "^reserve_minutes="'
  t "у ready.txt є і адреса, і години" eval 'grab main:messages/ready.txt | grep "вул. Головна, 1" | grep -q "9:00 до 20:00"'
  t "sh check.sh проходить" sh check.sh
  shut
}
undo() {
  cd undo-lab 2>/dev/null || { echo "Немає теки undo-lab"; exit 1; }; top=$PWD
  sed 's/, аварія.*//' 1-spoiled/README.md 2>/dev/null
  if open 1-spoiled "1. Зіпсований файл"; then
    t "shop.conf знову цілий" eval 'grep -qx "reserve_minutes=30" shop.conf && grep -qx "return_days=14" shop.conf'
    t "потрібну правку ready.txt збережено" grep -q 'готове! Код' messages/ready.txt; shut; fi
  if open 2-secret "2. Секрет в індексі"; then
    t "повідомлення cancelled.txt у коміті" has HEAD:messages/cancelled.txt
    t "shop.local.conf немає в жодному коміті" eval '[ -z "$(git log --all --oneline -- shop.local.conf)" ] && ! git ls-files --error-unmatch shop.local.conf'
    t "файл лишився на диску" test -s shop.local.conf
    t "його описано в .gitignore, і .gitignore у коміті" eval 'git check-ignore -q shop.local.conf && has HEAD:.gitignore'
    t "усе зафіксовано" clean; shut; fi
  if open 3-message "3. Невдалий останній коміт"; then
    t "попереду сервера рівно один коміт" eval 'same "$(git rev-list --count origin/main..main)" 1'
    t "у ньому обидва повідомлення" eval 'has main:messages/cancelled.txt && has main:messages/refunded.txt'
    t "заголовок без помилок" eval '! git log -1 --format=%s main | grep -qE "fxi|cancell |mesage"'
    t "усе зафіксовано" clean; shut; fi
  if open 4-published "4. Помилка вже на сервері"; then
    read -r last < .git/tspp
    srv() { git --git-dir=../4-published.git "$@"; }
    t "на сервері return_days=14" eval 'srv show main:shop.conf | grep -qx "return_days=14"'
    t "історію сервера не переписано" eval 'srv merge-base --is-ancestor "$last" main'
    t "issued.txt на місці" eval 'srv cat-file -e main:messages/issued.txt'
    t "місцева main збігається із сервером" eval 'same "$(git rev-parse main)" "$(srv rev-parse main)" && clean'; shut; fi
  if open 5-lost "5. Стерті коміти"; then
    read -r last < .git/tspp
    t "обидва коміти знову досяжні з гілки" eval '[ -n "$(git branch --contains "$last")" ]'; shut; fi
  if open 6-wrong-branch "6. Коміти не в тій гілці"; then
    { read -r last; read -r srvmain; } < .git/tspp
    t "main стоїть там, де на сервері" eval 'same "$(git rev-parse main)" "$srvmain"'
    t "обидва коміти в іншій гілці" eval 'git branch --contains "$last" --format="%(refname:short)" | grep -v "^main$" | grep -q .'
    t "у main на сервер нічого не надіслано" eval 'same "$(git --git-dir=../6-wrong-branch.git rev-parse main)" "$srvmain"'; shut; fi
}
case $1 in conflict) conflict ;; undo) undo ;; *) sed -n '3,4p' "$0" | sed 's/^# *//'; exit 1 ;; esac
echo; if [ $fails = 0 ]; then echo "Усе виконано."; else echo "Ще не готово: $fails."; exit 1; fi
