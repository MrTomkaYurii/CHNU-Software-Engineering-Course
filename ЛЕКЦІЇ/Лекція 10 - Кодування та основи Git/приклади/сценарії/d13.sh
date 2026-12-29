start; git init -q
say "Прайс на 5000 рядків, 200 комітів, у кожному змінено один рядок."
awk 'BEGIN{for(c=1;c<=200;c++){printf "commit refs/heads/main\ncommitter Olena <olena@example.com> %d +0200\ndata <<X\nprice %d\nX\n",1793606460+c*60,c;
  p[(c*37)%5000+1]=c; printf "M 100644 inline price.csv\ndata <<EOF_P\n"; for(i=1;i<=5000;i++) printf "%d;товар-%d;%d\n",i,(i*7919)%100003,100+(i*31)%900+p[i]; print "EOF_P"}}' > ../in.txt
git -c fastimport.unpackLimit=100000 fast-import --quiet < ../in.txt; git reset -q --hard
printf 'один файл: %s КБ, двісті версій разом: %s КБ\n' $(( $(wc -c < price.csv)/1024 )) $(( $(wc -c < price.csv)*200/1024 ))
say "Кожну версію збережено окремим стиснутим об'єктом."
r "git count-objects -v | grep -E '^(count|size):'"
say "Пакування: схожі об'єкти зберігають як різниці."
r "git gc --quiet"
r "git count-objects -v | grep -E '^(in-pack|size-pack):'"
