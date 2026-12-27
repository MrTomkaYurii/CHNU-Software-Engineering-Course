# -*- coding: utf-8 -*-
"""Креслення кейсу, які повторюються в кількох розділах."""
from deckkit import *

def oblast(s, v=1, x=X0, y=Y0, k=1.0, pt=14):
    """Модель предметної області, версія 1 або 2, на ширину 8,3 дюйма (k=1). Нове у версії 2 виділено."""
    X = lambda a: x + a * k; Y = lambda b: y + b; N = lambda c: dict(pt=pt, hpt=pt + 1.5, rh=.26, f='orangeL', ln='orange') if c and v == 2 else dict(pt=pt, hpt=pt + 1.5, rh=.26, f='greenL', ln='green')
    pk = s.cls(X(0), Y(0), 1.75 * k, "Покупець", minh=.5, **N(0)); ks = s.cls(X(3.0), Y(0), 1.75 * k, "Кошик", ["остання зміна"] if v == 2 else None, minh=.5, **N(1)); tv = s.cls(X(6.4), Y(0), 1.9 * k, "Товар", ["артикул", "назва", "ціна"], **N(0))
    zm = s.cls(X(0), Y(1.75), 1.95 * k, "Замовлення", ["номер, дата", "стан"] + (["резерв до", "код видачі"] if v == 2 else []), **N(1)); rz = s.cls(X(3.0), Y(2.2), 1.95 * k, "Рядок замовлення", ["кількість"] + (["ціна"] if v == 2 else []), **N(1)); zl = s.cls(X(6.4), Y(2.5), 1.9 * k, "Залишок", ["кількість"], **N(0))
    op = s.cls(X(0), Y(4.05), 1.95 * k, "Оплата", (["номер операції"] if v == 2 else []) + ["сума, результат"], **N(1)); mg = s.cls(X(3.45), Y(4.3 if v == 1 else 4.55), 1.75 * k, "Магазин", ["адреса"], **N(0))
    ye = mg.y + .42
    s.urel([pk.r(), (ks.x, pk.r()[1])], 'assoc', '1', '1', name='наповнює', at=((pk.r()[0] + ks.x) / 2, pk.r()[1] + .2)); s.urel([(ks.x + ks.w, Y(.25)), (tv.x, Y(.25))], 'assoc', '*', '*', name='містить' if v == 1 else ''); s.urel([(X(.55), Y(.5)), (X(.55), zm.y)], 'assoc', '1', '*', name='робить', at=(X(.55), Y(1.12)))
    ym = Y(2.6 if v == 2 else 2.4); yb = zm.y + zm.h - .12; s.urel([(zm.x + zm.w, ym), (rz.x, ym)], 'comp', '', '1..50'); s.urel([(rz.x + rz.w, ym), (X(5.75), ym), (X(5.75), Y(.95)), (tv.x, Y(.95))], 'assoc', '*', '1', name='називає', at=(X(5.75), Y(1.75)))
    s.urel([(X(7.35), tv.y + tv.h), (X(7.35), zl.y)], 'assoc', '1', '*'); s.urel([(zl.x + .95 * k, zl.y + zl.h), (zl.x + .95 * k, ye), (mg.x + mg.w, ye)], 'assoc', '*', '1', name='зберігає', at=(X(6.0), ye)); s.urel([zm.b(.28), (zm.b(.28)[0], op.y)], 'assoc', '1', '*')
    s.urel([(zm.x + zm.w, yb), (X(2.55), yb), (X(2.55), ye), (mg.x, ye)], 'assoc', '*', '1', name='забирають у', at=(X(2.55), Y(3.85)))
    if v == 2:
        od = s.cls(X(2.05), Y(.9), 1.25 * k, "Одержувач", ["ім'я, телефон", "пошта"], **dict(N(1), hpt=14, pt=13, rh=.24)); s.urel([(zm.x + zm.w, Y(2.1)), (X(2.7), Y(2.1)), (X(2.7), od.y + od.h)], 'comp', '', '')
        rk = s.cls(X(3.65), Y(1.22), 1.55 * k, "Рядок кошика", ["кількість"], **dict(N(1), hpt=14)); s.line(X(5.4), Y(.25), X(5.4), Y(1.6), 'navy', 1.5, None, dash='dash'); s.line(X(5.4), Y(1.6), rk.x + rk.w, Y(1.6), 'navy', 1.5, None, dash='dash')
        rs = s.cls(X(3.75), Y(3.62), 1.35 * k, "Резерв", ["кількість"], **dict(N(1), hpt=14.5)); s.urel([(rs.x + .4, rz.y + rz.h), (rs.x + .4, rs.y)], 'comp', '', ''); s.urel([(rs.x + rs.w, rs.y + .5), (zl.x + .3, rs.y + .5), (zl.x + .3, zl.y + zl.h)], 'assoc', '*', '1')

def _c(s, x, y, t, hl=False):
    """Контролер із підписом над лінією, що йде праворуч."""
    s.text(x + .3, y - .33, 2.4, .3, t, 14, 'orange' if hl else 'ink'); return s.bce('c', x, y, '', .24, hl=hl)

def prod1(s):
    """Придатність ВВ-2, перша половина: сторінка оформлення."""
    s.actor(1.05, 3.15, "Покупець", 14.5, 1.2); a = s.bce('b', 2.75, 3.6, "Сторінка\nоформлення", .3, 14.5); s.line(1.32, 3.6, 2.22, 3.6, 'gray', 1.75, None); Y = [1.7, 2.6, 3.5, 4.4, 5.35]
    C_ = [_c(s, 5.4, y, t) for y, t in zip(Y, ("Показати кошик", "Перевірити залишок", "Перевірити контакт", "Зафіксувати ціни", "Зарезервувати товар"))]
    E_ = [s.bce('e', 8.3, y, t, .24, 14, 2.0, hl=t == "?") for y, t in zip(Y, ("Кошик", "Залишок", "?", "Рядок замовлення", "Резерв"))]
    for c, e in zip(C_, E_): s.bl(a, c); s.bl(c, e, color='orange' if e is E_[2] else 'gray')
    n = s.bce('b', 2.75, 5.75, "Повідомлення\n«Бракує товару»", .27, 14, 2.1, hl=True); s.bl(C_[4], n, "4а", 'orange', at=(4.0, 5.56)); s.bl(C_[1], n, "1а", 'orange', via=[(4.55, 2.75), (3.6, 5.2)], at=(4.0, 4.2)); s.lab(4.75, 3.52, "3а", 14, 'orange')

def prod2(s):
    """Придатність ВВ-2, друга половина: сторінка підсумку й час."""
    s.actor(1.05, 2.35, "Покупець", 14.5, 1.2); a = s.bce('b', 2.75, 2.8, "Сторінка\nпідсумку", .3, 14.5); s.line(1.32, 2.8, 2.22, 2.8, 'gray', 1.75, None)
    c1 = s.bce('c', 5.4, 1.85, "Створити замовлення", .24, 14, 2.2, side='t'); c2 = s.bce('c', 5.4, 2.8, "Показати підсумок", .24, 14, 2.2); c3 = s.bce('c', 5.4, 3.75, "Почати оплату", .24, 14, 2.2); z = s.bce('e', 8.3, 2.2, "Замовлення", .27, 14.5); b = s.bce('b', 8.3, 3.75, "Сторінка банку", .27, 14.5)
    for c in (c1, c2, c3): s.bl(a, c)
    s.bl(c1, z); s.bl(c2, z); s.bl(c3, b); s.bl(c3, z)
    s.box(X0, 4.45, 9.0, 0.02, '', f='line', ln=None, shape='rect'); s.glass(2.75, 5.35, .24, "Час: минуло 30 хв", 14.5); c4 = s.bce('c', 5.4, 5.35, "Скасувати за строком", .24, 14, 2.2, hl=True, side='t'); c5 = s.bce('c', 5.4, 6.25, "Надіслати лист", .24, 14, 2.2, hl=True); z2 = s.bce('e', 8.0, 4.95, "Замовлення", .24, 14, 1.3, hl=True, side='r'); r = s.bce('e', 8.0, 5.65, "Резерв", .24, 14, 1.2, hl=True, side='r'); p = s.bce('b', 8.0, 6.35, "Пошта", .24, 14, 1.2, hl=True, side='r')
    s.line(3.0, 5.35, 5.13, 5.35, 'orange', 1.75, 'triangle'); s.lab(4.1, 5.35, "5б", 14, 'orange'); s.bl(c4, z2, color='orange'); s.bl(c4, r, color='orange'); s.path([(5.4, 5.62), (5.4, 5.92)], 'orange', 1.75, None); s.bl(c5, p, color='orange')

def prod3(s):
    """Придатність ВВ-3: банк починає сам."""
    s.actor(1.0, 1.75, "Банк", 14.5, 1.0); m = s.bce('b', 2.7, 2.2, "Повідомлення\nбанку", .3, 14.5); s.line(1.27, 2.2, 2.18, 2.2, 'gray', 1.75, None); a = s.bce('c', 4.85, 2.2, "Прийняти\nрезультат", .27, 14.5); z = s.bce('e', 7.0, 2.2, "Замовлення", .27, 14.5); k = s.bce('c', 8.85, 2.2, "Створити\nкод видачі", .27, 14.5)
    w = s.bce('c', 4.85, 3.75, "Записати оплату", .27, 14.5, 1.75); o = s.bce('e', 7.0, 3.75, "Оплата", .27, 14.5); l = s.bce('c', 8.85, 3.75, "Надіслати лист", .27, 14.5, side='r', w=1.1); p = s.bce('b', 8.85, 5.1, "Пошта\nпокупця", .27, 14.5)
    s.bl(m, a); s.bl(a, z); s.bl(k, z); s.line(4.85, 3.05, 4.85, 3.38, 'gray', 1.75, None); s.bl(w, o); s.line(8.85, 3.05, 8.85, 3.38, 'gray', 1.75, None); s.bl(l, p); s.lab(3.75, 1.75, "5ґ: повтор, кінець", 14, 'orange')
    t = s.bce('c', 3.6, 5.3, "Повторити оплату", .25, 14, 1.9, hl=True); q = s.bce('c', 6.1, 5.3, "Повернути кошти", .25, 14, 1.9, hl=True, side='b'); sp = s.bce('b', 1.35, 5.3, "Сторінка\nпідсумку", .27, 14, hl=True); bk = s.bce('b', 7.65, 6.3, "З'єднання з банком", .24, 14, 2.2, hl=True, side='r')
    s.line(4.65, 4.33, 3.78, 5.05, 'orange', 1.75, None); s.lab(4.15, 4.72, "5а", 14, 'orange'); s.line(5.05, 4.33, 5.9, 5.05, 'orange', 1.75, None); s.lab(5.55, 4.72, "5г", 14, 'orange'); s.bl(t, sp, color='orange'); s.path([(6.3, 5.9), (6.75, 6.3), (7.25, 6.3)], 'orange', 1.75, None); s.bl(q, l, color='orange')

def heads(s, names, xs, y=Y0, h=5.3, w=1.25, pt=14, ends=None):
    """Учасники послідовності: колір каже, звідки клас. Назва з «*» - сутність, «+» - створило проєктування, «~» - інтерфейс, «^» - край, «-» - хтось зовні."""
    c = {'*': ('greenL', 'green'), '+': ('orangeL', 'orange'), '~': ('white', 'navy'), '^': ('blueL', 'blue'), '-': ('grayL', 'gray')}
    for i, (n, x) in enumerate(zip(names, xs)): s.lifes([n[1:]], [x], y, h, w, pt, .55, *c[n[0]], ends={0: (ends or {}).get(i, y + h)})

def M(s, x1, x2, y, t='', kind='sync', pt=14, pad=(.07, .07), color='navy', dy=0, tx=None, tc='ink'):
    """Повідомлення з підписом на білому тлі: пунктир ліній життя не проходить крізь літери."""
    s.ms(x1, x2, y, '', kind, pt, pad, color)
    if t: z = tw(t, pt) + .06; c = tx if tx is not None else (x1 + x2) / 2; s.box(c - z / 2, y - .25 + dy, z, .22, '', f='white', ln=None, shape='rect'); s.text(c - z / 2 - .05, y - .285 + dy, z + .1, .28, t, pt, tc, align='c', anchor='m')

def seq1(s):
    """Основний потік оформлення: восьмеро учасників."""
    a, c, v, k, o, st, r, b = xs = (1.2, 2.75, 4.35, 5.9, 7.45, 9.0, 10.6, 12.12); heads(s, ["-Покупець", "^:Orders\nController", "+:Order\nService", "~:ICart\nStore", "~:IStock", "~:IOrder\nRepository", "~:IPayment\nGateway"], (a, c, v, k, st, r, b))
    s.act(c, 2.3, 4.3); s.act(v, 2.6, 3.75)
    M(s, a, c, 2.33, "Submit(форма)"); M(s, c, v, 2.63, "PlaceOrder(…)"); M(s, v, k, 2.93, "Lines(cartId)"); s.act(k, 2.93, .2); M(s, k, v, 3.13, "", 'ret')
    s.lifes(["order:Order"], [o], 3.2, 3.5, 1.25, 14, .42, 'greenL', 'green'); M(s, v, o - .62, 3.41, "«create»", 'create', pad=(.07, 0), tx=5.6)
    s.frag(3.75, 3.72, 4.6, .66, 'loop', ''); s.text(4.5, 3.75, 1.9, .3, "[рядки кошика]", 14, 'orange'); M(s, v, o, 4.25, "AddItem(рядок із ціною)", tx=6.1); s.act(o, 4.2, .15)
    M(s, v, st, 4.72, "TryReserve(номер, магазин, рядки, до)", tx=6.7); s.act(st, 4.7, .28); M(s, st, v, 4.97, "нестач немає", 'ret', tx=8.2, dy=.26)
    M(s, v, r, 5.4, "Save(order)", tx=6.0); s.act(r, 5.38, .18); M(s, v, o, 5.72, "Total()", tx=6.0); s.act(o, 5.7, .18); M(s, v, b, 6.05, "Start(номер, сума)", tx=6.0); s.act(b, 6.03, .22)
    M(s, b, v, 6.25, "", 'ret'); M(s, v, c, 6.33, "номер, сторінка", 'ret', tx=3.52); M(s, c, a, 6.58, "до банку", 'ret')

def seq2(s):
    """Підтвердження оплати: порядок саме такий, як у програмі."""
    c, v, r, o, k, q, n, b = (1.25, 3.05, 4.85, 6.4, 7.9, 9.35, 10.8, 12.12); heads(s, ["^:Orders\nController", "+:Order\nService", "~:IOrder\nRepository", "*order:\nOrder", "+:Pickup\nCodes", "~:ICart\nStore", "~:INotifier", "~:IPayment\nGateway"], (c, v, r, o, k, q, n, b))
    s.act(c, 2.2, 4.4); s.act(v, 2.25, 4.3); M(s, c, v, 2.28, "ConfirmPayment"); M(s, v, r, 2.48, "Find(номер)"); M(s, v, o, 2.75, "RegisterPayment(p)", tx=4.05); s.act(o, 2.72, .33, f='orange'); M(s, o, v, 3.03, "підсумок", 'ret', tx=5.6, tc='orange')
    s.frag(2.25, 3.17, 6.4, .8, 'opt'); s.text(3.2, 3.2, 1.3, .3, "[Accepted]", 14, 'orange'); M(s, v, k, 3.55, "Next(магазин)", tx=5.6); M(s, v, o, 3.85, "AssignCode(код)", tx=4.8); M(s, v, r, 4.24, "Save(order)")
    s.frag(2.25, 4.34, 10.52, 2.05, 'alt', seps=[(5.12, ''), (5.66, '')])
    for y, t in ((4.37, "[Accepted]"), (5.15, "[Rejected, строк діє]"), (5.69, "[RefundNeeded]")): s.text(3.2, y, 3.2, .3, t, 14, 'orange')
    M(s, v, q, 4.72, "Clear(cartId)", tx=7.15); M(s, v, n, 5.02, "Send(код видачі)", tx=7.15); M(s, v, n, 5.52, "Send(можна ще раз)", tx=7.6); M(s, v, b, 5.98, "Refund(операція, сума)", tx=7.15); M(s, v, n, 6.28, "Send(повертаємо кошти)", tx=7.15); M(s, v, c, 6.52, "підсумок", 'ret', dy=.27)
