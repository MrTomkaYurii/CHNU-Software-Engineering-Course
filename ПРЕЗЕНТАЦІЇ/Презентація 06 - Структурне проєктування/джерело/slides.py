# -*- coding: utf-8 -*-
"""Зміст презентації 06. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_pidkhid', 'r02_moduli', 'r03_metody', 'r04_idef0', 'r05_idef0_keis', 'r06_dfd', 'r07_dfd_keis', 'r08_idef3', 'r09_bpmn', 'r10_idef1x', 'r11_normalizatsiia', 'r12_epc_aris', 'r13_case', 'r14_obiekty', 'r15_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
