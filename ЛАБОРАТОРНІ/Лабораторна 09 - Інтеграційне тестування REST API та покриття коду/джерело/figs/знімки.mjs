// Рисунки зі справжніх прогонів. Текст прогонів лежить у «прогони/*.txt», сторінки звітів передають адресами.
// node знімки.mjs ТЕКА_ЗІ_ЗВІТАМИ   (потрібні npm-пакети playwright-core та @sparticuz/chromium поруч або в NODE_PATH)
// У теці зі звітами мають бути coverage/all, postman/newman/shop.html і bad.html (телефони без лапок), а застосунок має працювати на порту 5080.
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const need = createRequire(process.env.NODE_PATH ? process.env.NODE_PATH + '/x.js' : import.meta.url);
const { chromium: pw } = need('playwright-core'); const chromium = (await import(need.resolve('@sparticuz/chromium'))).default;
const H = path.dirname(fileURLToPath(import.meta.url)), OUT = path.join(H, '../../рисунки'), REP = process.argv[2];
const CDN = process.env.CDN_DIR;                                  // копії бібліотек звіту Newman, якщо мережа закрита
const b = await pw.launch({ executablePath: await chromium.executablePath(), args: chromium.args, headless: true });

const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const paint = l => /^PS /.test(l) ? `<b>${esc(l)}</b>` : /Passed!|✓|^  Passed|Successful/.test(l) ? `<i class=g>${esc(l)}</i>`
  : /Failed|Expected|failure|AssertionError|expected|^ +\d+\. |below|нижче/.test(l) ? `<i class=r>${esc(l)}</i>` : /^(…|unit|integration|all)$/.test(l) ? `<i class=d>${esc(l)}</i>` : esc(l);
for (const f of fs.readdirSync(path.join(H, '../прогони'))) {
  const p = await b.newPage({ viewport: { width: 1000, height: 400 }, deviceScaleFactor: 2.2 });
  const text = fs.readFileSync(path.join(H, '../прогони', f), 'utf8').trimEnd().split('\n').map(paint).join('\n');
  await p.setContent(`<style>body{margin:0}div{width:1000px;box-sizing:border-box;border:1px solid #aab2c0;border-radius:6px;overflow:hidden}
    h4{margin:0;padding:7px 14px;font:13px Arial,'Liberation Sans';color:#444;background:#EEF1F4;border-bottom:1px solid #aab2c0}
    pre{margin:0;padding:12px 14px;font:12.6px/1.42 'DejaVu Sans Mono',Consolas;white-space:pre-wrap;color:#1B2430}i{font-style:normal}.g{color:#1d6b3a}.r{color:#b3261e}.d{color:#2F6DA8}</style><div><h4>PowerShell</h4><pre>${text}</pre></div>`);
  await p.locator('div').screenshot({ path: path.join(OUT, f.replace('.txt', '.png')) }); await p.close();
}
const page = async (url, name, w, h, clip, js) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
  if (CDN) await p.route(/^https:/, r => {
    const u = r.request().url(), M = [['bootstrap/4.1.3/css', 'bc/dist/css/bootstrap.min.css'], ['bootstrap/4.2.1', 'bj/dist/js/bootstrap.bundle.min.js'], ['jquery', 'jquery/dist/jquery.min.js'], ['5.13.0/css', '@fortawesome/fontawesome-free/css/all.min.css'], ['datatables.min.css', 'datatables.net-bs4/css/dataTables.bootstrap4.min.css'], ['datatables.min.js', 'datatables.net/js/jquery.dataTables.min.js'], ['highlight.min.js', '@highlightjs/cdn-assets/highlight.min.js'], ['default.min.css', '@highlightjs/cdn-assets/styles/default.min.css'], ['clipboard', 'clipboard/dist/clipboard.min.js'], ['remarkable', 'remarkable/dist/remarkable.min.js']].find(([x]) => u.includes(x));
    const font = u.match(/webfonts\/([\w.-]+)/); return font ? r.fulfill({ path: `${CDN}/@fortawesome/fontawesome-free/webfonts/${font[1]}` }) : M ? r.fulfill({ path: `${CDN}/${M[1]}` }) : r.abort(); });
  await p.goto(url, { waitUntil: 'networkidle' }); if (js) { await p.evaluate(js); await p.waitForTimeout(700); }
  await p.screenshot({ path: path.join(OUT, name + '.png'), clip }); await p.close(); };
const C = (x, y, width, height) => ({ x, y, width, height });
await page('http://localhost:5080/swagger', 'swagger', 1100, 1300, C(0, 325, 1100, 925));
await page(`file://${REP}/postman/newman/shop.html`, 'newman_html', 1200, 1000, C(40, 55, 1120, 430), "document.querySelector('input[type=checkbox]')?.click()");
await page(`file://${REP}/postman/newman/bad.html`, 'newman_fail', 1200, 1100, C(40, 55, 1120, 475), "document.querySelector('input[type=checkbox]')?.click(); [...document.querySelectorAll('a')].find(a=>/Failed Tests/.test(a.textContent))?.click(); setTimeout(()=>document.querySelectorAll('.collapse').forEach(e=>e.classList.add('show')),200)");
await page(`file://${REP}/coverage/all/index.html`, 'coverage', 1200, 900, C(0, 0, 1200, 690));
await page(`file://${REP}/coverage/all/Shop.Application_MarkReadyHandler.html`, 'coverage_ready', 1200, 2200, C(15, 1100, 975, 375));
await b.close();
