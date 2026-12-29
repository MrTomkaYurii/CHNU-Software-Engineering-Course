# -*- coding: utf-8 -*-
"""Схеми лабораторної 11. Запуск: python figs.py (результат у теці «рисунки»)."""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.join(H, '..', '..')
sys.path.insert(0, os.path.join(LAB, '..', '..', 'ЛЕКЦІЇ', '_збірка'))
import figlib as L
from figlib import *
import logging; logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
plt.rcParams['font.family'] = ['Arial', 'Liberation Sans', 'DejaVu Sans']
L.OUT = os.path.join(LAB, 'рисунки')

# ---------- 1. Де живуть локатори ----------
f = F(17, 8.6)
f.text(3.6, 8.2, 'Було: лабораторна 10', 10.6, True, color=NAVY); f.text(12.4, 8.2, 'Стане: Page Object', 10.6, True, color=NAVY)
for i, t in enumerate(('OrderTests', 'IssueTests', 'DefectTests')):
    f.box(.2 + i * 2.35, 5.7, 2.15, 1.6, t + '\nдії, локатори,\nочікування', 'o', 8.6)
    f.arrow((1.28 + i * 2.35, 5.7), (1.28 + i * 2.35, 2.3))
f.box(.2, 1.0, 6.85, 1.3, 'Сторінки застосунку', 'n', 10, True)
f.text(3.6, 3.9, 'Назву кнопки змінено:\nшукаємо в усіх класах', 9.4, color=OR, bg='white')
for i, t in enumerate(('OrderTests', 'IssueTests', 'DefectTests')):
    f.box(8.3 + i * 2.9, 6.5, 2.6, 1.0, t, 'g', 9.4, True)
for x, t in ((8.3, 'CatalogPage\nCartRow'), (11.2, 'OrderPage\nBankFrame'), (14.1, 'StaffPage\nStaffRow')):
    f.box(x, 3.9, 2.6, 1.3, t, 'b', 9.6, True); f.arrow((x + 1.3, 3.9), (x + 1.3, 2.3))
for a, b in ((9.6, 9.6), (9.6, 12.3), (12.5, 15.4), (15.4, 9.8), (15.6, 15.6)): f.arrow((a, 6.5), (b, 5.2), lw=1.0)
f.box(8.3, 1.0, 8.4, 1.3, 'Сторінки застосунку', 'n', 10, True)
f.text(12.4, 3.1, 'Назву кнопки змінено: один рядок в одному класі', 9.4, color=GREEN, bg='white')
f.text(8.5, .4, 'Тест каже, що робить людина. Клас сторінки знає, як це зробити й чого дочекатися.', 9.8, color=GR)
f.save('shary')

# ---------- 2. Умова, що справдилася зарано ----------
f = F(17, 8.4); x0, x1 = 4.4, 16.6
f.text(.1, 6.75, 'Що на екрані', 10, True, ha='left')
f.box(x0, 6.2, 6.2, 1.1, 'рядки магазину № 1: «немає»', 'o', 10); f.box(10.7, 6.2, 5.9, 1.1, 'рядки магазину № 2: «є»', 'g', 10)
f.line([5.6, 5.6], [.9, 7.8], BLUE, 1.6, True, z=1); f.text(5.6, 8.05, 'вибрано № 2', 9.6, True, color=BLUE)
f.line([10.65, 10.65], [.9, 7.8], GREEN, 1.6, True, z=1); f.text(10.65, 8.05, 'сервер відповів', 9.6, True, color=GREEN)
f.text(.1, 4.55, 'Умова 1: рядок\nтовару видимий', 10, True, ha='left'); f.box(5.75, 4.1, .95, .9, 'так', 'O', 9.4, pad=.02)
f.text(6.95, 4.55, 'читаємо «немає»: тест упав', 9.8, ha='left', color=OR, bg='white')
f.text(.1, 2.35, 'Умова 2: старий\nрядок зник', 10, True, ha='left')
for i in range(4): f.box(5.75 + i * 1.2, 1.9, 1.0, .9, 'ще ні', 'b', 9, pad=.02)
f.box(10.8, 1.9, .95, .9, 'так', 'G', 9.4, pad=.02); f.text(12.0, 2.35, 'читаємо «є»: пройшов', 9.8, ha='left', color=GREEN)
f.text(8.5, .4, 'На швидкому сервері проміжок між лініями займає кілька мілісекунд, тому умова 1 здебільшого сходить із рук.', 9.2, color=GR)
f.save('umova')

# ---------- 3. Від прогону до звіту ----------
f = F(17, 7.6)
f.box(.2, 4.9, 3.0, 1.6, 'ui.ps1\nзбирає, запускає', 'p', 9.8, True)
f.box(4.4, 5.8, 3.3, 1.3, 'dotnet test\nBROWSER=chrome', 'b', 9.4); f.box(4.4, 4.0, 3.3, 1.3, 'dotnet test\nBROWSER=firefox', 'b', 9.4)
f.arrow((3.2, 5.9), (4.4, 6.4)); f.arrow((3.2, 5.5), (4.4, 4.7))
f.box(8.9, 3.4, 4.4, 4.0, '', 'n'); f.text(11.1, 7.0, 'TestResults/ui', 10, True, color=NAVY)
f.box(9.2, 5.6, 3.8, 1.0, 'results.trx\nкроки, причина, час', 'w', 8.8); f.box(9.2, 3.7, 3.8, 1.6, 'лише після падіння:\nscreenshot.png\npage.html, console.txt', 'o', 8.8)
f.arrow((7.7, 6.4), (8.9, 6.1)); f.arrow((7.7, 4.7), (8.9, 4.7))
f.box(14.4, 4.9, 2.4, 1.6, 'report.html', 'g', 10, True); f.arrow((13.3, 5.7), (14.4, 5.7)); f.text(15.6, 4.4, 'report.ps1', 9.2, color=GR)
f.box(4.4, 1.2, 8.9, 1.3, 'Код завершення: 0, якщо все зелене, інакше не 0', 'n', 10)
f.path([(1.7, 4.9), (1.7, 1.85), (4.4, 1.85)])
f.text(8.5, .5, 'Людина читає report.html, а сервер складання (лабораторна 14) дивиться лише на код завершення.', 9.6, color=GR)
f.save('potik')
print('\n'.join(BAD) or 'зауважень немає')
