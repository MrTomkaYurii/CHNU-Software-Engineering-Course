import http from 'k6/http';

// 10 замовлень і 20 переглядів каталогу щосекунди, незалежно від того, чи встигає крамниця.
// Покупець чекає 10 секунд і йде: timeout.
const duration = __ENV.DURATION || '5m';
const base = __ENV.BASE_URL || 'http://host.docker.internal:5080';
export const options = {
  discardResponseBodies: true,
  scenarios: {
    orders: { executor: 'constant-arrival-rate', exec: 'order', rate: 10, duration, preAllocatedVUs: 120, maxVUs: 200 },
    catalog: { executor: 'constant-arrival-rate', exec: 'catalog', rate: 20, duration, preAllocatedVUs: 10, maxVUs: 50 },
  },
};
export function order() {
  http.post(`${base}/api/v2/orders`, JSON.stringify({ shop: 'Центр', goodsId: 1, quantity: 2 }),
    { headers: { 'Content-Type': 'application/json' }, timeout: '10s', tags: { name: 'order' } });
}
export function catalog() { http.get(`${base}/catalog`, { tags: { name: 'catalog' } }); }
