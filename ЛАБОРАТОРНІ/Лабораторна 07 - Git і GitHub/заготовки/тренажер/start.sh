#!/usr/bin/env bash
# Тренажер лабораторної 7. Створює навчальні репозиторії у ПОТОЧНІЙ теці.
#   bash start.sh conflict             тека conflict-lab: п'ять гілок для злиття (крок 5)
#   bash start.sh undo Prizvyshche     тека undo-lab: шість аварій (крок 6)
# Ваших налаштувань Git сценарій не змінює. Щоб почати спочатку, видаліть теку й запустіть ще раз.
set -e
what=$1; who=${2:-}
usage() { sed -n '3,4p' "$0" | sed 's/^# *//'; exit 1; }

T=1793606400                                   # 02.11.2026 08:00 UTC, далі +5 хв на коміт
as() { an=$1; ae=$2; }
as "Олена Гнатюк" olena@example.com
new() {                                        # new тека: порожній репозиторій з гілкою main
  git init -q --object-format=sha1 "$1"; cd "$1"
  git symbolic-ref HEAD refs/heads/main
  git config core.autocrlf false; git config commit.gpgsign false; git config core.quotepath false
}
ci() {                                         # ci "повідомлення" ["тіло"]
  T=$((T + 300)); git add -A
  GIT_AUTHOR_NAME=$an GIT_AUTHOR_EMAIL=$ae GIT_COMMITTER_NAME=$an GIT_COMMITTER_EMAIL=$ae \
  GIT_AUTHOR_DATE="$T +0200" GIT_COMMITTER_DATE="$T +0200" git commit -q --no-verify -m "$1" ${2:+-m "$2"}
}
base() {                                       # перший стан навчального проєкту
  mkdir -p messages
  printf '%s\n' '# Параметри магазину' 'reserve_minutes=30' '' 'pickup_code_digits=4' '' 'return_days=14' > shop.conf
  printf '%s\n' 'Замовлення № {order} оформлено. Оплатіть його протягом {reserve_minutes} хвилин.' > messages/placed.txt
  printf '%s\n' 'Замовлення № {order} готове. Код видачі: {code}.' > messages/ready.txt
  cat > check.sh <<'S'
#!/bin/sh
# Чи кожне {поле} в повідомленнях справді існує? Запуск: sh check.sh
bad=0
for field in $(grep -rhoE '\{[a-z_]+\}' messages | tr -d '{}' | sort -u); do
  case $field in order|code) continue ;; esac          # ці два підставляє програма
  grep -q "^$field=" shop.conf || { echo "ПОМИЛКА: у shop.conf немає $field"; bad=1; }
done
if grep -rnE '^(<<<<<<<|=======|>>>>>>>)' shop.conf messages; then
  echo "ПОМИЛКА: лишилися маркери конфлікту"; bad=1
fi
[ $bad = 0 ] && echo "Перевірку пройдено"
exit $bad
S
}
put() { sed "$1" "$2" > "$2.tmp"; cat "$2.tmp" > "$2"; rm "$2.tmp"; }

conflict() {
  [ ! -e conflict-lab ] || { echo "Тека conflict-lab уже є. Видаліть її або перейдіть в іншу."; exit 1; }
  new conflict-lab; base; ci "feat: add shop settings and messages"
  as "Тарас Мельник" taras@example.com
  git switch -q -c feat/SZ-21-longer-reserve
  put 's/^reserve_minutes=.*/reserve_minutes=60/' shop.conf
  ci "feat: extend reserve to 60 minutes (SZ-21)" "Власник мережі погодив годину: банк інколи відповідає довго."
  git switch -q main; git switch -q -c feat/SZ-24-shop-address
  echo 'Замовлення № {order} готове. Код видачі: {code}. Адреса: вул. Головна, 1.' > messages/ready.txt
  ci "feat: show shop address in ready message (SZ-24)" "Покупці телефонують і питають, куди їхати."
  git switch -q main; git switch -q -c feat/SZ-25-opening-hours
  echo 'Замовлення № {order} готове. Код видачі: {code}. Чекаємо на вас з 9:00 до 20:00.' > messages/ready.txt
  ci "feat: show opening hours in ready message (SZ-25)" "Троє покупців приїхали після закриття."
  git switch -q main; git switch -q -c refactor/SZ-27-rename-reserve
  put 's/^reserve_minutes=/reserve_min=/' shop.conf; put 's/{reserve_minutes}/{reserve_min}/' messages/placed.txt
  ci "refactor: rename reserve_minutes to reserve_min (SZ-27)" "Назви всіх строків мають бути однієї довжини. Значення не змінюється."
  git switch -q main; git switch -q -c feat/SZ-28-reminder
  echo 'Нагадуємо: замовлення № {order} чекає на оплату. Резерв діє {reserve_minutes} хвилин.' > messages/reminder.txt
  ci "feat: add payment reminder (SZ-28)"
  as "Олена Гнатюк" olena@example.com
  git switch -q main; put 's/^reserve_minutes=.*/reserve_minutes=45/' shop.conf
  ci "feat: extend reserve to 45 minutes (SZ-20)" "Покупці не встигають підтвердити оплату в застосунку банку."
  echo "Готово: conflict-lab. Гілка main і п'ять гілок для злиття."
}

undo() {
  [ -n "$who" ] || { echo "Додайте своє прізвище латинкою: bash start.sh undo Melnyk"; exit 1; }
  [ ! -e undo-lab ] || { echo "Тека undo-lab уже є. Видаліть її або перейдіть в іншу."; exit 1; }
  mkdir undo-lab; cd undo-lab; top=$PWD
  seed() { new "$1"; base; echo "Тренажер: $who, аварія $1" > README.md; ci "feat: add shop settings and messages"; }
  server() {                                   # сусідня тека .git замість GitHub
    git init -q --bare --object-format=sha1 "$top/$1.git"; git --git-dir="$top/$1.git" symbolic-ref HEAD refs/heads/main
    git remote add origin "../$1.git"; git push -q -u origin main
  }
  keep() { git rev-parse "$@" > .git/tspp; }   # для verify.sh

  seed 1-spoiled
  : > shop.conf; echo 'Замовлення № {order} готове! Код видачі: {code}.' > messages/ready.txt; cd "$top"

  seed 2-secret
  echo 'Замовлення № {order} скасовано.' > messages/cancelled.txt; echo "db_password=$who-1042" > shop.local.conf; git add -A; cd "$top"

  seed 3-message; server 3-message
  echo 'Замовлення № {order} скасовано.' > messages/cancelled.txt; ci "fxi: add cancell mesage"
  echo 'Кошти за замовлення № {order} повернуто.' > messages/refunded.txt; cd "$top"

  seed 4-published
  put 's/^return_days=.*/return_days=41/' shop.conf; ci "feat: set return period"
  bad=$(git rev-parse HEAD)
  echo 'Замовлення № {order} видано. Повернути товар можна протягом {return_days} днів.' > messages/issued.txt; ci "feat: add issued message"
  server 4-published; git rev-parse HEAD "$bad" > .git/tspp; cd "$top"

  seed 5-lost
  echo 'Замовлення № {order} скасовано.' > messages/cancelled.txt; ci "feat: add cancelled message"
  echo 'Кошти за замовлення № {order} повернуто.' > messages/refunded.txt; ci "feat: add refunded message"
  keep HEAD; git reset -q --hard HEAD~2; cd "$top"

  seed 6-wrong-branch; server 6-wrong-branch
  echo 'Нагадуємо: замовлення № {order} чекає на оплату.' > messages/reminder.txt; ci "feat: add payment reminder (SZ-28)"
  echo 'Нагадуємо: замовлення № {order} чекає на вас. Код видачі: {code}.' > messages/pickup.txt; ci "feat: add pickup reminder (SZ-28)"
  keep HEAD origin/main; cd "$top"
  echo "Готово: undo-lab для $who. Шість тек, шість аварій; теки *.git грають роль сервера."
}
case $what in conflict) conflict ;; undo) undo ;; *) usage ;; esac
