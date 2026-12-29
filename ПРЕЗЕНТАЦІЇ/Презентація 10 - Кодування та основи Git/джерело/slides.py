# -*- coding: utf-8 -*-
"""Зміст презентації 10. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_konstruiuvannia', 'r02_zakhyst', 'r03_konfihuratsiia', 'r04_systemy', 'r05_nalashtuvannia', 'r06_obiekty', 'r07_hraf', 'r08_oblasti', 'r09_tsykl', 'r10_istoriia', 'r11_skasuvannia', 'r12_mitky', 'r13_hilky', 'r14_zlyttia', 'r15_konflikty', 'r16_rebase', 'r17_viddaleni', 'r18_server', 'r19_zapyty', 'r20_protsesy', 'r21_zasoby', 'r22_tyzhden', 'r23_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
