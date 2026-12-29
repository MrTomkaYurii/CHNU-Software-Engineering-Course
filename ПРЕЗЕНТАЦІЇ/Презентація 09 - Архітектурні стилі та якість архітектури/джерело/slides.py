# -*- coding: utf-8 -*-
"""Зміст презентації 09. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_arkhitektura', 'r02_yakist', 'r03_modulnist', 'r04_opys', 'r05_c4', 'r06_shary', 'r07_mvc', 'r08_porty', 'r09_ddd', 'r10_struktura', 'r11_podii', 'r12_soa', 'r13_mikro', 'r14_vzaiemodiia', 'r15_dani', 'r16_kanaly', 'r17_metryky', 'r18_atam', 'r19_perevirka', 'r20_vybir', 'r21_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
