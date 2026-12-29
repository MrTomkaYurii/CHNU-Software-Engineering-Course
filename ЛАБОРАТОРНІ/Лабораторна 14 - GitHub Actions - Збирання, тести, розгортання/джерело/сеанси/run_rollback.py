# -*- coding: utf-8 -*-
"""Крок 11: відкат. deploy.yml уже записав версію 1.8.0 поверх 1.9.0."""
from runner import session
session('rollback', '''
! git fetch -q origin
> git log origin/production --oneline
> ./scripts/agent.ps1 -Once
''')
