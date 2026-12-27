# -*- coding: utf-8 -*-
"""Зміст презентації 08. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_proval', 'r02_protses', 'r03_vymohy', 'r04_oblast', 'r05_teksty', 'r06_prydatnist', 'r07_keis', 'r08_model2', 'r09_poslidovnist', 'r10_grasp', 'r11_klasy', 'r12_dodatkovi', 'r13_kod', 'r14_mezhi', 'r15_navishcho', 'r16_wmc', 'r17_cbo', 'r18_chysla', 'r19_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
