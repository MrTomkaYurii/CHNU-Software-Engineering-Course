start; git init -q; echo 1 > order.txt; save "C1"; echo 2 > order.txt; save "C2"
say "Перемотування: main не рухався, тож вказівник просто пересувають."
r "git switch -q -c hotfix"; echo 3 > order.txt; save "C3 hotfix"
r "git switch -q main"; r "git merge hotfix | head -2"; r "git log --oneline --graph"
say "Тристороннє злиття: обидві гілки мають нові коміти."
r "git switch -q -c payment HEAD~1"; echo pay > pay.txt; save "C4 payment"; r "git switch -q main"
r "git merge-base main payment | cut -c1-7"
tick; r "git merge -q --no-edit payment"; graph
r "git log -1 --format='батьки: %p'"
