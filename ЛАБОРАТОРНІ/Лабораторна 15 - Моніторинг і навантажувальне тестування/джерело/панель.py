# -*- coding: utf-8 -*-
"""Складає код/monitoring/grafana/dashboards/shop.json. python панель.py"""
import json, os
H = os.path.dirname(os.path.realpath(__file__))
OUT = os.path.join(H, '..', 'код', 'monitoring', 'grafana', 'dashboards', 'shop.json')
DS = {'type': 'prometheus', 'uid': 'prometheus'}
D = 'http_server_request_duration_seconds'; CAT = 'http_route="api/catalog"'
BLUE, GREEN, ORANGE, RED, GREY = '#3274D9', '#56A64B', '#E0752D', '#C4162A', '#8E8E8E'
n = 0

def panel(kind, title, about, x, y, w, h, targets, unit, thresholds=None, line=False, top=None, colors=None, options=None, decimals=None, soft=None):
    global n; n += 1
    steps = [{'color': 'text' if kind == 'timeseries' else GREEN, 'value': None}] + [{'color': c, 'value': v} for v, c in thresholds or []]
    d = {'unit': unit, 'min': 0, 'thresholds': {'mode': 'absolute', 'steps': steps}, 'noValue': 'немає даних'}
    if top is not None: d['max'] = top
    if decimals is not None: d['decimals'] = decimals
    if kind == 'timeseries':
        d['custom'] = {'lineWidth': 2, 'fillOpacity': 8, 'showPoints': 'never', 'spanNulls': False,
                       'thresholdsStyle': {'mode': 'dashed' if line else 'off'}}
        if soft: d['custom']['axisSoftMax'] = soft
        d['color'] = {'mode': 'palette-classic'}
        o = {'legend': {'displayMode': 'list', 'placement': 'bottom'}, 'tooltip': {'mode': 'multi', 'sort': 'desc'}}
    else:
        d['color'] = {'mode': 'thresholds'}
        o = {'reduceOptions': {'calcs': ['lastNotNull']}, 'colorMode': 'value', 'graphMode': 'none', 'textMode': 'value'}
    over = [{'matcher': {'id': 'byName', 'options': k}, 'properties': [{'id': 'color', 'value': {'mode': 'fixed', 'fixedColor': c}}]}
            for k, c in (colors or {}).items()]
    return {'id': n, 'type': kind, 'title': title, 'description': about, 'datasource': DS, 'gridPos': {'x': x, 'y': y, 'w': w, 'h': h},
            'fieldConfig': {'defaults': d, 'overrides': over}, 'options': o | (options or {}),
            'targets': [{'refId': chr(65 + i), 'datasource': DS, 'expr': e, 'legendFormat': l} for i, (l, e) in enumerate(targets)]}

def row(title, y):
    global n; n += 1
    return {'id': n, 'type': 'row', 'title': title, 'collapsed': False, 'gridPos': {'x': 0, 'y': y, 'w': 24, 'h': 1}, 'panels': []}

q = lambda p: f'histogram_quantile({p}, sum by (le) (rate({D}_bucket{{{CAT}}}[30s])))'
cpu = 'clamp_max(sum(rate(dotnet_process_cpu_time_seconds_total[30s])) / max(dotnet_process_cpu_count), 1)'
err = f'(sum(rate({D}_count{{http_response_status_code=~"5.."}}[30s])) or vector(0)) / sum(rate({D}_count[30s]))'
P = [
    panel('stat', 'Потік', 'Скільки запитів за секунду обробляє застосунок', 0, 0, 5, 4, [('', f'sum(rate({D}_count[30s]))')], 'reqps', decimals=1),
    panel('stat', 'Помилки', 'Частка відповідей 5xx', 5, 0, 5, 4, [('', err)], 'percentunit', [(0.01, RED)], decimals=1),
    panel('stat', '95 % каталогу, до', 'Межа НФВ-1: 2 секунди', 10, 0, 5, 4, [('', q(.95))], 's', [(1, ORANGE), (2, RED)]),
    panel('stat', 'Процесор', 'Частка дозволеного процесорного часу', 15, 0, 5, 4, [('', cpu)], 'percentunit', [(.7, ORANGE), (.9, RED)], top=1, decimals=0),
    panel('stat', 'Сповіщення', 'Правила з файлу rules.yml, що спрацювали', 20, 0, 4, 4, [('', 'count(ALERTS{alertstate="firing"}) or vector(0)')], 'none', [(1, RED)], decimals=0),
    row('Чотири головні показники', 4),
    panel('timeseries', 'Потік: запитів за секунду', 'За адресами. Файли сторінки віддає той самий застосунок', 0, 5, 12, 8,
          [('{{http_route}}', f'sum by (http_route) (rate({D}_count{{http_route!=""}}[30s]))'), ('файли сторінки', f'sum(rate({D}_count{{http_route=""}}[30s]))')], 'reqps',
          colors={'api/catalog': BLUE, 'api/orders': ORANGE, 'api/orders/{number}': GREEN, 'файли сторінки': GREY}),
    panel('timeseries', 'Помилки: частка відповідей 5xx', 'Пунктир: 1 %', 12, 5, 12, 8, [('5xx', err)], 'percentunit', [(.01, RED)], True, colors={'5xx': RED}, soft=.05),
    panel('timeseries', 'Затримка каталогу', 'Процентилі за останні 30 секунд. Пунктир: межа НФВ-1', 0, 13, 12, 8,
          [('половина, до', q(.5)), ('95 %, до', q(.95)), ('99 %, до', q(.99))], 's', [(2, RED)], True, colors={'половина, до': GREEN, '95 %, до': BLUE, '99 %, до': GREY}),
    panel('timeseries', 'Насиченість: чого бракує', 'Частка від дозволеного: процесор застосунку, з\'єднання з базою', 12, 13, 12, 8,
          [('процесор', cpu), ('з\'єднання з базою', 'sum(db_client_connection_count{db_client_connection_state="used"}) / max(db_client_connection_max)')],
          'percentunit', [(.9, RED)], True, 1, {'процесор': ORANGE, 'з\'єднання з базою': BLUE}),
    row('Подробиці', 21),
    panel('timeseries', 'Частка відповідей каталогу, довших за 2 с', 'За цим рядом спрацьовує CatalogSlow. Пунктир: 5 %', 0, 22, 8, 7, [('довші за 2 с', 'shop:catalog_slow:ratio')], 'percentunit', [(.05, RED)], True, 1, {'довші за 2 с': BLUE}),
    panel('timeseries', 'Черга: запити в роботі', 'Прийнято, але відповіді ще немає; черга за з\'єднанням із базою', 8, 22, 8, 7,
          [('у роботі', 'sum(http_server_active_requests)'), ('чекають на базу', 'sum(db_client_connection_npgsql_pending_requests)')], 'none', colors={'у роботі': BLUE, 'чекають на базу': ORANGE}),
    panel('timeseries', 'Пам\'ять застосунку', 'Робочий набір процесу; дозволено 1 ГБ', 16, 22, 8, 7, [('пам\'ять', 'sum(dotnet_process_memory_working_set_bytes)')], 'bytes', colors={'пам\'ять': BLUE}),
    row('Навантаження k6 (порожньо, доки сценарій не запущено)', 29),
    panel('timeseries', 'Віртуальні покупці', 'Скільки покупців зараз удає k6', 0, 30, 12, 7, [('покупців', 'sum(k6_vus{job="k6"})')], 'none', colors={'покупців': BLUE}),
    panel('timeseries', 'Сторінка очима покупця: 95 %, до', 'HTML, стилі, сценарій і каталог разом. Усе, що довше за 10 с, тут показано як 10 с; точні числа друкує сам k6', 12, 30, 12, 7,
          [('сторінка', 'histogram_quantile(0.95, sum by (le) (rate(k6_page_open_milliseconds_bucket[30s])))')], 'ms', [(2000, RED)], True, colors={'сторінка': BLUE}),
]
json.dump({'uid': 'shop', 'title': 'Система замовлень', 'tags': ['ТСПП'], 'timezone': 'browser', 'schemaVersion': 41, 'version': 1, 'refresh': '5s',
           'time': {'from': 'now-15m', 'to': 'now'}, 'editable': True, 'graphTooltip': 1, 'panels': P}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('панелей', len(P))
