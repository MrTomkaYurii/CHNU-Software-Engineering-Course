n=0; ok=0
t() { n=$((n+1)); if [ "$2" = "$3" ]; then ok=$((ok+1)); printf '  + Г-%02d  %s\n' $n "$1"; else printf '  - Г-%02d  %s: очікували «%s», маємо «%s»\n' $n "$1" "$2" "$3"; fi; }
abc() { start; git init -q; for x in A B C; do echo $x > file.txt; save $x; done; }
q() { bash ./menu.sh "$1" 2>&1; }
HERE="$OLDPWD"; echo "Перевірка тверджень лекції"
abc; a=$(git hash-object file.txt); cp file.txt copy.txt; t "Однаковий вміст дає однаковий хеш" "$a" "$(git hash-object copy.txt)"
t "Хеш blob рахують від заголовка й вмісту" "$(printf 'blob 2\0C\n' | sha1sum | cut -c1-40)" "$a"
abc; git reset -q --soft HEAD~1;  t "reset --soft: індекс і файли лишилися"  "B C C" "$(git log -1 --format=%s) $(git show :file.txt) $(cat file.txt)"
abc; git reset -q HEAD~1;         t "reset --mixed: змінено індекс"          "B B C" "$(git log -1 --format=%s) $(git show :file.txt) $(cat file.txt)"
abc; git reset -q --hard HEAD~1;  t "reset --hard: змінено все"              "B B B" "$(git log -1 --format=%s) $(git show :file.txt) $(cat file.txt)"
t "Втрачений коміт досяжний через reflog" "C" "$(git log -1 --format=%s 'HEAD@{1}')"
abc; h=$(git rev-parse HEAD); tick; git revert --no-edit HEAD >/dev/null; t "revert не змінює старих комітів" "$h" "$(git rev-parse HEAD~1)"
abc; git switch -q -c f HEAD~1; echo z > z.txt; save F; o=$(git rev-parse HEAD); tick; git rebase -q main; t "rebase створює коміт із новим хешем" "різні" "$([ "$o" = "$(git rev-parse HEAD)" ] && echo однакові || echo різні)"
t "Після rebase злиття є перемотуванням" "$(git rev-parse main)" "$(git merge-base main f)"
abc; git switch -q -c f HEAD~1; echo z > z.txt; save F; git switch -q main; tick; git merge -q --no-edit f; t "Коміт злиття має двох батьків" "2" "$(git log -1 --format=%p | wc -w | tr -d ' ')"
abc; git switch -q -c f HEAD~1; echo z > file.txt; save F; git switch -q main; git merge f >/dev/null 2>&1; t "Зміна одного рядка двома гілками дає конфлікт" "UU file.txt" "$(git status --short)"
git merge --abort; t "merge --abort повертає початковий стан" "C" "$(cat file.txt)$(git status --short)"
echo "Виконано $ok з $n"
