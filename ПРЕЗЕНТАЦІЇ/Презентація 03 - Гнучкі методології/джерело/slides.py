# -*- coding: utf-8 -*-
"""Зміст презентації 03. Кожен розділ лекції лежить в окремому файлі."""
import importlib
PARTS = ['r1_chomu', 'r2_scrum_komanda', 'r3_artefakty', 'r4_podii', 'r5_miry', 'r6_kanban', 'r7_potik', 'r8_xp', 'r9_inshi', 'r10_produkt', 'r11_zakriplennya']
def build(d):
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
