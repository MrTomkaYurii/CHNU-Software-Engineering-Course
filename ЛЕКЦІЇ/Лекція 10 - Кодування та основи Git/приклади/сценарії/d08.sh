start; git init -q; echo 1 > a.txt; save "feat: order"; echo 2 > a.txt; save "feat: payment"; echo 3 > a.txt; save "feat: report"
say "Помилка: забагато стерли."
r "git reset -q --hard HEAD~2"; r "git log --oneline"
say "Коміти нікуди не зникли, на них лише ніхто не вказує. Журнал посилань пам'ятає."
r "git reflog"
r "git switch -q -c rescue 'HEAD@{1}'"; graph
