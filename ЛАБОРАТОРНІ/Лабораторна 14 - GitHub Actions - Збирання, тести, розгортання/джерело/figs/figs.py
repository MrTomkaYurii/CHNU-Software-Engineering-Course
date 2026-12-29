# -*- coding: utf-8 -*-
"""Схеми лабораторної 14. python figs.py  (спільна бібліотека: ЛЕКЦІЇ/_збірка/figlib.py)"""
import sys, os
H = os.path.dirname(os.path.realpath(__file__)); R = os.path.join(H, *['..'] * 4)
sys.path.insert(0, os.path.join(R, 'ЛЕКЦІЇ', '_збірка'))
import figlib as L; from figlib import *
plt.rcParams['font.family'] = ['Arial', 'Liberation Sans']; L.OUT = os.path.join(H, '..', '..', 'рисунки'); os.makedirs(L.OUT, exist_ok=True)
MONO = ['Liberation Mono']
def mono(o): o.set_family(MONO); return o
def head(f, x, y, t, col=NAVY, size=10.5, **k): return f.text(x, y, t, size, True, col, **k)

# 1 маршрут
f = F(17, 8.4)
G = [('Початок', 'B', 'b', [('1', 'Репозиторій\nна GitHub'), ('2', 'Перший\nworkflow'), ('3', 'Дані, секрети,\nартефакти')]),
     ('Перевірки', 'O', 'o', [('4', 'Тести\nй покриття'), ('5', 'Newman\nі браузер'), ('6', 'Образ')]),
     ('До дозволу', 'G', 'g', [('7', 'Ворота\nгілки main'), ('8', 'Середовища\nй секрети'), ('9', 'Приймання\nй публікація')]),
     ('Робоче середовище', 'P', 'p', [('10', 'Дозвіл\nі розгортання'), ('11', 'Збій\nі відкат'), ('12', 'Безпека')])]
for i, (t, C1, c2, S) in enumerate(G):
    x0 = .1 + (i % 2) * 8.5; y0 = 4.35 - (i // 2) * 4.25
    f.box(x0, y0, 8.3, 3.95, '', c2, r=.1); head(f, x0 + 4.15, y0 + 3.55, t)
    for k, (n, s) in enumerate(S):
        x = x0 + .2 + k * 2.68; f.box(x, y0 + .3, 2.5, 2.75, '', C1); f.text(x + 1.25, y0 + 2.6, 'Крок ' + n, 9.5, False, 'white'); f.text(x + 1.25, y0 + 1.45, s, 9.6, True, 'white')
        if k < 2: f.arrow((x + 2.5, y0 + 1.7), (x + 2.68, y0 + 1.7), NAVY, 1.2, ms=7)
f.save('marshrut')

# 2 з чого складається workflow
f = F(17, 9.0)
f.box(.1, 6.9, 3.6, 1.9, 'Подія\npush, pull_request,\nкнопка, розклад', 'O', 10, True); f.arrow((3.7, 7.85), (4.6, 7.85), NAVY, 1.8)
f.box(4.6, .1, 12.3, 8.8, '', 'n', r=.1); f.text(4.9, 8.45, 'Workflow: файл .github/workflows/ci.yml', 10.5, True, NAVY, ha='left')
for x, t, S in ((4.9, 'Завдання tests', ['uses: actions/checkout', 'uses: ./.github/actions/dotnet', 'run: ./scripts/coverage.ps1', 'uses: actions/upload-artifact']), (11.05, 'Завдання image', ['uses: actions/checkout', 'run: docker build …', 'run: ./smoke.ps1', 'uses: actions/upload-artifact'])):
    f.box(x, 1.75, 5.6, 6.1, '', 'b', r=.1); f.text(x + 2.8, 7.4, t, 10.5, True, BLUE)
    for k, s in enumerate(S):
        f.box(x + .25, 5.85 - k * 1.25, 5.1, 1.0, '', 'w'); mono(f.text(x + 2.8, 6.35 - k * 1.25, s, 7.4, True, INK))
    f.text(x + 2.8, 1.88 + .0, '', 9)
f.box(4.9, .35, 5.6, 1.1, 'Машина 1: ubuntu-24.04', 'g', 10, True); f.box(11.05, .35, 5.6, 1.1, 'Машина 2: ubuntu-24.04', 'g', 10, True)
f.arrow((7.7, 1.75), (7.7, 1.45), GREEN, 1.4, ms=8); f.arrow((13.85, 1.75), (13.85, 1.45), GREEN, 1.4, ms=8)
f.box(.1, 3.7, 3.6, 2.2, 'uses: готова дія\nrun: ваша команда', 'w', 10); f.box(.1, .35, 3.6, 2.6, 'Машини не бачать\nфайлів одна одної.\nФайли передають\nартефактами', 'w', 10)
f.save('skladovi')

# 3 конвеєр
f = F(17, 10.6)
f.box(.1, 5.05, 16.8, 5.45, '', 'b', r=.08); f.text(.4, 10.1, 'На кожен запит до main', 10.5, True, BLUE, ha='left')
f.box(.1, .1, 16.8, 4.7, '', 'g', r=.08); f.text(.4, 4.4, 'Лише після злиття в main', 10.5, True, GREEN, ha='left')
Y = 5.4; A = [('Тести\nй покриття', 'tests'), ('Колекція\nNewman', 'api'), ('Тести\nв браузері', 'ui'), ('Образ', 'image')]
for i, (t, n) in enumerate(A):
    x = .4 + i * 2.85; f.box(x, 7.4, 2.6, 2.1, t, 'B', 10.5, True); mono(f.text(x + 1.3, 7.68, n, 8.5, False, 'white')); f.arrow((x + 1.3, 7.4), (x + 1.3, 6.95), NAVY, 1.4, style='-')
f.arrow((1.7, 6.95), (10.25, 6.95), NAVY, 1.4, style='-'); f.arrow((6.0, 6.95), (6.0, 6.4), NAVY, 1.6)
f.box(3.6, 5.25, 4.8, 1.15, 'Дозвіл на злиття (gate)', 'O', 10.5, True); f.box(12.0, 5.55, 4.6, 3.95, 'Правило гілки main\nвимагає саме цього\nзавдання. Червоне:\nкнопка Merge\nне працює', 'w', 10.2)
f.arrow((8.4, 5.8), (12.0, 6.4), OR, 1.6)
f.arrow((6.0, 5.25), (6.0, 4.75), NAVY, 1.4, style='-'); f.path([(6.0, 4.75), (6.0, 4.1), (2.2, 4.1), (2.2, 3.55)], NAVY, 1.6)
B = [('Приймальне\nсередовище', 'staging', 'G'), ('Публікація\nв GHCR', 'publish', 'G'), ('Дозвіл\nлюдини', 'environment', 'P'), ('Запис версії\nв гілку\nproduction', 'production', 'G')]
for i, (t, n, c) in enumerate(B):
    x = .4 + i * 4.2; f.box(x, 1.3, 3.6, 2.25, '', c); f.text(x + 1.8, 2.65, t, 10.5, True, 'white'); mono(f.text(x + 1.8, 1.6, n, 8.5, False, 'white'))
    if i < 3: f.arrow((x + 3.6, 2.4), (x + 4.2, 2.4), NAVY, 1.8)
f.text(8.5, .65, 'Файл образу всюди той самий: удруге його не збирають', 10, True, NAVY)
f.save('konveier')

# 4 від коміту до кластера
f = F(17, 8.8)
f.box(.1, .1, 10.4, 8.6, '', 'n', r=.08); f.text(.4, 8.3, 'GitHub', 11, True, NAVY, ha='left'); f.box(11.3, .1, 5.6, 8.6, '', 'g', r=.08); f.text(11.6, 8.3, 'Ваш комп\'ютер', 11, True, GREEN, ha='left')
f.box(.4, 5.6, 2.9, 2.0, 'Гілка main\nкод і маніфести', 'B', 10, True); f.box(4.0, 5.6, 2.9, 2.0, 'Конвеєр\nCI', 'O', 10.5, True); f.box(7.4, 5.6, 2.9, 2.0, 'Реєстр ghcr.io\nобраз 1.7.0', 'B', 10, True)
f.arrow((3.3, 6.6), (4.0, 6.6), NAVY, 1.8); f.arrow((6.9, 6.6), (7.4, 6.6), NAVY, 1.8)
f.box(4.0, 3.3, 2.9, 1.3, 'Дозвіл людини', 'P', 10.5, True); f.arrow((5.45, 5.6), (5.45, 4.6), NAVY, 1.8); f.arrow((5.45, 3.3), (5.45, 2.4), NAVY, 1.8)
f.box(2.6, .5, 5.7, 1.9, 'Гілка production\nk8s/*.yaml з образом 1.7.0@sha256:…', 'B', 10, True)
f.box(11.7, .5, 4.8, 1.9, 'agent.ps1\nщо 30 секунд питає гілку', 'G', 10, True); f.box(11.7, 5.6, 4.8, 2.0, 'Кластер tspp\nпростір shop', 'G', 10.5, True)
f.arrow((11.7, 1.45), (8.3, 1.45), GREEN, 2.2); f.text(9.35, 1.85, 'git fetch', 9.5, True, GREEN)
f.arrow((14.1, 2.4), (14.1, 5.6), GREEN, 2.2); mono(f.text(14.3, 4.0, 'kubectl\napply', 9, True, GREEN, ha='left'))
f.arrow((11.7, 6.6), (10.3, 6.6), GREEN, 2.2); f.text(10.95, 7.0, 'pull', 9.5, True, GREEN)
f.save('shliakh')

# 5 навіщо gate
f = F(17, 7.2)
for x, t, c, S, res, rc in ((.1, 'Звичайне завдання після перевірок', 'r' if 'r' in getattr(L, 'C', {}) else 'o', [('tests: невдача', 'P'), ('gate: пропущено', 'w')], 'GitHub вважає пропущене успішним:\nзлиття дозволено', 'P'),
                        (8.65, 'Наше: if: always()', 'g', [('tests: невдача', 'P'), ('gate: невдача', 'P')], 'gate виконався й сам прочитав\nрезультати: злиття заборонено', 'G')):
    f.box(x, .1, 8.25, 7.0, '', 'n', r=.08); f.text(x + 4.1, 6.65, t, 10.8, True, NAVY)
    f.box(x + 1.7, 4.75, 4.8, 1.2, S[0][0], S[0][1], 10.5, True); f.arrow((x + 4.1, 4.75), (x + 4.1, 4.1), NAVY, 1.6); f.box(x + 1.7, 2.9, 4.8, 1.2, S[1][0], S[1][1], 10.5, True, dash=S[1][1] == 'w'); f.arrow((x + 4.1, 2.9), (x + 4.1, 2.2), NAVY, 1.6)
    f.box(x + .3, .45, 7.65, 1.75, res, rc, 10.5, True)
f.save('gate')

# 6 дві невдачі, два повернення
f = F(17, 8.6)
for y, t, c, S in ((4.55, 'Нова версія не стає готовою', 'o', [('agent.ps1\nзастосував 1.8.0', 'w'), ('За 120 с жодної\nготової нової копії', 'O'), ('rollout undo:\nстарі копії не\nпереставали працювати', 'G'), ('Виправити причину,\nповторити', 'B')]),
                   (.15, 'Нова версія готова, але погана', 'p', [('agent.ps1\nзастосував 1.9.0', 'w'), ('Усі перевірки зелені,\nскаржаться покупці', 'P'), ('Людина: Run workflow,\nверсія 1.8.0,\nдозвіл', 'G'), ('git revert у main,\nінакше наступне злиття\nповерне ваду', 'B')])):
    f.box(.1, y, 16.8, 4.2, '', c, r=.08); f.text(.4, y + 3.75, t, 11, True, NAVY, ha='left')
    for i, (s, k) in enumerate(S):
        x = .35 + i * 4.18; f.box(x, y + .4, 3.75, 2.75, s, k, 9.8, True)
        if i < 3: f.arrow((x + 3.75, y + 1.77), (x + 4.18, y + 1.77), NAVY, 1.8)
f.save('vidkat')

# місця для знімків
def place(n, what, see, h=6.2):
    f = F(16, h); f.box(.15, .15, 15.7, h - .3, '', 'n', dash=True, r=.1); f.text(8, h - .85, f'МІСЦЕ ДЛЯ ЗНІМКА {n}', 13, True, NAVY); f.text(8, h - 1.75, what, 11, True); f.text(8, (h - 2.2) / 2 + .1, see, 10.5, color=GR); f.save(f'znimok{n}')
place(1, 'Запит із червоним завданням «Дозвіл на злиття»', 'Видно: перелік перевірок під запитом, червоні рядки tests і gate,\nнапис Merging is blocked, кнопка злиття неактивна.')
place(2, 'Settings → Environments → production', 'Видно: Required reviewers з логіном, знятий прапорець\nAllow administrators to bypass, гілка main\nу розділі Deployment branches and tags.')
place(3, 'Запуск CI, який чекає на дозвіл', 'Видно: граф завдань, жовтий стан Waiting біля\n«Робоче середовище» і відкрите вікно Review deployments\nз кнопками Reject та Approve and deploy.')
place(4, 'Пакет shop-api на GitHub', 'Видно: сторінку Packages → shop-api, тег 1.N.0, позначку Public,\nпосилання на репозиторій.')
print('\n'.join(L.BAD) or 'рисунки без зауважень')
