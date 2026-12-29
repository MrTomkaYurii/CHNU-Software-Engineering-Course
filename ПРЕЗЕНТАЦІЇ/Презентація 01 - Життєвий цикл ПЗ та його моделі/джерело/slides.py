# -*- coding: utf-8 -*-
"""Зміст презентації 01. Кожен розділ лекції лежить в окремому файлі."""
import importlib
PARTS = ['r1_vyrib', 'r2_zhc', 'r3_poslidovni', 'r4_iteratyvni', 'r5_vybir', 'r6_zakriplennya']
def build(d):
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
