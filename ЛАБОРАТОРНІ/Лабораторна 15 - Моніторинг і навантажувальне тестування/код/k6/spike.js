// Стрибок: спокій, раптовий розпродаж, знову спокій. Дивимося, чи система одужує сама і як швидко.
//   docker compose run --rm -e NAME=spike k6 run spike.js
// Змінні: USERS (50 звичайних покупців), SPIKE (500 під час розпродажу)
import exec from 'k6/execution';
import { LIMIT, THINK, openCatalog, report, values, ms, percent, row, stats } from './shop.js';

const USERS = Number(__ENV.USERS || 50), SPIKE = Number(__ENV.SPIKE || 500);
const BEFORE = 30, HIGH = 60, AFTER = 120, WINDOW = 10, TOTAL = BEFORE + HIGH + AFTER;
const windows = [...Array(TOTAL / WINDOW).keys()].map(i => i * WINDOW);

const thresholds = {};
for (const w of windows) {                               // без порогу k6 не показує окремих проміжків
  thresholds[`page_open{at:${w}}`] = ['max>=0'];
  thresholds[`page_failed{at:${w}}`] = ['rate<=1'];
}

export const options = {
  scenarios: {
    sale: {
      executor: 'ramping-arrival-rate', startRate: USERS, timeUnit: `${THINK}s`, preAllocatedVUs: 50, maxVUs: 400,
      stages: [
        { duration: `${BEFORE}s`, target: USERS }, { duration: '1s', target: SPIKE },
        { duration: `${HIGH - 2}s`, target: SPIKE }, { duration: '1s', target: USERS },
        { duration: `${AFTER}s`, target: USERS },
      ],
    },
  },
  thresholds, summaryTrendStats: stats,
};

export default function () {
  const second = exec.instance.currentTestRunDuration / 1000;
  openCatalog({ at: String(Math.min(TOTAL - WINDOW, Math.floor(second / WINDOW) * WINDOW)) });
}

export function handleSummary(data) {
  const list = windows.map(w => ({
    at: w, users: w >= BEFORE && w < BEFORE + HIGH ? SPIKE : USERS,
    pages: values(data, `page_open{at:${w}}`).count || 0, p95: values(data, `page_open{at:${w}}`)['p(95)'],
    failed: values(data, `page_failed{at:${w}}`).rate || 0,
  }));
  const bad = s => s.pages === 0 || s.p95 > LIMIT || s.failed >= 0.01;       // нуль сторінок це теж погано
  const lastBad = list.filter(s => s.at >= BEFORE && bad(s)).pop();
  const recovery = lastBad ? Math.max(0, lastBad.at + WINDOW - BEFORE - HIGH) : 0;
  const never = lastBad && lastBad.at === TOTAL - WINDOW;
  let text = row([['початок', 8], ['покупців', 9], ['відкрито', 9], ['95 % до', 9], ['помилок', 8], ['', 0]]);
  for (const s of list) text += row([[`${s.at} с`, 8], [s.users, 9], [s.pages, 9], [ms(s.p95), 9], [percent(s.failed), 8], [bad(s) ? ' довше за 2 с або помилки' : '', 0]]);
  text += never ? 'До кінця прогону система не одужала.'
    : `Після розпродажу вимогу знову виконано за ${recovery} с. Покупців, на яких k6 не вистачило віртуальних: ${values(data, 'dropped_iterations').count || 0}`;
  return report(data, text, { kind: 'spike', users: USERS, spike: SPIKE, recovery: never ? null : recovery, windows: list });
}
