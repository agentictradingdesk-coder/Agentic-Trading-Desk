// text_eq_v10_v3.js (UI2 V2.31, UI seat, 1 Nov 2026: v2 unchanged in what it compares, the V2.30 page against V2.31; v2 in verify/archive. V2: UI seat, 31 Oct 2026; UI2 V2.29) <base> <old file> <new file>: the market page as text, before and after its shapes moved
// onto the kit, for the market and three coins: every word on the page and every hover text (title) must be the same, in the same order.
// The tab is pressed through too (the heat map's four tabs, the 14 days' three). exit 0 = EQUAL everywhere
const { chromium } = require('playwright');
const [BASE, OLD, NEW] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); let bad = 0;
  async function grab(file, hash) {
    const p = await b.newPage({ viewport: { width: 1440, height: 1000 } }); const errs = []; p.on('pageerror', e => errs.push(String(e)));
    await p.goto(`${BASE}/static/${file}${hash}`); await p.waitForTimeout(3000);
    await p.evaluate(() => { document.querySelectorAll('details').forEach(d => { d.open = true; }); }); await p.waitForTimeout(500);
    const take = () => p.evaluate(() => ({ text: document.body.innerText.split('\n').map(s => s.trim()).filter(Boolean),
      titles: [...document.querySelectorAll('[title]')].filter(e => !e.closest('.kitbox,#tblk,.c9k')).map(e => e.getAttribute('title')) }));
    const out = [await take()];
    for (const sel of ['#heatTabs button', '#t14 button']) {
      const n = await p.$$eval(sel, x => x.length);
      for (let i = 0; i < n; i++) { await p.$$eval(sel, (x, i) => x[i].click(), i); await p.waitForTimeout(300); out.push(await take()); }
    }
    await p.close(); return { out, errs };
  }
  for (const h of ['', '#coin=BTC', '#coin=ETH', '#coin=SOL']) {
    const a = await grab(OLD, h), z = await grab(NEW, h);
    let diff = null;
    a.out.forEach((s, i) => { const t = z.out[i]; if (diff || !t) return;
      ['text', 'titles'].forEach(k => { if (diff) return; const j = s[k].findIndex((x, q) => x !== t[k][q]);
        if (j >= 0 || s[k].length !== t[k].length) diff = `${k} step ${i} line ${j}: ${JSON.stringify(s[k][j])} vs ${JSON.stringify(t[k][j])} (${s[k].length} vs ${t[k].length})`; }); });
    if (a.out.length !== z.out.length) diff = diff || `steps ${a.out.length} vs ${z.out.length}`;
    if (diff || z.errs.length) bad++;
    console.log(`${diff || z.errs.length ? 'DIFFER' : 'EQUAL '} ${h || 'market'}: ${a.out.length} views, ${a.out[0].text.length} lines, ${a.out[0].titles.length} hover texts | errors ${a.errs.length}/${z.errs.length}${diff ? ' | ' + diff : ''}`);
  }
  await b.close(); console.log(bad ? 'TEXT DIFFER' : 'TEXT EQUAL'); process.exit(bad ? 1 : 0);
})();
