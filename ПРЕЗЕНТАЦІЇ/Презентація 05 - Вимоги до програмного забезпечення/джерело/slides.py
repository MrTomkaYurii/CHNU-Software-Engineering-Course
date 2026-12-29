# -*- coding: utf-8 -*-
"""Зміст презентації 05. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_vymoha', 'r02_rivni', 'r03_yakist', 'r04_storony', 'r05_tekhniky', 'r06_defekty', 'r07_domen', 'r08_shlaer_mellor', 'r09_uzhodzhennia', 'r10_varianty', 'r11_istorii', 'r12_spetsyfikatsiia', 'r13_nabir', 'r14_perevirka', 'r15_upravlinnia', 'r16_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
