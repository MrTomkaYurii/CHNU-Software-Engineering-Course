# -*- coding: utf-8 -*-
"""Складає колекції та середовище Postman у теку код/postman. Запуск: python postman.py"""
import json, os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'код', 'postman')
SCHEMA = 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'

def script(kind, text): return {'listen': kind, 'script': {'type': 'text/javascript', 'exec': text.strip('\n').split('\n')}}

def req(name, method, path, tests, body=None, headers=None, auth=None, query=None):
    raw = '{{baseUrl}}/' + path; url = {'raw': raw, 'host': ['{{baseUrl}}'], 'path': path.split('/')}
    if query:
        url['raw'] += '?' + '&'.join(f'{k}={v}' for k, v in query.items()); url['query'] = [{'key': k, 'value': v} for k, v in query.items()]
    r = {'method': method, 'header': [{'key': k, 'value': v} for k, v in (headers or {}).items()], 'url': url}
    if auth: r['auth'] = {'type': 'bearer', 'bearer': [{'key': 'token', 'value': auth, 'type': 'string'}]}
    if body is not None: r['body'] = {'mode': 'raw', 'raw': body, 'options': {'raw': {'language': 'json'}}}
    return {'name': name, 'event': [script('test', tests)], 'request': r}

def collection(name, items, about, events=(), variables=()):
    return {'info': {'name': name, 'description': about, 'schema': SCHEMA}, 'item': items, 'event': list(events),
            'variable': [{'key': v, 'value': ''} for v in variables]}

def order(sku='CHO-01', quantity='2', phone='{{phone}}'):
    return ('{\n  "storeId": 1,\n  "name": "Олена",\n  "phone": "%s",\n  "email": "olena@example.com",\n'
            '  "lines": [ { "sku": "%s", "quantity": %s } ]\n}') % (phone, sku, quantity)

def status(code): return f'pm.test("Код {code}", () => pm.response.to.have.status({code}));\n'
PROBLEM = 'pm.test("Форма problem+json", () =>\n    pm.expect(pm.response.headers.get("Content-Type")).to.include("problem+json"));\n'

common = script('test', '''
// Виконується після кожного запиту колекції
pm.test("Відповідь швидша за 2 секунди", () => pm.expect(pm.response.responseTime).to.be.below(2000));
pm.test("Внутрішніх подробиць немає", () => pm.expect(pm.response.text()).to.not.include("   at "));
''')

happy = [
    req('1. Каталог', 'GET', 'api/catalog', status(200) + '''
const chocolate = pm.response.json().find(g => g.sku === "CHO-01");
pm.test("Шоколад є в каталозі й має ціну", () => pm.expect(chocolate.price).to.be.above(0));
pm.collectionVariables.set("price", chocolate.price);          // знадобиться в запиті 3
''', query={'storeId': '1'}),
    req('2. Оформити', 'POST', 'api/orders', status(201) + '''
const body = pm.response.json();
pm.test("Номер має вигляд Z-0001", () => pm.expect(body.orderNumber).to.match(/^Z-\\d{4,}$/));
pm.test("Location веде на це замовлення", () =>
    pm.expect(pm.response.headers.get("Location")).to.include(body.orderNumber));
pm.collectionVariables.set("orderNumber", body.orderNumber);   // передаємо наступним запитам
''', body=order()),
    req('3. Прочитати', 'GET', 'api/orders/{{orderNumber}}', status(200) + '''
const body = pm.response.json();
pm.test("Стан Placed", () => pm.expect(body.state).to.eql("Placed"));
pm.test("Сума дорівнює двом цінам", () =>
    pm.expect(body.total).to.eql(2 * pm.collectionVariables.get("price")));
pm.test("Телефону у відповіді немає", () => pm.expect(body).to.not.have.property("phone"));
pm.collectionVariables.set("total", body.total);
''', query={'phone': '{{phoneInUrl}}'}),
    req('4. Банк повідомляє про оплату', 'POST', 'api/payments', status(200) + '''
pm.test("Оплату прийнято", () => pm.expect(pm.response.json().outcome).to.eql("Accepted"));
''', body='{\n  "orderNumber": "{{orderNumber}}",\n  "operationId": "op-{{$guid}}",\n  "amount": {{total}},\n  "approved": true\n}',
        headers={'X-Bank-Key': '{{bankKey}}'}),
    req('5. Одержати код видачі', 'GET', 'api/orders/{{orderNumber}}', status(200) + '''
const body = pm.response.json();
pm.test("Код складається з чотирьох цифр", () => pm.expect(body.pickupCode).to.match(/^\\d{4}$/));
pm.collectionVariables.set("pickupCode", body.pickupCode);
''', query={'phone': '{{phoneInUrl}}'}),
    req('6. Вхід касира', 'POST', 'api/auth/login', status(200) + '''
pm.collectionVariables.set("token", pm.response.json().token);
''', body='{\n  "login": "cashier1",\n  "password": "{{password}}"\n}'),
    req('7. Зібрати', 'POST', 'api/store/orders/{{orderNumber}}/ready', status(204), auth='{{token}}'),
    req('8. Видати за кодом', 'POST', 'api/store/orders/{{orderNumber}}/issue', status(204),
        body='{\n  "code": "{{pickupCode}}"\n}', auth='{{token}}'),
    req('9. Перевірити стан', 'GET', 'api/orders/{{orderNumber}}', status(200) + '''
pm.test("Стан Issued", () => pm.expect(pm.response.json().state).to.eql("Issued"));
''', query={'phone': '{{phoneInUrl}}'}),
]
errors = [
    req('400. Хибний телефон', 'POST', 'api/orders', status(400) + PROBLEM + '''
pm.test("Названо поле Phone", () => pm.expect(pm.response.json().errors).to.have.property("Phone"));
''', body=order(phone='0501234567')),
    req('401. Список без токена', 'GET', 'api/store/orders', status(401) + '''
pm.test("Сервер каже, чого бракує", () =>
    pm.expect(pm.response.headers.get("WWW-Authenticate")).to.include("Bearer"));
'''),
    req('403. Касир змінює ціну', 'PUT', 'api/catalog/CHO-01/price', status(403), body='{\n  "price": 1\n}', auth='{{token}}'),
    req('404. Немає такого замовлення', 'GET', 'api/orders/Z-9999', status(404) + PROBLEM, query={'phone': '{{phoneInUrl}}'}),
    req('409. Видати вдруге', 'POST', 'api/store/orders/{{orderNumber}}/issue', status(409) + PROBLEM + '''
pm.test("Пояснення зрозуміле касирові", () =>
    pm.expect(pm.response.json().detail).to.eql("Замовлення вже видане"));
''', body='{\n  "code": "{{pickupCode}}"\n}', auth='{{token}}'),
    req('409. Товару бракує', 'POST', 'api/orders', status(409) + '''
pm.test("Названо, скільки лишилося", () => {
    const shortage = pm.response.json().shortages[0];
    pm.expect(shortage.sku).to.eql("COF-01");
    pm.expect(shortage.available).to.be.below(99);
});
''', body=order(sku='COF-01', quantity='99')),
]
shop = collection('Система замовлень',
    [{'name': 'Шлях замовлення', 'item': happy}, {'name': 'Відмови', 'item': errors}],
    'Лабораторна робота 9. Запускайте цілком і по порядку: кожен запит бере дані з попереднього.',
    [common], ['price', 'orderNumber', 'total', 'pickupCode', 'token'])

phones = collection('Телефони з файла', [req('Замовлення з телефоном', 'POST', 'api/orders', '''
const expected = Number(pm.iterationData.get("code"));
pm.test(`${pm.iterationData.get("why")}: ${expected}`, () => pm.response.to.have.status(expected));
if (expected === 400)
    pm.test("Винен саме телефон", () =>
        pm.expect(Object.keys(pm.response.json().errors)).to.eql(["Phone"]));
''', body=order(quantity='1'))], 'Один запит, а дані беруться з phones.csv.')

env = {'name': 'Локально', 'values': [{'key': k, 'value': v, 'type': t, 'enabled': True} for k, v, t in [
    ('baseUrl', 'http://localhost:5080', 'default'), ('phone', '+380501234567', 'default'),
    ('phoneInUrl', '%2B380501234567', 'default'), ('password', 'Shop-2026', 'secret'), ('bankKey', 'local-bank-key', 'secret')]],
    '_postman_variable_scope': 'environment'}

os.makedirs(OUT, exist_ok=True)
for name, data in [('shop.postman_collection.json', shop), ('phones.postman_collection.json', phones), ('local.postman_environment.json', env)]:
    open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
