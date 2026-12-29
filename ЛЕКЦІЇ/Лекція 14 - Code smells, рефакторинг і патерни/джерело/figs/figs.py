# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'генератор'))
import figlib as L; from figlib import *; L.OUT = os.path.join(H, '..', '..', 'рисунки')
import numpy as np
def axes(f, x, y, w, h, xl, yl): f.arrow((x, y), (x + w, y), INK, 1.3); f.arrow((x, y), (x, y + h), INK, 1.3); f.text(x + w, y - .4, xl, 9.8, ha='right'); f.text(x + .15, y + h + .1, yl, 9.8, ha='left', va='bottom')
def mono(f, x, y, t, size=9.8, ha='left', color=INK, bold=False): o = f.text(x, y, t, size, bold, color, ha=ha); o.set_family('Consolas'); return o
def cls(f, x, y, w, h, t, m='', c='b', st=''):
    f.box(x, y, w, h, '', c, r=.03); top = y + h
    if st: f.text(x + w / 2, top - .28, '«' + st + '»', 8.6, color=GR)
    f.text(x + w / 2, top - (.68 if st else .38), t, 10.3, True)
    if m: s = 1.0 if st else .72; f.line([x, x + w], [top - s] * 2, INK, .8); f.text(x + .15, y + (h - s) / 2, m, 9.1, ha='left')
def tri(f, x, y, d='u', dash=False):
    s = .2; f.a.add_patch(__import__('matplotlib').patches.Polygon([(x, y), (x - s, y - .32), (x + s, y - .32)], closed=True, fc='white', ec=INK, lw=1.1, zorder=4))
def tree(f, px, py, kids, ky, dash=False):
    m = (py - .32 + ky) / 2 if len(kids) > 1 or kids[0] != px else ky
    tri(f, px, py); f.line([px, px], [m, py - .32], INK, 1.1, dash)
    if len(kids) > 1: f.line([min(kids + [px]), max(kids + [px])], [m, m], INK, 1.1, dash)
    for k in kids: f.line([k, k], [ky, m], INK, 1.1, dash)

# Квадрант боргу
f = F(15, 9); X, Y = 2.3, .3
for i, (c, t, s) in enumerate((('o', 'Необачний свідомий', '«Немає часу\nна проєктування»'), ('g', 'Обачний свідомий', '«Випускаємо зараз, наслідки\nзнаємо, виправимо в березні»'), ('o', 'Необачний випадковий', '«А що таке шари?»'), ('b', 'Обачний випадковий', '«Тепер ми знаємо,\nяк треба було зробити»'))):
    x = X + (i % 2) * 6.3; y = Y + (1 - i // 2) * 3.8; f.box(x, y, 6.1, 3.6, '', c); f.text(x + 3.05, y + 2.8, t, 11.4, True); f.text(x + 3.05, y + 1.4, s, 10.8)
f.text(X + 3.05, 8.4, 'необачно', 11, True, GR); f.text(X + 9.35, 8.4, 'обачно', 11, True, GR); f.text(1.1, Y + 5.6, 'свідомо', 11, True, GR); f.text(1.1, Y + 1.8, 'випадково', 11, True, GR)
f.save('kvadrant')

# Швидкість змін
f = F(15.5, 7.4); X, Y = 1.3, 1.1; axes(f, X, Y, 13.6, 5.5, '', 'зроблено функцій (накопичено)'); t = np.linspace(0, 12.5, 100)
f.a.plot(X + t, Y + 4.6 * (1 - np.exp(-t / 3.2)) * .92, color=OR, lw=2.4); f.a.plot(X + t, Y + .37 * t, color=GREEN, lw=2.4)
f.text(X + .5, Y + 4.75, 'без догляду за будовою:\nкожна наступна зміна дорожча', 10, color=OR, ha='left'); f.text(X + 6.6, Y + 1.35, 'з рефакторингом: темп сталий', 10, color=GREEN, ha='left', bg='white')
k = min(range(5, 100), key=lambda i: abs(4.6 * (1 - np.exp(-t[i] / 3.2)) * .92 - .37 * t[i])); f.line([X + t[k]] * 2, [Y, Y + .37 * t[k]], GR, 1, True); f.text(X + t[k] + .8, Y - .4, 'точка, де догляд окупився', 9.8, True, NAVY, ha='right'); f.text(X + 13.4, Y - .4, 'час', 9.8)
f.save('shvydkist')

# Цикл
f = F(16, 7.6)
B = ((.3, 4.9, 'Тести зелені', 'G'), (5.7, 4.9, 'Один малий крок:\nвиділити, перейменувати', 'b'), (11.1, 4.9, 'Запустити тести', 'b'), (11.1, .9, 'Коміт', 'G'), (.3, .9, 'Повернутися до\nостаннього коміту', 'o'))
for x, y, s, c in B: f.box(x, y, 4.5, 1.6, s, c, 10.8, c in 'G')
f.arrow((4.8, 5.7), (5.7, 5.7), INK, 1.5); f.arrow((10.2, 5.7), (11.1, 5.7), INK, 1.5); f.arrow((13.35, 4.9), (13.35, 2.5), INK, 1.5); f.text(13.6, 3.7, 'зелені', 10.2, True, GREEN, ha='left')
f.path([(12.0, 4.9), (12.0, 3.6), (2.55, 3.6), (2.55, 2.5)], OR, 1.5); f.text(7.4, 3.85, 'червоні: не шукати помилку, а відкотити крок', 10.2, True, OR)
f.path([(11.1, 1.7), (6.4, 1.7), (6.4, 3.0), (1.3, 3.0), (1.3, 4.9)], INK, 1.5) if False else f.path([(13.35, .9), (13.35, .3), (.05, .3), (.05, 5.7), (.3, 5.7)], INK, 1.4); f.text(7.9, .58, 'наступний крок', 10)
f.path([(1.3, 2.5), (1.3, 4.9)], OR, 1.4)
f.save('tsykl')

# SRP
f = F(16.5, 8.6); cls(f, .2, 2.4, 5.2, 4.2, 'OrderManager', '+ Place()\n+ ChangeStatus()\n+ Receipt(), Waybill()\n+ Notify()\n- orders', 'o'); f.text(2.8, 7.6, 'Чотири ролі просять\nзмінити один клас', 10.8, True)
f.arrow((5.7, 4.5), (6.9, 4.5), NAVY, 2.4)
for i, (t, m, who) in enumerate((('OrderService', '+ Place(), Pay(), …', 'менеджер'), ('Receipt : Document', '+ Print()', 'бухгалтер'), ('Waybill : Document', '+ Print()', 'комірник'), ('Outbox', '+ Notify()', 'маркетолог'))): y = 6.6 - i * 2.05; cls(f, 7.2, y, 4.8, 1.7, t, m, 'g'); f.line([12, 12.8], [y + .85] * 2, GR, 1, True); f.text(12.95, y + .85, who, 10.4, ha='left')
f.save('srp')

# ISP
f = F(16.5, 7.4); cls(f, .2, 2.5, 4.4, 3.4, 'IOrderStore', '+ Add(), Get()\n+ Report()\n+ Export()\n+ Backup()', 'o', 'interface'); f.text(2.4, 6.6, 'Один на всіх', 11, True); f.arrow((4.9, 4.2), (6.0, 4.2), NAVY, 2.4)
for i, (t, m, who) in enumerate((('IOrders', '+ Add(), Get()', 'OrderService'), ('ISalesReport', '+ Report()', 'сторінка статистики'), ('IBackup', '+ Backup(), Export()', 'нічне завдання'))): y = 5.0 - i * 2.3; cls(f, 6.4, y, 4.6, 1.95, t, m, 'g', 'interface'); f.box(12.7, y + .4, 3.6, 1.1, who, 'b', 10.4); f.arrow((12.7, y + .95), (11.0, y + .95), INK, 1.2, True)
f.save('isp')

# DIP
f = F(16.5, 7.6)
for x0, n in ((.2, 'До: правила залежать від подробиць'), (8.6, 'Після: подробиці залежать від правил')): f.text(x0 + 3.8, 7.25, n, 10.8, True)
f.box(.2, 4.2, 7.6, 2.6, '', 'b', dash=True); f.text(.5, 6.45, 'правила', 9.6, color=GR, ha='left'); cls(f, 2.2, 4.6, 3.6, 1.2, 'OrderService', c='w')
f.box(.2, .3, 7.6, 2.6, '', 'n', dash=True); f.text(.5, 2.55, 'подробиці', 9.6, color=GR, ha='left'); cls(f, 2.2, .7, 3.6, 1.2, 'SqlOrderStore', c='w'); f.arrow((4, 4.6), (4, 1.9), OR, 1.8); f.text(4.25, 3.5, 'new', 10.4, True, OR, ha='left')
f.box(8.6, 4.2, 7.6, 2.6, '', 'b', dash=True); f.text(8.9, 6.45, 'правила', 9.6, color=GR, ha='left'); cls(f, 8.8, 4.6, 3.1, 1.3, 'OrderService', c='w'); cls(f, 12.8, 4.6, 3.2, 1.3, 'IOrderStore', c='w', st='interface'); f.arrow((11.9, 5.25), (12.8, 5.25), INK, 1.3)
f.box(8.6, .3, 7.6, 2.6, '', 'n', dash=True); f.text(8.9, 2.55, 'подробиці', 9.6, color=GR, ha='left'); cls(f, 12.6, .7, 3.6 - .1, 1.2, 'SqlOrderStore', c='w'); tri(f, 14.4, 4.6); f.line([14.4, 14.4], [1.9, 4.28], GREEN, 1.6, True); f.text(14.1, 3.5, 'реалізує: стрілка\nповернулася вгору', 10, True, GREEN, ha='right')
f.save('dip')

# Розбіжні зміни та стрілянина дробом
f = F(16.5, 6.8); f.text(3.9, 6.45, 'Розбіжні зміни', 11.4, True); f.text(12.5, 6.45, 'Стрілянина дробом', 11.4, True)
for i, t in enumerate(('нова знижка', 'новий текст листа', 'інша база даних')): f.box(.2, 4.6 - i * 1.75, 3.1, 1.2, t, 'o', 10.2); f.arrow((3.3, 5.2 - i * 1.75), (4.9, 4.1 - i * .8), INK, 1.4)
f.box(4.9, 1.85, 2.8, 3.2, 'один клас', 'b', 10.8, True); f.box(9.0, 2.4, 3.0, 1.5, 'новий спосіб\nдоставки', 'o', 10.4)
for i, t in enumerate(('Place: адреса', 'Place: вартість', 'Place: лист', 'Do: відправлення', 'Waybill: рядок')): f.box(13.2, 5.15 - i * 1.07, 3.1, .85, t, 'b', 10); f.arrow((12.0, 3.15), (13.2, 5.57 - i * 1.07), INK, 1.3)
f.text(3.9, .15, 'ліки: поділити клас', 10.2, color=GREEN, va='bottom'); f.text(12.5, .15, 'ліки: зібрати в один', 10.2, color=GREEN, va='bottom')
f.save('zminy')

# Карта GoF
f = F(17, 9.6); G = (('Твірні: хто і як створює', 'g', ('Factory Method', 'Abstract Factory', 'Builder', 'Prototype', 'Singleton')), ('Структурні: як з’єднати', 'b', ('Adapter', 'Bridge', 'Composite', 'Decorator', 'Facade', 'Flyweight', 'Proxy')), ('Поведінкові: хто за що відповідає', 'p', ('Strategy', 'State', 'Template Method', 'Observer', 'Command', 'Chain of Resp.', 'Mediator', 'Iterator', 'Visitor', 'Memento', 'Interpreter')))
key = {'Factory Method', 'Builder', 'Adapter', 'Decorator', 'Composite', 'Facade', 'Proxy', 'Strategy', 'State', 'Template Method', 'Observer', 'Command', 'Chain of Resp.'}
for x, w, n, (t, c, ps) in ((.2, 3.9, 1, G[0]), (4.4, 3.9, 1, G[1]), (8.6, 8.2, 2, G[2])):
    f.box(x, .2, w, 9.2, '', c); f.text(x + w / 2, 8.75, t, 10.4, True, wrap=w - .3)
    for i, p in enumerate(ps): cw = (w - .3 - .2 * (n - 1)) / n; f.box(x + .15 + (i % n) * (cw + .2), 7.1 - (i // n) * 1.1, cw, .9, p, 'w', 10.2, p in key)
f.save('karta')

# Strategy кейсу
f = F(16.5, 6.6); cls(f, .3, 3.9, 3.9, 1.9, 'Order', '+ Delivery\n+ DeliveryCost', 'b'); cls(f, 7.3, 3.6, 5.6, 2.5, 'IDelivery', '+ CostFor(Order)\n+ Promise(), WaybillLine()', 'p', 'interface'); f.arrow((4.2, 4.85), (7.3, 4.85), INK, 1.3); f.text(5.75, 5.15, 'звертається', 10)
for x, t, m in ((3.9, 'StorePickup', '0 грн'), (8.25, 'Courier', '120 грн або 0 від 2 000'), (12.6, 'Post', '70 + 10 за кг понад 2')): cls(f, x, .4, 3.75, 1.5, t, m, 'g')
tree(f, 10.1, 3.6, [5.8, 10.1, 14.5], 1.9, True); f.save('strategy')

# Автомат станів замовлення
f = F(16.5, 6.4)
for x, y, t, c in ((1.6, 3.6, 'New', 'b'), (6.6, 3.6, 'Paid', 'b'), (11.6, 3.6, 'Sent', 'b'), (11.6, .5, 'Closed', 'n')): f.box(x, y, 3.0, 1.2, t, c, 11.2, True)
f.a.plot([.5], [4.2], 'o', color=INK, ms=11); f.arrow((.65, 4.2), (1.6, 4.2)); f.arrow((4.6, 4.2), (6.6, 4.2)); f.text(5.6, 4.5, 'Pay', 10.2); f.arrow((9.6, 4.2), (11.6, 4.2)); f.text(10.6, 4.5, 'Send', 10.2)
f.path([(3.1, 4.8), (3.1, 5.7), (13.1, 5.7), (13.1, 4.8)], INK, 1.3); f.text(8.1, 5.98, 'Send [самовивіз: можна без оплати]', 10.2); f.arrow((13.1, 3.6), (13.1, 1.7)); f.text(13.35, 2.65, 'Finish', 10.2, ha='left')
f.path([(8.1, 3.6), (8.1, 1.4), (11.6, 1.4)], INK, 1.3); f.text(8.35, 2.6, 'Cancel / повернути гроші', 10.2, ha='left'); f.path([(3.1, 3.6), (3.1, .8), (11.6, .8)], INK, 1.3); f.text(3.35, 2.6, 'Cancel', 10.2, ha='left')
f.save('stany')

# Template Method
f = F(16.5, 7.4); cls(f, 4.7, 4.1, 7.1, 3.1, 'Document', '+ Print(Order)      кістяк, не змінюється\n# Title                  абстрактне\n# Line(OrderLine)  є типова поведінка\n# Footer(Order)     абстрактне', 'p')
cls(f, .5, .3, 7.1, 2.4, 'Receipt', '# Title = «ЧЕК»\n# Line: ще й сума\n# Footer: знижка, доставка, разом', 'g'); cls(f, 8.9, .3, 7.1, 2.4, 'Waybill', '# Title = «НАКЛАДНА»\n\n# Footer: вага, куди везти', 'g'); tree(f, 8.25, 4.1, [4.05, 12.45], 2.7); f.save('template')

# Factory Method
f = F(16.5, 7.0); cls(f, .4, 4.2, 5.6, 2.3, 'Reminder', '+ Remind()\n# CreateMessage() : IMessage', 'p'); cls(f, 10.6, 4.6, 4.4, 1.9, 'IMessage', '+ Send()', 'p', 'interface'); f.arrow((6, 5.4), (10.6, 5.4), INK, 1.2, True); f.text(8.3, 5.7, 'працює з', 10)
cls(f, .2, .5, 3.4, 1.2, 'SmsReminder', c='g'); cls(f, 4.0, .5, 3.4, 1.2, 'EmailReminder', c='g'); tree(f, 3.2, 4.2, [1.9, 5.7], 1.7); cls(f, 9.6, .5, 2.9, 1.2, 'Sms', c='b'); cls(f, 13.2, .5, 2.9, 1.2, 'Email', c='b'); tree(f, 12.8, 4.6, [11.05, 14.65], 1.7, True)
f.arrow((7.4, .95), (9.6, .95), GREEN, 1.4, True); f.text(8.5, 1.25, 'створює', 10, True, GREEN); f.save('factory')

# Обгортки: порядок
f = F(16.5, 6.8)
for y, n, a, b, s in ((3.7, 'Варіант 1', 'RetryPayments', 'LoggedPayments', 'у журналі кожна спроба:\nтри записи'), (.2, 'Варіант 2', 'LoggedPayments', 'RetryPayments', 'у журналі один запис\nпро підсумок')):
    f.text(1.3, y + 1.4, n, 11, True); f.box(2.7, y, 8.8, 2.8, '', 'o' if 'Retry' in a else 'g'); f.text(4.4, y + 2.45, a, 10.4, True); f.box(4.9, y + .2, 6.3, 1.9, '', 'g' if 'Logged' in b else 'o'); f.text(6.5, y + 1.75, b, 10.4, True); f.box(7.7, y + .35, 3.2, 1.0, 'BankAdapter', 'B', 10.2, True); f.text(14.1, y + 1.4, s, 10.4, wrap=4.8)
f.save('obhortky')

# Adapter
f = F(16.5, 5.6); f.box(.2, 1.6, 3.4, 1.9, 'OrderService\nгривні, причина\nвідмови словами', 'b', 10.2); cls(f, 4.6, 1.5, 3.2, 2.1, 'IPayments', '+ Charge(\n   order, 47.50)', 'p', 'interface'); f.box(8.8, .9, 3.6, 3.3, 'BankAdapter\n\n47,50 → 4750\n51 → «Недостатньо\nкоштів»', 'g', 10.2); f.box(13.4, 1.6, 2.9, 1.9, 'BankSdk\nкопійки, коди', 'n', 10.2)
f.arrow((3.6, 2.55), (4.6, 2.55)); f.line([7.8, 8.8], [2.55, 2.55], INK, 1.2, True); f.arrow((12.4, 2.55), (13.4, 2.55)); f.text(5.4, 4.9, 'наша мова', 10.6, True, GREEN); f.text(14.85, 4.9, 'чужа мова', 10.6, True, OR); f.line([12.9, 12.9], [.4, 5.2], GR, 1, True); f.save('adapter')

# Observer: послідовність
f = F(16.5, 7.2); xs = (2.0, 6.2, 10.4, 14.6)
for x, t, c in zip(xs, ('OrderService', 'Order', 'Outbox', 'Склад'), 'bpgg'): f.box(x - 1.6, 6.1, 3.2, .9, t, c, 10.8, True); f.line([x, x], [.3, 6.1], GR, .9, True)
def msg(a, b, y, t, dash=False, col=INK): f.arrow((xs[a], y), (xs[b], y), col, 1.3, dash); f.text((xs[a] + xs[min(b, a + 1)]) / 2, y + .27, t, 9.8, color=col, bg='white')
msg(2, 1, 5.3, 'Changed +='); f.arrow((xs[3], 4.6), (xs[1], 4.6), INK, 1.3); f.text(12.5, 4.87, 'Changed +=', 9.8); msg(0, 1, 3.7, 'Pay()'); f.path([(xs[1], 3.3), (xs[1] + 1.0, 3.3), (xs[1] + 1.0, 2.75), (xs[1], 2.75)], INK, 1.2); f.text(xs[1] + 1.15, 3.03, 'стан: Paid', 9.8, ha='left')
msg(1, 2, 2.0, '«оплачено»', col=GREEN); f.arrow((xs[1], 1.1), (xs[3], 1.1), GREEN, 1.3); f.text(12.5, 1.37, '«оплачено»', 9.8, color=GREEN); f.save('observer_sec')

# Chain
f = F(17, 5.2); f.box(.2, 2.6, 2.2, 1.4, 'запит', 'n', 10.8)
for i, (t, p) in enumerate((('NotEmpty', '«порожній кошик»'), ('GoodPhone', '«телефон»'), ('Limit', '«потрібен менеджер»'))): x = 3.4 + i * 4.0; f.box(x, 2.6, 3.0, 1.4, t, 'b', 10.8, True); f.arrow((x - 1.0, 3.3), (x, 3.3)); f.arrow((x + 1.5, 2.6), (x + 1.5, 1.4), OR, 1.4); f.box(x - .1, .4, 3.2, 1.0, p, 'o', 10); f.text(x + 1.5, 4.35, 'вирішую чи передаю?', 9.6, color=GR)
f.box(15.2, 2.6, 1.6, 1.4, 'гаразд', 'G', 10.4, True); f.arrow((14.4, 3.3), (15.2, 3.3)); f.save('chain')

# До і після
f = F(17, 10); f.box(.2, .3, 4.3, 9.3, '', 'o'); f.text(2.35, 9.1, 'Крок 0', 11.4, True); cls(f, .5, 4.6, 3.7, 3.9, 'OrderManager', 'усі правила,\nтексти, сховище\n\nскладність 53', 'w'); cls(f, .5, 1.2, 3.7, 2.4, 'Ord', '13 відкритих\nполів', 'w'); f.arrow((2.35, 4.6), (2.35, 3.6))
f.box(5.0, .3, 11.8, 9.3, '', 'g'); f.text(10.9, 9.1, 'Крок 9', 11.4, True)
def c2(x, y, t, c='w', st='', w=3.3): cls(f, x, y, w, 1.15, t, c=c, st=st)
c2(9.25, 7.3, 'OrderService', 'b'); c2(5.3, 7.3, 'IOrderStore', 'p', 'interface'); c2(13.2, 7.3, 'INotifier', 'p', 'interface'); f.arrow((9.25, 7.87), (8.6, 7.87)); f.arrow((12.55, 7.87), (13.2, 7.87))
c2(5.3, 5.3, 'MemoryStore'); c2(13.2, 5.3, 'Outbox'); tree(f, 6.95, 7.3, [6.95], 6.45, True); tree(f, 14.85, 7.3, [14.85], 6.45, True)
c2(9.25, 4.6, 'Order', 'b'); f.arrow((10.9, 7.3), (10.9, 5.75))
c2(5.3, 2.7, 'IDelivery', 'p', 'interface'); c2(9.25, 2.7, 'OrderState', 'p'); c2(13.2, 2.7, 'IDiscount', 'p', 'interface'); f.path([(9.25, 5.0), (8.9, 5.0), (8.9, 4.3), (6.95, 4.3), (6.95, 3.85)]); f.arrow((10.9, 4.6), (10.9, 3.85)); f.path([(12.55, 7.5), (12.85, 7.5), (12.85, 4.3), (14.85, 4.3), (14.85, 3.85)])
for x, t in ((5.3, '3 способи'), (9.25, '4 стани'), (13.2, '5 правил')): f.box(x, .7, 3.3, 1.0, t, 'w', 10.4); tree(f, x + 1.65, 2.7, [x + 1.65], 1.7, x != 9.25)
f.save('do_pislia')

# Метрики за кроками
D = ((118, 54, 31, 53, 53), (116, 48, 30, 51, 51), (148, 13, 8, 62, 62), (149, 12, 7, 61, 51), (152, 12, 7, 67, 48), (180, 13, 7, 76, 37), (182, 13, 5, 77, 30), (191, 14, 5, 83, 18), (195, 13, 5, 85, 12), (202, 13, 5, 88, 12))
f = F(18.5, 8); X, Y = 1.3, 1.2; axes(f, X, Y, 12.0, 6.0, '', 'цикломатична складність'); k = 5.5 / 90
for v in (20, 40, 60, 80): f.line([X, X + 11.6], [Y + v * k] * 2, '#DDDDDD', .8); f.text(X - .15, Y + v * k, str(v), 9.4, ha='right')
for j, c, n, dy in ((3, GR, 'уся програма: 53 → 88', 0), (4, NAVY, 'найскладніший клас:\n53 → 12', .25), (2, OR, 'найскладніший метод:\n31 → 5', -.25)):
    f.a.plot([X + .3 + i * 1.22 for i in range(10)], [Y + d[j] * k for d in D], '-o', color=c, lw=2, ms=5, zorder=5); f.text(X + 12.2, Y + D[9][j] * k + dy, n, 9.8, True, c, ha='left')
for i in range(10): f.text(X + .3 + i * 1.22, Y - .35, str(i), 9.8)
f.text(X + 5.8, Y - .85, 'крок рефакторингу', 9.8)
f.save('metryky')

# Час життя
f = F(16.5, 6.0); X = 3.6
for i, t in enumerate(('запит 1', 'запит 2')): f.box(X + i * 6.4, .3, 6.1, 5.0, '', 'n', dash=True); f.text(X + 3.05 + i * 6.4, 5.6, t, 10.8, True)
f.text(3.3, 4.4, 'Singleton', 10.8, True, ha='right'); f.box(X + .3, 4.0, 11.9, .85, 'один на всю програму', 'P', 10.4)
f.text(3.3, 2.8, 'Scoped', 10.8, True, ha='right'); f.text(3.3, 1.1, 'Transient', 10.8, True, ha='right')
for i in (0, 1):
    f.box(X + .3 + i * 6.4, 2.4, 5.5, .85, 'один на запит', 'B', 10.4)
    for j in range(3): f.box(X + .3 + i * 6.4 + j * 1.9, .7, 1.7, .85, 'новий', 'G', 10.2)
f.save('chasy')
print('\n'.join(BAD) or 'figs ok')
