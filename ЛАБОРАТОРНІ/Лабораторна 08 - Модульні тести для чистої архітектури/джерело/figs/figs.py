# -*- coding: utf-8 -*-
"""Схеми лабораторної 8. Запуск: python figs.py (результат у теці «рисунки»)."""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.join(H, '..', '..')
sys.path.insert(0, os.path.join(LAB, '..', '..', 'ЛЕКЦІЇ', '_збірка'))
import figlib as L
from figlib import *
import logging; logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
plt.rcParams['font.family'] = ['Arial', 'Liberation Sans', 'DejaVu Sans']
L.OUT = os.path.join(LAB, 'рисунки')

# ---------- 1. Шари й тести ----------
f = F(17, 9.6)
f.text(4.3, 9.25, 'Застосунок', 11.5, True); f.text(13.0, 9.25, 'Чим перевіряємо', 11.5, True)
rows = [('Shop.Api', 'контролери, коди HTTP, корінь збирання', 'n', 7.35, 'Shop.Api.Tests', 'дублер ISender; крок 10'),
        ('Shop.Infrastructure', 'база, банк, листи, токени', 'o', 5.15, 'лабораторна 9', 'інтеграційні тести зі справжньою базою'),
        ('Shop.Application', 'команди, запити, порти, конвеєр', 'b', 2.95, 'Shop.Application.Tests', 'дублери портів (Moq), фальшивий час; кроки 7–9'),
        ('Shop.Domain', 'правила: стани, межі, гроші', 'g', .75, 'Shop.Domain.Tests', 'без жодного дублера; кроки 2–6')]
for n, d, c, y, t, h in rows:
    f.box(1.0, y, 6.6, 1.45, '', c); f.text(4.3, y + .98, n, 11, True); f.text(4.3, y + .42, d, 9.6)
    f.box(9.6, y, 6.8, 1.45, '', 'w', dash=t.startswith('лаб')); f.text(13.0, y + .98, t, 11, True, color=NAVY); f.text(13.0, y + .42, h, 9.6, wrap=6.5)
    f.arrow((9.6, y + .72), (7.6, y + .72), GR, 1.2, True)
f.arrow((4.3, 7.35), (4.3, 6.6)); f.arrow((4.3, 5.15), (4.3, 4.4)); f.arrow((4.3, 2.95), (4.3, 2.2))
f.path([(1.0, 8.05), (.45, 8.05), (.45, 3.7), (1.0, 3.7)])
f.text(8.5, .3, 'Суцільні стрілки: хто на кого посилається. Shop.ArchitectureTests стежить, щоб вони йшли лише донизу.', 9.2, color=GR)
f.save('shary')

# ---------- 2. Обробник і порти ----------
f = F(17, 8.4)
f.box(.3, 3.3, 3.5, 1.7, 'Тест:\nкоманда\nConfirmPayment', 'w', 10.3)
f.box(5.4, 2.6, 5.4, 3.1, '', 'b'); f.text(8.1, 5.2, 'ConfirmPaymentHandler', 11, True); f.text(8.1, 4.75, 'те, що перевіряємо (sut)', 9.6, color=GR)
f.box(5.75, 3.75, 4.7, .65, 'PickupCodes: справжній', 'g', 10); f.box(5.75, 2.9, 4.7, .65, 'Order: справжній', 'g', 10)
f.arrow((3.8, 4.15), (5.4, 4.15))
P = [('IOrderRepository', 'заглушка: дає замовлення', 7.2), ('IPickupCodeSource', 'заглушка: дає код 0427', 5.8), ('TimeProvider', 'фальшивий годинник', 4.4), ('IPaymentGateway', 'макет: чи повернули кошти', 3.0), ('INotifier', 'макет: чи надіслали лист', 1.6), ('IUnitOfWork', 'макет: чи збережено', .2)]
for i, (n, d, y) in enumerate(P):
    f.box(12.1, y, 4.7, 1.1, '', 'p' if i < 3 else 'o'); f.text(14.45, y + .74, n, 10.3, True); f.text(14.45, y + .32, d, 9.2, wrap=4.6)
    a, b = (10.8, 5.4 - i * .5), (12.1, y + .55); f.arrow(*((b, a) if i < 3 else (a, b)), col=INK, lw=1.1)
f.text(2.05, 1.6, 'Фіолетові дають дані,\nїх налаштовує Setup.\nПомаранчеві дістають\nвиклик, його перевіряє\nVerify.', 9.8, color=INK)
f.save('porty')

# ---------- 3. Автомат ----------
f = F(17, 8.6)
S = {'Placed': (1.0, 5.6, 'Placed\nоформлене', 'b'), 'Paid': (6.0, 5.6, 'Paid\nоплачене', 'g'), 'Ready': (11.0, 5.6, 'Ready\nготове', 'g'), 'Issued': (11.0, 1.2, 'Issued\nвидане', 'n'), 'Cancelled': (3.5, 1.2, 'Cancelled\nскасоване', 'o')}
for k, (x, y, t, c) in S.items(): f.box(x, y, 2.9, 1.4, t, c, 10.8, True, r=.3)
f.a.add_patch(Circle((.45, 7.6), .14, fc=INK)); f.path([(.6, 7.6), (2.45, 7.6), (2.45, 7.0)]); f.text(1.35, 7.95, 'Place', 10)
f.arrow((3.9, 6.3), (6.0, 6.3)); f.text(4.95, 6.95, 'оплату\nприйнято', 9.8)
f.arrow((8.9, 6.3), (11.0, 6.3)); f.text(9.95, 6.62, 'зібрано', 9.8)
f.arrow((12.45, 5.6), (12.45, 2.6)); f.text(13.05, 4.1, 'видано за\nвірним кодом', 9.8, ha='left')
f.arrow((2.6, 5.6), (4.1, 2.6)); f.text(.3, 4.1, 'минуло 30 хв\nабо покупець\nскасував', 9.8, ha='left')
f.arrow((7.1, 5.6), (5.6, 2.6)); f.path([(11.6, 5.6), (11.6, 3.6), (7.4, 3.6), (7.4, 1.9), (6.4, 1.9)]); f.text(9.3, 4.35, 'покупець скасував:\nповернути кошти', 9.8)
f.path([(13.9, 6.1), (15.2, 6.1), (15.2, 6.6), (13.9, 6.6)]); f.text(15.35, 6.35, 'код\nхибний', 9.8, ha='left')
f.path([(4.3, 1.2), (4.3, .6), (5.6, .6), (5.6, 1.2)]); f.text(5.8, .6, 'пізня оплата: повернути кошти', 9.8, ha='left')
f.save('avtomat')

# ---------- 4. Час ----------
f = F(17, 4.6)
f.arrow((.6, 2.0), (16.6, 2.0)); f.text(16.4, 1.6, 'час', 9.8)
for x, t, b in ((1.9, '12:00:00', 'Place, до 12:30'), (9.6, '12:29:59,9999999', 'Expire → false'), (12.7, '12:30:00', 'Expire → true')):
    f.line([x, x], [1.85, 2.15], INK, 1.6); f.text(x, 1.5, t, 9.8); f.text(x, 2.55, b, 10, True, color=NAVY)
f.a.add_patch(Rectangle((1.9, 1.93), 10.8, .14, fc=GREEN, alpha=.55, zorder=2)); f.text(5.6, 2.35, 'резерв діє', 9.8, color=GREEN)
f.arrow((1.9, 3.3), (12.7, 3.3), OR, 1.6); f.text(7.1, 3.75, 'clock.Advance(TimeSpan.FromMinutes(30)): пів години за один рядок', 10.3, color=OR)
f.text(8.5, .55, 'Межа належить скасуванню: рівно о 12:30:00 резерву вже немає. Тому перевіряємо обидва боки.', 10)
f.save('chas')

# ---------- 5. Конвеєр ----------
f = F(17, 5.0)
B = [('Контролер', 'n', .2, 2.6), ('Slow\nRequest\nBehavior', 'p', 4.1, 2.6), ('Validation\nBehavior', 'p', 8.0, 2.6), ('Обробник', 'b', 11.9, 2.6)]
for t, c, x, w in B: f.box(x, 1.9, w, 1.9, t, c, 10.6, True)
for a in (2.8, 6.7, 10.6): f.arrow((a, 3.3), (a + 1.3, 3.3)); f.arrow((a + 1.3, 2.4), (a, 2.4), GR, dash=True)
f.text(3.45, 3.62, 'Send', 9.6); f.text(7.35, 3.62, 'next', 9.6); f.text(11.25, 3.62, 'next', 9.6)
f.text(5.4, 1.35, 'міряє час,\nпонад 500 мс пише в журнал', 9.6); f.path([(9.3, 1.9), (9.3, .6), (1.5, .6), (1.5, 1.9)], OR, 1.4); f.text(9.6, .85, 'хибний запит: ValidationException, обробник\nне викликано, відповідь 400', 9.6, color=OR, ha='left')
f.text(15.75, 2.85, 'правила\nй порти', 9.6)
f.save('konveier')

# ---------- 6. Місце для знімка ----------
f = F(16, 5.2); f.box(.2, .2, 15.6, 4.8, '', 'w', dash=True)
f.text(8, 3.3, 'МІСЦЕ ДЛЯ ЗНІМКА 1. Visual Studio, вікно Test Explorer', 12, True, color=GR)
f.text(8, 2.1, 'Відкрийте Shop.slnx, меню Test → Test Explorer, кнопка Run All.\nНа знімку мають бути чотири тестові проєкти із зеленими позначками\nта кількість тестів. Зробіть його на своєму комп\'ютері й додайте у звіт.', 10.5, color=GR)
f.save('misce_vs')
print('\n'.join(BAD) or 'зауважень немає')
