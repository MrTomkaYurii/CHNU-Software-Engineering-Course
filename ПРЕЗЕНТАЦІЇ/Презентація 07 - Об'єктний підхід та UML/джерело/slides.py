# -*- coding: utf-8 -*-
"""Зміст презентації 07. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_pidkhid', 'r02_obiekt', 'r03_kontrakt', 'r04_mova', 'r05_karta', 'r06_varianty', 'r07_klas', 'r08_vidnoshennia', 'r09_uzahalnennia', 'r10_prokat', 'r11_znimky', 'r12_poslidovnist', 'r13_vzaiemodiia', 'r14_stany', 'r15_diialnist', 'r16_realizatsiia', 'r17_model', 'r18_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
