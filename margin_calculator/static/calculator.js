// Margin calculator: wires every [data-mc-root] form rendered by templates/_calculator.jinja2.
// Messages come translated from the template (data-msg-* attributes); the calculation runs in the browser.
(function () {
  "use strict";

  // "1.234,56" / "12,5" / "12.5" -> number, null when empty, NaN when invalid.
  const parse = (raw) => {
    const v = raw.trim().replace(/\s/g, "").replace(",", ".");
    if (v === "") return null;
    return /^-?\d*\.?\d+$/.test(v) ? Number(v) : NaN;
  };
  const round2 = (n) => { const r = Math.round((Math.abs(n) + Number.EPSILON) * 100) / 100 * Math.sign(n); return r === 0 ? 0 : r; };
  const fmt = (n) => round2(n).toFixed(2);

  function calculate(list, discount, vat, sell) {
    const mult = 1 + vat / 100;
    const listExc = list / mult;
    const costExc = listExc * (1 - discount / 100);
    const costInc = costExc * mult;
    const out = { list_price_exc_vat: fmt(listExc), supplier_cost_exc_vat: fmt(costExc), break_even_price_inc_vat: fmt(costInc) };
    if (sell !== null) {
      const sellExc = sell / mult;
      out.selling_price_exc_vat = fmt(sellExc);
      out.net_profit = fmt(sellExc - costExc);
      out.net_vat_payable = fmt((sell - sellExc) - (costInc - costExc));
      out.customer_discount_percent = list > 0 ? fmt((1 - sell / list) * 100) : "0.00";
    }
    return out;
  }

  function init(root) {
    if (root.dataset.mcReady) return;
    root.dataset.mcReady = "1";
    const field = (name) => root.querySelector(`[data-mc="${name}"]`);
    const errorEl = field("error");
    const cells = root.querySelectorAll('[data-mc="results"] [data-k]');
    const msg = root.dataset;

    const show = (data) => cells.forEach((c) => { c.textContent = data && data[c.dataset.k] != null ? data[c.dataset.k] : "-"; });
    const fail = (text) => { errorEl.textContent = text || ""; errorEl.classList.toggle("hidden", !text); show(null); };

    function run() {
      const list = parse(field("list").value);
      if (list === null) return fail("");
      const discount = parse(field("discount").value) ?? 0;
      const vat = parse(field("vat").value) ?? 22;
      const sell = parse(field("sell").value);
      if (Number.isNaN(list) || list < 0) return fail(msg.msgList);
      if (Number.isNaN(discount) || discount < 0 || discount > 100) return fail(msg.msgDiscount);
      if (Number.isNaN(vat) || vat < 0) return fail(msg.msgVat);
      if (sell !== null && (Number.isNaN(sell) || sell < 0)) return fail(msg.msgSell);
      fail("");
      show(calculate(list, discount, vat, sell));
    }

    const form = field("form");
    form.addEventListener("input", run);
    form.addEventListener("submit", (e) => e.preventDefault());
  }

  const start = () => document.querySelectorAll("[data-mc-root]").forEach(init);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
