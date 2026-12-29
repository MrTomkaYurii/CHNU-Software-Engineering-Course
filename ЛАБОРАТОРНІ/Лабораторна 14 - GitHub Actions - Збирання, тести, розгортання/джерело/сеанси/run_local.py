# -*- coding: utf-8 -*-
"""Кроки 4, 6, 9, 12: те, що студент виконує у своєму PowerShell. Копія рішення в /tmp/try14."""
import sys
from runner import session
C = '/tmp/try14'
S = {
'locks': '''
! cd /tmp/try14; [ -d .git ] || git clone -q /srv/git/shop.git .; git checkout -q -- .; git rm -q --cached $(git ls-files "*packages.lock.json"); git -c user.name=t -c user.email=t@t commit -qm x; find . -name packages.lock.json -delete
> dotnet restore
> git status --short
> dotnet restore --locked-mode
''',
'nu1004': '''
! cd /tmp/try14; git checkout -q -- .; dotnet restore -v q >/dev/null; git add -A; git -c user.name=t -c user.email=t@t commit -qm y; sed -i 's/Extensions" Version="12.2.0"/Extensions" Version="12.1.1"/' src/Shop.Application/Shop.Application.csproj; git diff --stat | grep -q csproj
>> dotnet restore --locked-mode ~ src/Shop.Application/.*NU1004|failed
! cd /tmp/try14; git checkout -q -- .
''',
'redtest': '''
! cd /tmp/try14; git checkout -q -- .; sed -i 's/FromMinutes(30)/FromMinutes(20)/' src/Shop.Domain/Orders/Order.cs
> dotnet test tests/Shop.Domain.Tests --nologo
! cd /tmp/try14; git checkout -q -- .
''',
'vuln': '''
! cd /tmp/try14; git checkout -q -- .; dotnet restore -v q
> dotnet list package --vulnerable --include-transitive
''',
'badpkg': '''
! cd /tmp/try14; git checkout -q -- .
> dotnet add src/Shop.Api package Newtonsoft.Json --version 12.0.2 | Select-String 'warn|added'
> dotnet list src/Shop.Api package --vulnerable
! cd /tmp/try14; git checkout -q -- .
''',
'label': '''
> docker inspect shop-api:1.9.0 --format '{{json .Config.Labels}}'
''',
}
for n in sys.argv[1:]: session(n, S[n], C, 400 if n == 'nu1004' else 128)
