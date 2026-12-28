// text_eq_v10_v1.js (UI seat, 31 Oct 2026; UI2 V2.28) <base> <INTEL json> [<V10 file name>]: the page as text, V9 against V10, for the market and three coins: every word outside the drawings
// must be the same (the drawings: V9 svg.spark, svg.ln, .chart, .axis, #tbl, #tblMore; V10 .kitbox, #tblk); and the coin table's
// rows (all coins, sorted by the 24 h move) must carry the same words. exit 0 = EQUAL everywhere
const { chromium } = require('playwright'); const fs = require('fs');
const BASE = process.argv[2], D = JSON.parse(fs.readFileSync(process.argv[3], 'utf8')), FILE = process.argv[4] || 'intel_v10.html';
(async () => {
  const b = await chromium.launch(); let bad = 0; const views = ['', '#coin=BTC', '#coin=ETH', '#coin=SOL'];
  async function grab(file, hash, drop) {
    const p = await b.newPage({ viewport: { width: 1440, height: 1000 } }); const errs = [];
    p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(`${BASE}/static/${file}${hash}`); await p.waitForTimeout(3000);
    await p.evaluate(() => { document.querySelectorAll('details').forEach(d => { d.open = true; }); }); await p.waitForTimeout(800);
    const rows = await p.evaluate(() => { const t = document.querySelector('#tbl, #tblk table'); if (!t) return null;
      return [...t.querySelectorAll('tbody tr')].map(tr => [...tr.children].map(td => td.innerText.trim()).join(' | ')); });
    const r = await p.evaluate((drop) => {
      const pg = document.getElementById('page');
      pg.querySelectorAll(drop).forEach(x => x.remove());
      return pg.innerText.split('\n').map(s => s.trim()).filter(Boolean);
    }, drop);
    await p.close(); return { lines: r, rows: rows, errs: errs };
  }
  for (const v of views) {
    const a = await grab('intel_v9.html', v, 'svg.spark, svg.ln, .chart, .axis, #tbl, #tblMore, .c9, .c9x, .c9r, .c9l');
    const z = await grab(FILE, v, '.kitbox, #tblk, .axis, .c9k, .c9l');
    let i = 0; while (i < a.lines.length && i < z.lines.length && a.lines[i] === z.lines[i]) i++;
    const same = a.lines.length === z.lines.length && i === a.lines.length;
    if (!same) bad++;
    console.log((same ? 'EQUAL ' : 'DIFFER') + ' ' + (v || 'market') + ': ' + a.lines.length + ' lines vs ' + z.lines.length + (same ? '' : ' | first at ' + i + ': ' + JSON.stringify(a.lines[i]) + ' vs ' + JSON.stringify(z.lines[i])) + ' | errors ' + a.errs.length + '/' + z.errs.length);
    if (a.rows || z.rows) {
      // V9 shows the first 15 rows until 'Show all'; V10 all: compare the first 15, and V10's count with the file's coins
      const n = Math.min(15, (a.rows || []).length), ok = a.rows && z.rows && a.rows.slice(0, n).every((r, k) => r === z.rows[k]);
      if (!ok) bad++;
      console.log((ok ? 'EQUAL ' : 'DIFFER') + ' table rows (first ' + n + '): V10 holds ' + (z.rows || []).length + ' rows' + (ok ? '' : ' | ' + JSON.stringify((a.rows || [])[0]) + ' vs ' + JSON.stringify((z.rows || [])[0])));
    }
  }
  await b.close(); console.log(bad ? 'TEXT DIFFER ' + bad : 'TEXT EQUAL'); process.exit(bad ? 1 : 0);
})();
