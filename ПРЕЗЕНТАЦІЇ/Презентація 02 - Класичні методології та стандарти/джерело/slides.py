# -*- coding: utf-8 -*-
"""Зміст презентації 02. Кожен розділ лекції лежить в окремому файлі."""
import importlib
PARTS = ['r1_metodolohiya', 'r2_rad', 'r3_up', 'r4_msf', 'r5_yakist', 'r6_standarty', 'r7_zakriplennya']
def build(d):
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
