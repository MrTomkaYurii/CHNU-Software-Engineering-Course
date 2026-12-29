# -*- coding: utf-8 -*-
"""Крок 10: агент до першого розгортання (сховище без гілки production) і перше розгортання в порожній простір shop."""
from runner import session
session('agent0', '''
! rm -rf /tmp/noprod.git /tmp/noprod; git clone -q --bare --single-branch -b main /srv/git/shop.git /tmp/noprod.git; git clone -q /tmp/noprod.git /tmp/noprod
cd /tmp/noprod
> ./scripts/agent.ps1 -Once
''')
session('agent1', '> ./scripts/agent.ps1 -Once')
session('agentcheck', '''
> kubectl -n shop get deployment api -o jsonpath='{.spec.template.spec.containers[0].image}'
! git fetch -q
> git log origin/production -1 --format='%an, %s, %b'
> ./smoke.ps1 -Url http://localhost:5090
''')
