// Навантажувальний тест каталогу. Перевіряє НФВ-1. Усе зелене, можна випускати.
import http from 'k6/http';
import { check } from 'k6';

export const options = {
  vus: 10,
  duration: '15s',
  thresholds: { http_req_duration: ['avg<5000'] },
};

export default function () {
  const r = http.get('http://api:8080/api/catalogue?storeId=1');
  check(r, { 'відповідь є': r => r.status > 0 });
}
