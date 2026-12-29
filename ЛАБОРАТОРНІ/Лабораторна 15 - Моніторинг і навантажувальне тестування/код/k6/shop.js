// Спільне для трьох сценаріїв: що робить покупець, що міряємо, як друкуємо підсумок.
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Trend, Rate } from 'k6/metrics';

export const BASE = __ENV.BASE_URL || 'http://localhost:5080';
export const THINK = 10;                                 // с: лекція 5, сторінка раз на 10 секунд
export const LIMIT = 2000;                               // мс: межа НФВ-1

export const pageOpen = new Trend('page_open', true);    // сторінка каталогу цілком
export const pageFailed = new Rate('page_failed');       // частка сторінок, що не відкрилися

// Браузер спершу бере HTML, тоді одночасно решту. Сторінка готова, коли прийшло все.
export function openCatalog(tags = {}) {
  const store = Math.random() < 0.5 ? 1 : 2;
  const started = Date.now();
  const html = http.get(`${BASE}/`, { tags: { name: 'сторінка' } });
  const rest = http.batch([
    ['GET', `${BASE}/shop.css`, null, { tags: { name: 'стилі' } }],
    ['GET', `${BASE}/shop.js`, null, { tags: { name: 'сценарій' } }],
    ['GET', `${BASE}/api/catalog?storeId=${store}`, null, { tags: { name: 'каталог' }, timeout: '30s' }],
  ]);
  const ok = check(rest[2], {
    'каталог прийшов цілий': r => r.status === 200 && r.body.includes('GEN-3994'),
  }) && html.status === 200 && rest[0].status === 200 && rest[1].status === 200;
  pageOpen.add(Date.now() - started, tags);
  pageFailed.add(!ok, tags);
  return store;
}

// Кожен двадцятий покупець оформлює замовлення й відкриває його.
export function placeOrder(store) {
  const sku = 'GEN-' + String(1 + Math.floor(Math.random() * 3994)).padStart(4, '0');
  const phone = '+380501234567';
  const placed = http.post(`${BASE}/api/orders`, JSON.stringify({
    storeId: store, name: 'Навантаження', phone, email: 'load@example.com', lines: [{ sku, quantity: 1 }],
  }), { headers: { 'Content-Type': 'application/json' }, tags: { name: 'оформлення' } });
  if (!check(placed, { 'замовлення оформлено': r => r.status === 201 })) return;
  const number = placed.json('orderNumber');
  http.get(`${BASE}/api/orders/${number}?phone=${encodeURIComponent(phone)}`, { tags: { name: 'замовлення' } });
}

export const pause = () => sleep(THINK * (0.5 + Math.random()));       // від 5 до 15 с, у середньому 10

// ---- підсумок ----
const ms = v => v === undefined ? '-' : v >= 9995 ? `${(v / 1000).toFixed(1)} с` : `${(v / 1000).toFixed(2)} с`;
const percent = v => `${(100 * (v || 0)).toFixed(1)} %`;
export const values = (data, name) => (data.metrics[name] || { values: {} }).values;
export const row = cells => cells.map(([text, width]) => String(text).padStart(width)).join('  ') + '\n';
export { ms, percent };

// Підсумок на екран і у файл results/НАЗВА.json, щоб потім порівняти прогони.
export function report(data, text, result) {
  const name = __ENV.NAME || 'run';
  const file = JSON.stringify({ name, time: new Date().toISOString(), ...result }, null, 2);
  return { stdout: `\n${text}\n`, [`/results/${name}.json`]: file };
}
export const stats = ['avg', 'med', 'p(95)', 'p(99)', 'max', 'count'];
