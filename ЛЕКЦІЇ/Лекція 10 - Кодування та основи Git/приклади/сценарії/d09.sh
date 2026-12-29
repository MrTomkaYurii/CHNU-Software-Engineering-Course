start; git init -q
echo '[ $(( $(cat price.txt) * 3 )) -eq 120 ]   # три чайники по 40' > test.sh; echo 40 > price.txt; save "commit 1"
bad=71
for i in $(seq 2 100); do                        # швидке створення історії одним процесом
  printf 'commit refs/heads/main\ncommitter Olena <olena@example.com> %d +0200\ndata <<X\ncommit %d\nX\n' $((1793606460+i*60)) $i
  [ $i = 2 ] && echo "from refs/heads/main^0"
  printf 'M 100644 inline n.txt\ndata <<X\n%d\nX\n' $i
  [ $i = $bad ] && printf 'M 100644 inline price.txt\ndata <<X\n41\nX\n'
done | git fast-import --quiet; git reset -q --hard
say "Сто комітів, тест зламано десь посередині. Перший добрий, останній поганий."
git bisect start HEAD HEAD~99 >/dev/null 2>&1
r "git bisect run sh test.sh > ../bisect.log 2>&1"
printf 'перевірок виконано: %s\n' "$(git bisect log | grep -cE '^git bisect (good|bad)')"
r "grep 'is the first bad commit' ../bisect.log | cut -c1-7,41-"
r "git show -s --format=%s \$(git rev-parse refs/bisect/bad)"
git bisect reset >/dev/null 2>&1
