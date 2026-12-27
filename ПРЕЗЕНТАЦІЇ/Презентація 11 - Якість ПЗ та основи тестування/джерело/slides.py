# -*- coding: utf-8 -*-
"""Зміст презентації 11. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_yakist', 'r02_modeli', 'r03_protses', 'r04_vidmovy', 'r05_pokaznyky', 'r06_zrostannia', 'r07_stiikist', 'r08_defekt', 'r09_pryntsypy', 'r10_stlc', 'r11_rivni', 'r12_vydy', 'r13_zakhyshchenist', 'r14_mezhi', 'r15_rishennia', 'r16_pary', 'r17_bila', 'r18_pokryttia', 'r19_dokumenty', 'r20_defekty', 'r21_metryky', 'r22_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
