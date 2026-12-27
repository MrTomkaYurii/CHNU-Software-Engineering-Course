# -*- coding: utf-8 -*-
"""Схеми лабораторної 12. python figs.py  (спільна бібліотека: ЛЕКЦІЇ/_збірка/figlib.py)"""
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
G = [('Знайомство', 'B', 'b', [('1', 'Установити\nDocker'), ('2', 'Перший\nконтейнер'), ('3', 'Життя\nконтейнера')]),
     ('Образ застосунку', 'O', 'o', [('4', 'Перший\nDockerfile'), ('5', 'Два етапи,\nкеш'), ('6', 'Не root,\nздоров\'я')]),
     ('Застосунок із базою', 'G', 'g', [('7', 'Мережа й том\nвручну'), ('8', 'compose.yaml'), ('9', 'Збої\nта дані')]),
     ('Далі від комп\'ютера', 'P', 'p', [('10', 'Нова версія,\nвідкіт'), ('11', 'Публікація\nобразу'), ('12', 'Прибирання')])]
for i, (t, C1, c2, S) in enumerate(G):
    x0 = .1 + (i % 2) * 8.5; y0 = 4.35 - (i // 2) * 4.25
    f.box(x0, y0, 8.3, 3.95, '', c2, r=.1); head(f, x0 + 4.15, y0 + 3.55, t)
    for k, (n, s) in enumerate(S):
        x = x0 + .2 + k * 2.68; f.box(x, y0 + .3, 2.5, 2.75, '', C1); f.text(x + 1.25, y0 + 2.6, 'Крок ' + n, 9.5, False, 'white'); f.text(x + 1.25, y0 + 1.45, s, 10, True, 'white', wrap=2.4)
        if k < 2: f.arrow((x + 2.5, y0 + 1.7), (x + 2.68, y0 + 1.7), NAVY, 1.2, ms=7)
f.save('marshrut')

# 2 віртуальна машина й контейнер
f = F(17, 7.6)
def stack(x, w, rows):
    y = .2
    for t, c, h in rows: f.box(x, y, w, h, t, c, 10); y += h + .08
    return y
head(f, 4.1, 7.3, 'Дві віртуальні машини'); head(f, 12.8, 7.3, 'Два контейнери')
f.box(.2, .2, 7.8, .85, 'Комп\'ютер і його операційна система', 'n'); f.box(.2, 1.13, 7.8, .85, 'Гіпервізор', 'n')
for k in (0, 1):
    x = .2 + k * 3.95; f.box(x, 2.06, 3.85, 4.85, '', 'w'); f.box(x + .15, 2.2, 3.55, 1.75, 'Ціла операційна\nсистема з ядром:\nгігабайти, хвилини', 'o', 9.5); f.box(x + .15, 4.05, 3.55, 1.15, 'Бібліотеки, .NET', 'b', 9.5); f.box(x + .15, 5.3, 3.55, 1.35, ['Застосунок А', 'Застосунок Б'][k], 'B', 10, True)
f.box(8.9, .2, 7.8, .85, 'Комп\'ютер і його операційна система', 'n'); f.box(8.9, 1.13, 7.8, 1.6, 'Docker і ядро Linux, одне на всіх\n(у Windows ядро дає WSL 2)', 'g', 10)
for k in (0, 1):
    x = 8.9 + k * 3.95; f.box(x, 2.81, 3.85, 4.1, '', 'w', dash=True); f.box(x + .15, 2.98, 3.55, 1.75, 'Бібліотеки, .NET:\nсотні мегабайтів,\nсекунди', 'b', 9.5); f.box(x + .15, 4.85, 3.55, 1.8, ['Застосунок А', 'Застосунок Б'][k], 'B', 10, True)
f.save('vm')

# 3 терміни
f = F(17, 7.2)
f.box(.1, 3.3, 2.5, 1.7, 'Dockerfile\nі код', 'n', 10.5, True); f.box(5.2, 3.3, 3.4, 1.7, 'Образ\nshop-api:1.0', 'B', 11, True)
f.arrow((2.6, 4.15), (5.2, 4.15), NAVY, 1.6); mono(f.text(3.9, 4.5, 'docker build', 8.5, True, NAVY)); f.text(6.9, 5.35, 'незмінний, з шарів', 9.5, color=GR)
for y, n, p in ((5.35, 'контейнер shop', 'власний шар для запису'), (2.95, 'контейнер shop2', 'власний шар для запису'), (.55, 'контейнер shop3', 'власний шар для запису')):
    f.box(12.0, y, 4.9, 1.45, '', 'g'); f.text(14.45, y + .98, n, 10.5, True); f.text(14.45, y + .42, p, 9.5, color=GR)
for y in (6.05, 3.68, 1.28): f.arrow((8.6, 4.15), (12.0, y), GREEN, 1.4)
mono(f.text(10.1, 5.55, 'docker run', 8.5, True, GREEN, bg='white'))
f.box(5.2, .3, 3.4, 1.35, 'Реєстр: ghcr.io,\nDocker Hub', 'p', 9.8, True); f.arrow((6.2, 3.3), (6.2, 1.65), PU, 1.4); f.arrow((7.6, 1.65), (7.6, 3.3), PU, 1.4)
mono(f.text(5.0, 2.2, 'docker push', 8.5, True, PU)); mono(f.text(8.85, 2.2, 'docker pull', 8.5, True, PU)); f.save('terminy')

# 4 шари й кеш
f = F(17, 8.2)
A = [('RUN dotnet publish', '17 с', 'o'), ('COPY . .', 'код змінився', 'o'), ('WORKDIR /src', 'з кешу', 'g'), ('FROM sdk:10.0', 'з кешу', 'g')]
B = [('RUN dotnet publish', '7 с', 'o'), ('COPY src/ src/', 'код змінився', 'o'), ('RUN dotnet restore', 'з кешу', 'g'), ('COPY *.csproj', 'з кешу', 'g'), ('WORKDIR /src', 'з кешу', 'g'), ('FROM sdk:10.0', 'з кешу', 'g')]
for x0, t, rows, s, c in ((.1, 'Спершу весь код', A, 'Повторне збирання: 30 с', 'O'), (8.6, 'Спершу файли проєктів', B, 'Повторне збирання: 10 с', 'G')):
    head(f, x0 + 4.15, 7.85, t); y = 6.75
    for a, b, k in rows:
        f.box(x0, y, 5.5, .72, '', k); mono(f.text(x0 + .2, y + .36, a, 9, ha='left')); f.text(x0 + 6.95, y + .36, b, 9.8, k == 'o', OR if k == 'o' else GREEN); y -= .84
    f.box(x0, .15, 8.3, .85, s, c, 10.5, True)
f.text(4.25, 2.6, 'Шар, що змінився, скидає кеш\nусіх шарів над ним. Тут це\nй завантаження пакетів.', 9.8, color=GR); f.save('shary')

# 5 два етапи
f = F(17, 6.6)
f.box(.1, .9, 7.3, 5.0, '', 'o', dash=True); head(f, 3.75, 5.5, 'Етап build: sdk:10.0'); f.box(.4, 3.35, 3.1, 1.6, 'Початковий\nкод', 'w', 10); f.box(4.0, 3.35, 3.1, 1.6, 'Пакети NuGet,\nкомпілятор', 'w', 10); f.box(.4, 1.2, 6.7, 1.35, 'dotnet publish → тека /app', 'O', 10.5, True); f.arrow((1.95, 3.35), (1.95, 2.57), OR); f.arrow((5.55, 3.35), (5.55, 2.57), OR)
f.box(10.2, .9, 6.7, 5.0, '', 'g'); head(f, 13.55, 5.5, 'Етап final: aspnet:10.0-alpine-extra', size=9.8); f.box(10.5, 3.35, 6.1, 1.6, 'Alpine Linux, ASP.NET Core 10,\nкористувач app', 'w', 10); f.box(10.5, 1.2, 6.1, 1.35, 'Лише файли з /app', 'G', 10.5, True)
f.arrow((7.1, 1.87), (10.5, 1.87), GREEN, 2); mono(f.text(8.8, 2.4, 'COPY --from\n=build', 8.5, True, GREEN))
f.text(3.75, .42, '1,74 ГБ, якби лишити все', 10, color=OR); f.text(13.55, .42, '310 МБ: саме це потрапляє в образ', 10, True, GREEN); f.save('etapy')

# 6 мережа, порти, том
f = F(17, 8.6)
f.box(.1, .1, 16.8, 8.4, '', 'n', r=.1); f.text(.4, 8.1, 'Ваш комп\'ютер', 10.5, True, ha='left'); f.box(.5, 4.35, 3.4, 1.9, 'Браузер\nlocalhost:5080', 'w', 10.5, True)
f.box(5.2, 2.75, 11.4, 5.0, '', 'b', dash=True); f.text(5.5, 7.35, 'Мережа shop_default', 10.5, True, BLUE, ha='left')
f.box(6.1, 4.1, 4.1, 2.5, '', 'B'); f.text(8.15, 5.95, 'api', 12, True, 'white'); f.text(8.15, 5.1, 'Shop.Api слухає 8080', 9.8, color='white'); f.text(8.15, 4.55, 'користувач app', 9.5, color='white')
f.box(12.2, 4.1, 4.1, 2.5, '', 'G'); f.text(14.25, 5.95, 'db', 12, True, 'white'); f.text(14.25, 5.1, 'PostgreSQL слухає 5432', 9.8, color='white'); f.text(14.25, 4.55, 'назовні не відкрито', 9.5, color='white')
f.arrow((3.9, 5.3), (6.1, 5.3), NAVY, 2); f.text(4.55, 5.72, '5080:8080', 9.5, True, NAVY, bg='white'); f.arrow((10.2, 5.3), (12.2, 5.3), NAVY, 2); f.text(11.2, 5.78, 'Host=db', 9.5, True, NAVY)
f.box(12.2, .45, 4.1, 1.35, 'Том shop_db-data', 'O', 10.5, True); f.arrow((14.25, 4.1), (14.25, 1.8), OR, 1.8, style='<|-|>'); f.text(11.9, 2.3, '/var/lib/postgresql', 9.5, color=OR, bg='#EEF1F4')
f.box(.5, .45, 10.6, 1.35, 'Усередині api адреса localhost означає сам api, а не комп\'ютер.\nКонтейнери знаходять один одного за назвою служби.', 'w', 9.8); f.save('merezha')

# 7 порядок запуску
f = F(17, 5.9)
def lane(y, n, parts):
    f.text(.15, y + .45, n, 11, True, ha='left')
    for a, b, t, c in parts: f.box(1.6 + a, y, b - a, .9, t, c, 9.8, c in 'BGO')
lane(4.2, 'db', [(0, 4.2, 'starting: перший запуск', 'o'), (4.25, 15.2, 'healthy: приймає з\'єднання', 'G')]); lane(2.1, 'api', [(0, 4.2, 'Created: чекає', 'n'), (4.25, 9.4, 'starting: створює таблиці', 'o'), (9.45, 15.2, 'healthy: /health/ready дає 200', 'G')])
f.arrow((5.83, 4.2), (5.83, 3.0), GREEN, 1.8); f.text(6.05, 3.58, 'depends_on: service_healthy', 9.8, True, GREEN, ha='left')
f.arrow((11.03, 2.1), (11.03, 1.25), NAVY, 1.6); f.box(8.2, .25, 8.6, 1.0, 'docker compose up --wait повертає керування', 'N', 10, True); f.arrow((1.6, 5.5), (16.8, 5.5), GR, 1.1); f.text(16.5, 5.72, 'час', 9.5, color=GR); f.save('zapusk')

# 8 публікація
f = F(17, 5.8)
f.box(.1, 2.0, 3.9, 2.6, '', 'b'); f.text(2.05, 4.1, 'Ваш комп\'ютер', 10.5, True); f.text(2.05, 3.05, 'shop-api:1.0\nзібрано й перевірено\nsmoke.ps1', 9.8)
f.box(6.4, 2.0, 4.2, 2.6, '', 'P'); f.text(8.5, 4.1, 'ghcr.io', 11.5, True, 'white'); f.text(8.5, 3.05, 'ваш-логін/shop-api\nтеги 1.0, 1.1', 10, color='white')
f.arrow((4.0, 3.3), (6.4, 3.3), NAVY, 2); f.text(5.2, 3.95, 'login\ntag, push', 9.5, True, NAVY)
for y, t, c in ((4.0, 'Напарник: compose pull', 'g'), (2.5, 'ЛР 13: Kubernetes', 'g'), (1.0, 'ЛР 14: GitHub Actions', 'o')): f.box(12.6, y, 4.3, 1.15, t, c, 10)
f.arrow((10.6, 3.6), (12.6, 4.55), GREEN, 1.5); f.arrow((10.6, 3.1), (12.6, 3.07), GREEN, 1.5); f.arrow((12.6, 1.55), (10.6, 2.4), OR, 1.5); f.text(11.0, 1.35, 'публікує\nзамість вас', 9.5, color=OR)
f.text(5.2, .75, 'Один раз зібраний образ далі не перебудовують:\nусюди працює той самий, що пройшов перевірку.', 9.8, color=GR); f.save('publish')

# місця для знімків
def place(n, what, see, h=6.2):
    f = F(16, h); f.box(.15, .15, 15.7, h - .3, '', 'n', dash=True, r=.1); f.text(8, h - .85, f'МІСЦЕ ДЛЯ ЗНІМКА {n}', 13, True, NAVY); f.text(8, h - 1.75, what, 11, True); f.text(8, (h - 2.2) / 2 + .1, see, 10.5, color=GR); f.save(f'znimok{n}')
place(1, 'Docker Desktop після першого запуску', 'Видно: унизу ліворуч «Engine running»,\nпорожній розділ Containers, версію Docker Desktop.\nОблікового запису Docker Hub на знімку не показуйте.')
place(2, 'Docker Desktop: Settings → General', 'Видно: вибраний рушій WSL 2.')
place(3, 'Docker Desktop: розділ Containers', 'Видно: групу shop із двома контейнерами, обидва працюють,\nпорт 5080:8080 біля api.')
place(4, 'GitHub: створення токена', 'Видно: Tokens (classic), строк дії 30 days або менше,\nпозначено write:packages.\nСамого токена на знімку бути не повинно.')
place(5, 'GitHub: сторінка пакета shop-api', 'Видно: тег 1.0, назву пакета, позначку Public,\nзв\'язок із репозиторієм.')
print('\n'.join(L.BAD) or 'рисунки без зауважень')
