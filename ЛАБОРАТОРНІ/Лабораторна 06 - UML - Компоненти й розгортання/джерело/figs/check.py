# -*- coding: utf-8 -*-
"""Звірка рисунків прикладу з кодом «Системи замовлень».
python check.py ШЛЯХ/код [ШЛЯХ/compose.yaml]     код: тека «код» лабораторної 8, compose.yaml: лабораторна 12"""
import re, sys, os, glob
import pryklad as P
K = sys.argv[1]; rd = lambda p: open(p, encoding='utf-8-sig').read(); bad = 0
def ok(name, a, b):
    global bad; bad += a != b; print('збігається ' if a == b else 'РОЗБІЖНІСТЬ', name, '' if a == b else f'\n   рисунок: {a}\n   код:     {b}')
prj = [os.path.basename(p)[:-7] for p in glob.glob(K + '/src/*/*.csproj')]
code = {p: '\n'.join(rd(f) for f in glob.glob(f'{K}/src/{p}/**/*.cs', recursive=True) if '/obj/' not in f and '/bin/' not in f) for p in prj}
ok('проєкти', sorted({x for r in P.REFS for x in r}), sorted(prj))
refs = sorted((p, re.sub(r'.*[\\/]', '', m)[:-7]) for p in prj for m in re.findall(r'ProjectReference Include="([^"]+)"', rd(f'{K}/src/{p}/{p}.csproj')))
ok('посилання між проєктами', sorted(P.REFS), refs)
use = sorted({(p, q) for p in prj for q in prj if p != q and f'using {q}' in code[p]} - set(refs))
ok('залежності через посередника', sorted(P.THRU), use)
ports = sorted(re.findall(r'public interface (I\w+)', code['Shop.Application'])); ok('порти оголошено в Shop.Application', sorted(n for _, L in P.PORTY for n, _ in L), ports)
di = {i: c for i, c in re.findall(r'Add(?:Scoped|Singleton|Transient)<(I\w+), (\w+)>\(\)', code['Shop.Infrastructure'])}
di.update(re.findall(r'Add\w+<(I\w+)>\(sp => sp\.GetRequiredService<(\w+)>\(\)\)', code['Shop.Infrastructure'])); ok('хто виконує порти', {n: k for _, L in P.PORTY for n, k in L}, di)
ok('Program.cs єдиний знає Shop.Infrastructure', ['Program.cs'], [os.path.basename(f) for f in glob.glob(K + '/src/Shop.Api/**/*.cs', recursive=True) if '/obj/' not in f and 'using Shop.Infrastructure' in rd(f)])
print('команд і запитів за ISender:', len(re.findall(r'record \w+(?:Command|Query)\b', code['Shop.Application'])))
if len(sys.argv) > 2:
    c = rd(sys.argv[2]); ok('служби compose', ['api', 'db'], re.findall(r'(?m)^  (\w+):\n    (?:build|image)', c)); ok('порти compose', ('5080', '8080'), re.search(r'(\d+)\}:(\d+)"', c).groups()); ok('порт бази назовні закрито', False, '5432:' in c); ok('том бази', True, 'db-data:/var/lib/postgresql' in c); ok('образи', (True, True), ('shop-api' in c and ':-1.0' in c, 'postgres:18' in c))
sys.exit(bad)
