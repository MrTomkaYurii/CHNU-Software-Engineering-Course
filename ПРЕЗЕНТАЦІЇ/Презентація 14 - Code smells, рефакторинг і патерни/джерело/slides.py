# -*- coding: utf-8 -*-
"""Зміст презентації 14. Кожен розділ лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_refaktoryng', 'r02_borh', 'r03_protses', 'r04_uspadkovanyi', 'r05_srp_ocp', 'r06_lsp_isp', 'r07_dip', 'r08_zapakh', 'r09_rozduvalnyky', 'r10_porushnyky', 'r11_zminy', 'r12_antypaterny', 'r13_metody', 'r14_dani', 'r15_patern', 'r16_strategy_state', 'r17_stvorennia', 'r18_obhortky', 'r19_zviazky', 'r20_vybir', 'r21_naskriznyi', 'r22_instrumenty', 'r23_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
