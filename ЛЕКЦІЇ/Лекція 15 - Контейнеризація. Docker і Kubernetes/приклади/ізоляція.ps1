. "$PSScriptRoot\спільне.ps1"; Need-Docker
Title 'Ядро одне на всіх, а дистрибутиви різні'
docker run --rm alpine:3.22 sh -c 'uname -r; grep PRETTY /etc/os-release'
docker run --rm postgres:18-alpine sh -c 'uname -r; hostname'
Title 'Той самий процес зсередини й ззовні'
docker run -d --name lec15 alpine:3.22 sleep 300 | Out-Null
docker exec lec15 ps
"PID на хості: $(docker inspect -f '{{.State.Pid}}' lec15)"
docker rm -f lec15 | Out-Null
Title 'Обмеження: cgroups'
docker run --rm --memory 128m --cpus 0.5 alpine:3.22 sh -c 'cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/cpu.max'
Title 'Коди виходу'
$cases = @(@('true'), @('sh', '-c', 'exit 3'), @('nosuch'), @('/etc/passwd'), @('tail', '/dev/zero'))
foreach ($c in $cases) { docker run --rm --memory 32m --memory-swap 32m alpine:3.22 @c *> $null; "{0,4}  {1}" -f $LASTEXITCODE, ($c -join ' ') }
Title 'Файли зникають разом із контейнером, у томі лишаються'
docker run --rm alpine:3.22 sh -c 'echo важливе > /data.txt'
docker run --rm alpine:3.22 sh -c 'cat /data.txt 2>&1'
docker volume create lec15 | Out-Null
docker run --rm -v lec15:/d alpine:3.22 sh -c 'echo важливе > /d/data.txt'
docker run --rm -v lec15:/d alpine:3.22 cat /d/data.txt
docker volume rm lec15 | Out-Null
Title 'Секрет, видалений наступною інструкцією, лишається в шарі'
$dir = Join-Path $temp 'секрет'; New-Item -ItemType Directory -Force $dir | Out-Null
[IO.File]::WriteAllText("$dir\key.txt", 'token-12345')
[IO.File]::WriteAllText("$dir\Dockerfile", "FROM alpine:3.22`nCOPY key.txt /key.txt`nRUN rm /key.txt`n")
docker build -q -t lec15-leak $dir | Out-Null
docker run --rm lec15-leak sh -c 'ls /key.txt 2>&1'
docker save lec15-leak -o "$dir\образ.tar"; tar -xf "$dir\образ.tar" -C $dir
foreach ($b in Get-ChildItem "$dir\blobs\sha256") { if ((tar -tf $b.FullName 2>$null) -contains 'key.txt') { "у шарі $($b.Name.Substring(0,12)): $(tar -xOf $b.FullName key.txt)" } }
docker rmi lec15-leak | Out-Null; Remove-Item $dir -Recurse -Force
