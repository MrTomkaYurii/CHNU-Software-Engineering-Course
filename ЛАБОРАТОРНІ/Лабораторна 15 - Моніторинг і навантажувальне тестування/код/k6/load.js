// Звичайне навантаження: чи виконано НФВ-1 за 200 одночасних користувачів.
//   docker compose run --rm -e NAME=before k6 run load.js
// Змінні: USERS (200), RAMP (60 с розігріву, у підсумок не йде),
//         DURATION (180 с вимірювання; за НФВ-1 це 600)
import exec from 'k6/execution';
import {
  LIMIT, openCatalog, placeOrder, pause, report, values, ms, percent, stats,
} from './shop.js';

const USERS = Number(__ENV.USERS || 200);
const RAMP = Number(__ENV.RAMP || 60);
const DURATION = Number(__ENV.DURATION || 180);

export const options = {
  scenarios: {
    buyers: {
      executor: 'ramping-vus', startVUs: 0, gracefulStop: '10s', gracefulRampDown: '10s',
      stages: [
        { duration: `${RAMP}s`, target: USERS },
        { duration: `${DURATION}s`, target: USERS },
      ],
    },
  },
  thresholds: {
    'page_open{phase:main}': [`p(95)<=${LIMIT}`],
    'page_failed{phase:main}': ['rate<0.01'],
  },
  summaryTrendStats: stats,
};

export default function () {
  const phase = exec.instance.currentTestRunDuration < RAMP * 1000 ? 'ramp' : 'main';
  const store = openCatalog({ phase });
  if (Math.random() < 0.05) placeOrder(store);
  pause();
}

export function handleSummary(data) {
  const t = values(data, 'page_open{phase:main}'), failed = values(data, 'page_failed{phase:main}').rate;
  const perSecond = t.count / DURATION, ok = t['p(95)'] <= LIMIT && failed < 0.01;
  return report(data,
    `Покупців ${USERS}, вимірювали ${DURATION} с після розігріву ${RAMP} с\n` +
    `  відкрито сторінок    ${t.count} (${perSecond.toFixed(1)} за секунду)\n` +
    `  середнє              ${ms(t.avg)}\n` +
    `  половина, до         ${ms(t.med)}\n` +
    `  95 %, до             ${ms(t['p(95)'])}\n` +
    `  найдовше             ${ms(t.max)}\n` +
    `  не відкрилося        ${percent(failed)}\n` +
    `НФВ-1 (95 % сторінок до 2 с): ${ok ? 'ВИКОНАНО' : 'НЕ ВИКОНАНО'}`,
    { kind: 'load', users: USERS, seconds: DURATION, pages: t.count, perSecond, avg: t.avg, med: t.med,
      p95: t['p(95)'], max: t.max, failed, ok });
}
