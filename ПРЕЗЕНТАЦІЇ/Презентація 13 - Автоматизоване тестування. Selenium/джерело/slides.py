# -*- coding: utf-8 -*-
"""Зміст презентації 13. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_avtomatyzatsiia', 'r02_stratehiia', 'r03_okupnist', 'r04_arkhitektura', 'r05_instrumenty', 'r06_istoriia', 'r07_protokol', 'r08_pershyi', 'r09_dom', 'r10_lokatory', 'r11_css', 'r12_xpath', 'r13_ochikuvannia', 'r14_formy', 'r15_konteksty', 'r16_storinky', 'r17_dani', 'r18_nestabilni', 'r19_grid', 'r20_playwright', 'r21_inshi', 'r22_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
