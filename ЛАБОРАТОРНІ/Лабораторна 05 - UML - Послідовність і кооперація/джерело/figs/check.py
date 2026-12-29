# -*- coding: utf-8 -*-
"""Звірка рисунків прикладу: кожне повідомлення є операцією одержувача, №1 збігається з комунікацією.
python check.py   (рисунки при цьому перебудовуються)"""
import re, vzaiemodiia as V
LR4 = {'зм': ['хибнийКод', 'вірнийКод', 'кодиДіють'], 'з': ['зарахуватиОплату', 'закріпити', 'позначитиГотовим', 'видати', 'скасувати', 'повернути', 'перевіритиСтрок']}
LR5 = {'с': ['увестиКод', 'увестиТелефон', 'підтвердити', 'закрити'], 'сл': ['знайти', 'знайтиЗаТелефоном', 'видати', 'позначитиГотовим'], 'р': ['знайтиЗаКодом', 'знайтиЗаНомером', 'знайтиЗаТелефоном', 'зберегти'], 'п': ['надіслати'],
       'зм': ['хибнийКод', 'знайдено', 'кодиДіють', 'магазин'], 'з': LR4['з'] + ['опис']}
op = lambda t: re.match(r'(?:[\d.]+: )?(?:\w+ = )?(\w+)', t)[1]
def ops(*figs): return {(b, op(t)) for f in figs for a, b, t, k, n in V.LOG[f] if k in ('sync', 'async')}
def pairs(*figs): return {tuple(sorted((a, b))) for f in figs for a, b, t, k, n in V.LOG[f] if k in ('sync', 'async') and a != 'к'}
E1, E2 = ('seq1a', 'seq2a'), ('seq1b', 'seq2b', 'telefon', 'lystb')
a, b = ops(*E1), ops(*E2)
print('перша редакція:', sum(o in LR4.get(k, []) for k, o in a), 'з', len(a), '| пар', len(pairs(*E1)))
print('друга редакція:', sum(o in LR5.get(k, []) for k, o in b), 'з', len(b), '| пар', len(pairs(*E2)))
print('без виклику у другій редакції:', [(k, o) for k in LR5 for o in LR5[k] if (k, o) not in b])
for s, k in (('seq1a', 'kom1'), ('seq1b', 'kom2')):
    A = {(x, y, t) for x, y, t, *_ in V.LOG[s]}; B = {(x, y, t) for x, y, t, *_ in V.LOG[k]}; print(s, k, len(A), 'збігається' if A == B else A ^ B)
