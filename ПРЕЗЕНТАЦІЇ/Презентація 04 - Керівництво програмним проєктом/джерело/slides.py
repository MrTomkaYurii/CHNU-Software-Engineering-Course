# -*- coding: utf-8 -*-
"""Зміст презентації 04. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r1_proiekt', 'r2_standarty', 'r3_zhyttievyi_tsykl', 'r4_liudy', 'r5_wbs', 'r6_merezha', 'r7_hrafik', 'r8_otsinka', 'r9_rozmir', 'r10_ryzyky', 'r11_kontrol', 'r12_produkt', 'r13_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
