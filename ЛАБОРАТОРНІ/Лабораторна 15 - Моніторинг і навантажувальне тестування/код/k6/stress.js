// Стрес: щосходинки вдвічі більше покупців, доки система не здасться.
//   docker compose run --rm -e NAME=stress-before k6 run stress.js
// Змінні: FROM (10 покупців), STEPS (8 сходинок), SECONDS (30 с на сходинку)
import { LIMIT, THINK, openCatalog, report, values, ms, percent, row, stats } from './shop.js';

const FROM = Number(__ENV.FROM || 10), STEPS = Number(__ENV.STEPS || 8), SECONDS = Number(__ENV.SECONDS || 30);
const steps = [...Array(STEPS).keys()].map(i => FROM * 2 ** i);

const scenarios = {}, thresholds = {};
steps.forEach((users, i) => {
  // Покупці приходять, хоч би як повільно відповідав сервер: users / 10 сторінок за секунду.
  scenarios[`s${users}`] = {
    executor: 'constant-arrival-rate', rate: users, timeUnit: `${THINK}s`, duration: `${SECONDS}s`,
    startTime: `${i * SECONDS}s`, gracefulStop: '0s', preAllocatedVUs: 20, maxVUs: 300, tags: { users: String(users) },
  };
  // Удвічі гірше за межу: далі чекати нема чого, зупиняємо весь прогін.
  thresholds[`page_open{users:${users}}`] = [
    { threshold: `p(95)<${2 * LIMIT}`, abortOnFail: true, delayAbortEval: `${i * SECONDS + SECONDS / 2}s` }];
  thresholds[`page_failed{users:${users}}`] = ['rate<0.01'];
});

export const options = { scenarios, thresholds, summaryTrendStats: stats };

export default () => { openCatalog(); };

export function handleSummary(data) {
  const list = steps.map(users => {
    const t = values(data, `page_open{users:${users}}`), failed = values(data, `page_failed{users:${users}}`).rate;
    return { users, asked: users / THINK, pages: t.count || 0, med: t.med, p95: t['p(95)'], failed: failed || 0,
             ok: t.count > 0 && t['p(95)'] <= LIMIT && failed < 0.01 };
  }).filter(s => s.pages > 0);
  const good = list.filter(s => s.ok).map(s => s.users);
  const last = good.length ? Math.max(...good) : 0;
  let text = row([['покупців', 9], ['сторінок/с', 11], ['відкрито', 9], ['половина до', 12], ['95 % до', 9], ['помилок', 8], ['НФВ-1', 6]]);
  for (const s of list) text += row([[s.users, 9], [s.asked, 11], [s.pages, 9], [ms(s.med), 12], [ms(s.p95), 9], [percent(s.failed), 8], [s.ok ? 'так' : 'НІ', 6]]);
  return report(data, text + `Остання сходинка, де вимогу виконано: ${last || 'жодна'}`, { kind: 'stress', limit: last, steps: list });
}
