start; git init -q; echo 1 > a.txt; save "A"; git switch -q -c feature; echo x > f.txt; save "F1"; echo y >> f.txt; save "F2"
git switch -q main; echo 2 > a.txt; save "B"
say "До:"; graph
r "git switch -q feature"; tick; r "git rebase -q main"
say "Після: повідомлення ті самі, хеші F1 і F2 нові."; graph
r "git reflog show feature --format='%h %gs'"
