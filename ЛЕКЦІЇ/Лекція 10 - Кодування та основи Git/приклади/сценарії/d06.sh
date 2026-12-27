start; git init -q; printf 'Резерв: 30 хв\nКод: 4 цифри\n' > rules.txt; save "docs: add rules"
git switch -q -c long;  sed -i 's/30 хв/60 хв/' rules.txt; save "docs: longer reserve"
git switch -q main;     sed -i 's/30 хв/45 хв/' rules.txt; save "docs: reserve 45"
say "Дві гілки змінили той самий рядок по-різному."
git config merge.conflictStyle diff3
r "git merge long"
r "git status --short"
r "cat rules.txt"
say "Обираємо зміст, прибираємо маркери, додаємо, фіксуємо."
printf 'Резерв: 60 хв\nКод: 4 цифри\n' > rules.txt
r "git add rules.txt"; tick; r "git commit -q --no-edit"; graph
