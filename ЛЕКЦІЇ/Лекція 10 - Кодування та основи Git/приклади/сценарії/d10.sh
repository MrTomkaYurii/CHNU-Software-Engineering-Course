start; cd ..; git init -q --bare server.git; git clone -q server.git olena 2>/dev/null; cd olena; echo 1 > a.txt; save "A"; git push -q origin main
cd ..; git clone -q server.git taras; cd taras; git config user.name "Тарас Мельник"; echo t > t.txt; save "Тарас: звіт"; git push -q
cd ../olena; echo o > o.txt; save "Олена: оплата"
say "Тарас устиг першим. Олена надсилає свою роботу."
r "git push 2>&1 | grep -E 'rejected|hint: Updates'"
say "fetch лише приносить; робочі файли не змінено."
r "git fetch -q"; graph
r "git status -sb"
tick; r "git pull -q --rebase"; r "git push -q"; graph
