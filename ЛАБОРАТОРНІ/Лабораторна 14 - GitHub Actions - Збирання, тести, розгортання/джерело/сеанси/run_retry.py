# -*- coding: utf-8 -*-
"""Крок 11: секрет додано, те саме розгортання вдруге."""
from runner import session
session('retry', '''
! grep -q MAIL_PASSWORD .env || echo MAIL_PASSWORD=poshta-na-probu >> .env; grep -vE '^SHOP_|^#|^$' .env > /tmp/env3
>> kubectl -n shop create secret generic shop-secret --from-env-file=.env --dry-run=client -o yaml | kubectl apply -f - ~ configured
> kubectl annotate namespace shop tspp/commit-
> ./scripts/agent.ps1 -Once
''')
