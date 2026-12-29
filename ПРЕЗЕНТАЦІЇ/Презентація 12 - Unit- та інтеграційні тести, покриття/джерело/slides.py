# -*- coding: utf-8 -*-
"""Зміст презентації 12. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_modulnyi', 'r02_budova', 'r03_biblioteky', 'r04_xunit', 'r05_vlastyvosti', 'r06_chas', 'r07_dublery', 'r08_moq', 'r09_dal', 'r10_bll', 'r11_api', 'r12_mezha', 'r13_fabryka', 'r14_baza', 'r15_postman', 'r16_pokryttia', 'r17_mutanty', 'r18_zvit', 'r19_tdd', 'r20_yakist', 'r21_kod', 'r22_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
