# -*- coding: utf-8 -*-
"""Зміст презентації 16. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_ideia', 'r02_rivni', 'r03_praktyky', 'r04_praportsi', 'r05_konveier', 'r06_platformy', 'r07_model', 'r08_tryhery', 'r09_dani', 'r10_dotnet', 'r11_shvydkist', 'r12_povtorne', 'r13_reiestr', 'r14_seredovyshcha', 'r15_stratehii', 'r16_vidkat', 'r17_baza', 'r18_kramnytsia', 'r19_iac', 'r20_gitops', 'r21_devsecops', 'r22_lantsiuh', 'r23_metryky', 'r24_pomylky', 'r25_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    deckkit.KIND['case'] = ('Кейс «Крамниця»', 'gray')
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
