# -*- coding: utf-8 -*-
"""Зміст презентації 15. Кожен розділ лекції лежить в окремому файлі."""
import importlib
import deckkit
PARTS = ['r01_konteiner', 'r02_yadro', 'r03_rushii', 'r04_zhyttia', 'r05_obraz', 'r06_dockerfile', 'r07_dotnet', 'r08_bezpeka', 'r09_dani', 'r10_merezhi', 'r11_compose', 'r12_orkestratsiia', 'r13_klaster', 'r14_pod', 'r15_deployment', 'r16_service', 'r17_vkhid', 'r18_konfih', 'r19_proby', 'r20_masshtab', 'r21_zakhyst', 'r22_helm', 'r23_diahnostyka', 'r24_zakriplennia']
def build(d):
    deckkit.Slide.SAME = True
    deckkit.KIND['case'] = ('Кейс «Крамниця»', 'gray')
    for p in PARTS:
        try: m = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p: raise
            continue
        m.build(d)
