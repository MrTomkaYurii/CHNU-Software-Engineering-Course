# -*- coding: utf-8 -*-
"""Зміст презентації 17. Кожен розділ лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_suprovid', 'r02_vydy', 'r03_leman', 'r04_suprovodzhuvanist', 'r05_protses', 'r06_chuzhyi_kod', 'r07_zamina', 'r08_versii', 'r09_sposterezhuvanist', 'r10_spovishchennia', 'r11_intsydent', 'r12_rozbir', 'r13_dokumenty', 'r14_produkt', 'r15_korystuvach', 'r16_yak_kod', 'r17_tovar', 'r18_tsina', 'r19_pravo', 'r20_prosuvannia', 'r21_prydbannia', 'r22_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
