const $ = s => document.querySelector(s);
const get = u => fetch(u).then(r => r.json());
const post = (u, b) => fetch(u, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b ?? {}) });
const query = new URLSearchParams(location.search);
document.querySelector("header").innerHTML = `<b>Система замовлень</b>
  <span class="menu" data-testid="menu">Каталог<ul><li data-category="">Усе</li><li data-category="drinks">Напої</li><li data-category="dishes">Посуд</li></ul></span>
  <a href="/">Крамниця</a><a href="/cart" data-testid="cart-link">Кошик: <span data-testid="cart-count">0</span></a><a href="/orders">Мої замовлення</a>
  <a href="/help" target="_blank">Довідка</a><a href="/login" data-testid="user">Увійти</a>`;
document.querySelectorAll("[data-category]").forEach(li => li.onclick = () => location.href = "/?category=" + li.dataset.category);
async function header() {
  const c = await get("/api/cart");
  $("[data-testid=cart-count]").textContent = c.lines.reduce((n, l) => n + l.quantity, 0);
  if (c.email) $("[data-testid=user]").textContent = c.email;
  return c;
}
