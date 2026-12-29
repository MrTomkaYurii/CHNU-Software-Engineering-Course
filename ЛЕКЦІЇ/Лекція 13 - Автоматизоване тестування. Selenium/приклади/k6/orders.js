// Навантаження на API крамниці: 50 віртуальних покупців. Пороги перетворюють вимоги на перевірку: k6 завершиться з кодом 99, якщо їх порушено.
import http from 'k6/http';
import { check, sleep } from 'k6';

const URL = __ENV.SITE || 'http://127.0.0.1:5600';
const json = { headers: { 'Content-Type': 'application/json' } };

export const options = {
  stages: [{ duration: '5s', target: 50 }, { duration: '20s', target: 50 }, { duration: '5s', target: 0 }],
  thresholds: { http_req_failed: ['rate<0.01'], 'http_req_duration{name:catalog}': ['p(95)<300'], 'http_req_duration{name:order}': ['p(95)<100'] },
};

export default function () {
  check(http.get(`${URL}/api/products`, { tags: { name: 'catalog' } }), { 'товарів п’ять': r => r.json().length === 5 });
  http.post(`${URL}/api/cart/add/TEA`, null, { tags: { name: 'cart' } });
  const order = http.post(`${URL}/api/orders`, JSON.stringify({ phone: '+380501234567', storeId: 1, payment: 'cash', gift: false }), { ...json, tags: { name: 'order' } });
  check(order, { 'замовлення прийнято': r => r.status === 200, 'сума 200': r => r.json().total === 200 });
  sleep(1);
}
