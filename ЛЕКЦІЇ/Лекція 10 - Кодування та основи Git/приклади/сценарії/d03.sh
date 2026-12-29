prep() { start; git init -q; echo A > file.txt; save "A"; echo B > file.txt; save "B"; echo C > file.txt; save "C"; }
for m in soft mixed hard; do
  prep; say "Режим --$m. Було три коміти A, B, C; повертаємося на один назад."
  r "git reset -q --$m HEAD~1"
  printf '  гілка вказує на : %s\n' "$(git log -1 --format=%s)"
  printf '  в індексі       : %s\n' "$(git show :file.txt)"
  printf '  у каталозі      : %s\n' "$(cat file.txt)"
  printf '  status          : «%s»\n' "$(git status --short)"
done
