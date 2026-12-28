/* check_intel_v96_panels_v1.js -- UI, 30 Oct 2026: V9.6 (QUANT 12:04:26Z FOR UI): the A6 ladder panels are gone, everything around them stays.
   USE: node check_intel_v96_panels_v1.js <base url> <INTEL json of the day served>. Prints PASS n/n or each failure; exit 1 on any failure. */
const { chromium } = require('playwright'); const fs = require('fs');
const BASE = process.argv[2], D = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
let n = 0; const bad = []; function ok(c, w) { n++; if (!c) bad.push(w); }
const GONE = ['Where were the forced orders?', 'Most at risk at the close', 'Forced orders through the day'];
(async () => {
  const b = await chromium.launch(); const errs = [];
  const p = await b.newPage({ viewport: { width: 1440, height: 1000 } });
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const h3 = () => p.evaluate(() => [...document.querySelectorAll('h3')].map(h => h.textContent.replace(/ (est\.|estimated)$/, '')));
  const noData = () => p.evaluate(() => [...document.querySelectorAll('section')].filter(s => /No data/.test(s.innerText)).map(s => (s.querySelector('h3') || {}).textContent));
  await p.goto(BASE + '/static/intel_v9.html#market'); await p.waitForSelector('.keys', { timeout: 30000 });
  let H = await h3();
  GONE.forEach(g => ok(!H.includes(g), 'market: no panel "' + g + '"'));
  ['Futures vs spot', 'What was scheduled after the day?', 'Who was forced out?', 'Worst minute'].forEach(g => ok(H.includes(g), 'market: still has "' + g + '"'));
  ok(!(await p.evaluate(() => document.body.innerText)).includes('If prices fall'), 'market: no most-at-risk lists');
  const coins = Object.keys(D.coins || {}).slice(0, 3).concat(['BTC']);
  for (const c of coins) {
    await p.goto(BASE + '/static/intel_v9.html#coin=' + c); await p.waitForSelector('.coinhead'); H = await h3();
    GONE.forEach(g => ok(!H.includes(g), c + ': no panel "' + g + '"'));
    ['Key levels', 'Cost and crowding at the close', 'What was scheduled after the day?'].forEach(g => ok(H.includes(g), c + ': still has "' + g + '"'));
    ok(!!(await p.$('#g-risk')), c + ': the Into the next day group is still there');
  }
  ok(errs.length === 0, 'no page or console errors: ' + errs.slice(0, 3).join(' | '));
  await b.close();
  console.log(bad.length ? 'FAIL ' + (n - bad.length) + '/' + n + '\n' + bad.join('\n') : 'PASS ' + n + '/' + n); process.exit(bad.length ? 1 : 0);
})();
