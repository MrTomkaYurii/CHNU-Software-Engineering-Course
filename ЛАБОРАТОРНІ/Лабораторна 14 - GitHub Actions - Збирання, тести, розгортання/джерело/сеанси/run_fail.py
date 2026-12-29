# -*- coding: utf-8 -*-
"""Крок 11: версія, якій бракує секрету. У робочому кластері стоїть 1.7.0, у гілці production уже 1.8.0."""
from runner import session
session('fail', '> ./scripts/agent.ps1 -Once')
