// Спільні дрібниці сторінок. Правил тут немає: усе перевіряє сервер.
const $ = id => document.getElementById(id);
const money = value => value.toFixed(2).replace('.', ',') + ' грн';
const states = { Placed: 'Оформлене', Paid: 'Оплачене', Ready: 'Готове', Issued: 'Видане', Cancelled: 'Скасоване', Returned: 'Повернене' };

async function api(method, url, body, headers = {}) {
  const response = await fetch(url, {
    method, headers: { 'Content-Type': 'application/json', ...headers }, body: body && JSON.stringify(body)
  });
  const text = await response.text();
  return { ok: response.ok, status: response.status, data: text ? JSON.parse(text) : null };
}

function explain(result) {
  const d = result.data;
  if (d?.errors) return Object.values(d.errors).flat().join('\n');
  if (d?.shortages?.length) return 'Бракує товару: ' + d.shortages.map(s => `${s.sku} (є ${s.available})`).join(', ');
  return d?.detail ?? d?.title ?? `Помилка ${result.status}`;
}

function row(cells, testId) {
  const tr = document.createElement('tr');
  tr.dataset.testid = testId;
  for (const cell of cells) {
    const td = document.createElement('td');
    td.append(cell);
    tr.append(td);
  }
  return tr;
}
