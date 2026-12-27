# -*- coding: utf-8 -*-
"""Усі рисунки лабораторної 5: python figs.py"""
import subprocess, sys, os
D = os.path.dirname(os.path.realpath(__file__))
for n in ('vzaiemodiia', 'teoriia'): subprocess.run([sys.executable, os.path.join(D, n + '.py')], check=True)
