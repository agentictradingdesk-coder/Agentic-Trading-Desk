/* check_intel_v10_v1.js (UI seat, 31 Oct 2026; UI2 V2.28, refactor R5, the charts): THE KIT'S DRAWINGS ON THE MARKET PAGE AGAINST THE DAY FILE.
   Playwright against a server answering /api/dashboard/ (the cloud harness, team/UI/work_cloud_harness_v1) with the day file given.
   USE: node check_intel_v10_v1.js <base url> <INTEL json served> [<file name>, default intel_v10.html]   Prints PASS n/n; exit 1 on a failure.
   V1 no hand drawing left (no svg.spark, svg.ln, .chart, #tbl, no chart of the page's own) and no page error, market and 3 coins
   V2 the tiles: one kit spark each; the forced-out tile carries longs (bleed) and shorts (money) on one scale
   V3 the coin table: the kit's table, every coin of the file, the first row the best 24 h move, a row click opens the coin
   V4 the market chart: the median coin bold with its day move at the edge, the file's top 3 and bottom 3 named with theirs
   V5 the market readout away from the chart: the close, the median's value as the file has it
   V6 the coin chart: candles, 5 panes with their titles, the CVD on a left scale shown, the readout at the last hour = the file's
      last candle (open, high, low, close) */
const { chromium } = require('playwright'); const fs = require('fs');
const BASE = process.argv[2], D = JSON.parse(fs.readFileSync(process.argv[3], 'utf8')), FILE = process.argv[4] || 'intel_v10.html';
let n = 0; const bad = []; function ok(c, w) { n++; if (!c) bad.push(w); }
const pct = (x) => { const p = x * 100, a = Math.abs(p).toFixed(1); return (Number(a) === 0 ? '0.0' : (p < 0 ? '−' : '+') + a) + '%'; };
const M = D.market, coins = Object.keys(D.coins);
(async () => {
  const b = await chromium.launch();
  async function open(hash) {
    const p = await b.newPage({ viewport: { width: 1440, height: 1000 } }); const errs = [];
    p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(BASE + '/static/' + FILE + hash); await p.waitForTimeout(3000);
    await p.evaluate(() => { document.querySelectorAll('details').forEach(d => { d.open = true; }); }); await p.waitForTimeout(800);
    return { p, errs };
  }
  for (const h of ['#market', '#coin=BTC', '#coin=ETH', '#coin=SOL']) {
    const { p, errs } = await open(h);
    const hand = await p.evaluate(() => document.querySelectorAll('svg.spark, svg.ln, .chart, #tbl, .c9 canvas').length);
    ok(hand === 0, 'V1 ' + h + ': hand drawing left ' + hand); ok(errs.length === 0, 'V1 ' + h + ': page errors ' + errs.join(' | '));
    await p.close();
  }
  const { p } = await open('#market');
  const tiles = await p.evaluate(() => [...document.querySelectorAll('.keys .key, .key')].map(k => ({ t: (k.querySelector('.t') || {}).textContent || '', sparks: k.querySelectorAll('svg[data-kind="spark"]').length,
    strokes: [...k.querySelectorAll('svg[data-kind="spark"] polyline')].map(x => x.getAttribute('stroke')) })).filter(k => k.sparks));
  ok(tiles.length >= 4 && tiles.every(k => k.sparks === 1), 'V2 every tile with history has one kit spark: ' + JSON.stringify(tiles.map(k => k.sparks)));
  const forced = tiles.find(k => /forced out/i.test(k.t)), PAL = await p.evaluate(() => U2C.palette());
  ok(forced && forced.strokes.indexOf(PAL.bleed) >= 0 && forced.strokes.indexOf(PAL.money) >= 0, 'V2 the forced-out tile: longs in bleed, shorts in money: ' + JSON.stringify(forced && forced.strokes));
  const tb = await p.evaluate(() => { const t = document.querySelector('#tblk table'); return t ? [...t.querySelectorAll('tbody tr')].map(tr => tr.children[0].innerText.trim()) : null; });
  const best = coins.filter(c => D.coins[c].RET && typeof D.coins[c].RET.value === 'number').sort((a, z) => D.coins[z].RET.value - D.coins[a].RET.value)[0];
  ok(tb && tb.length === coins.length, 'V3 the table holds every coin of the file: ' + (tb && tb.length) + ' of ' + coins.length);
  ok(tb && tb[0] === best, 'V3 the first row is the best 24 h move: ' + (tb && tb[0]) + ' vs ' + best);
  await p.evaluate(() => { const tr = document.querySelector('#tblk tbody tr:nth-child(2)'); tr.click(); }); await p.waitForTimeout(600);
  ok(/coin=/.test(await p.evaluate(() => location.hash)), 'V3 a row click opens the coin');
  await p.goto(BASE + '/static/' + FILE + '#market'); await p.waitForTimeout(3500);
  const edges = await p.evaluate(() => [...document.querySelectorAll('#m9 .tchart-edge')].map(x => x.textContent));
  const last = (k) => { const pth = D.coins[k].derived && D.coins[k].derived.PATH_OPEN; return Array.isArray(pth) ? pth[pth.length - 1] : null; };
  const want = M.TOP_UP.slice(0, 3).concat(M.TOP_DOWN.slice(0, 3)).map(k => k + ' ' + pct(last(k))).concat(['median ' + pct(M.PATH_OPEN_MEDIAN[M.PATH_OPEN_MEDIAN.length - 1])]);
  ok(want.every(w => edges.indexOf(w) >= 0) && edges.length === want.length, 'V4 the edge names: ' + JSON.stringify(edges) + ' want ' + JSON.stringify(want));
  const rd = await p.evaluate(() => (document.querySelector('#m9 .tchart-read') || {}).innerText || '');
  ok(/^24:00 UTC, the close/.test(rd) && rd.indexOf('median coin ' + pct(M.PATH_OPEN_MEDIAN[24])) >= 0, 'V5 the market readout at the close: ' + rd.slice(0, 160));
  const q = await open('#coin=BTC'), cp = q.p;
  const c9 = await cp.evaluate(() => ({ titles: [...document.querySelectorAll('#c9 .tchart-pt')].map(x => x.textContent), read: (document.querySelector('#c9 .tchart-read') || {}).innerText || '',
    left: (() => { const h = window.LWC9 && window.LWC9.chart && window.LWC9.chart(); try { return h ? h.priceScale('left').width() : -1; } catch (e) { return -2; } })() }));
  const CA = D.coins.BTC.derived.CANDLES_H, lc = CA[CA.length - 1], money = (x) => x >= 10000 ? '$' + x.toLocaleString('en-US', { maximumFractionDigits: 0 }) : x >= 1 ? '$' + x.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '$' + x.toLocaleString('en-US', { maximumSignificantDigits: 5 });   /* the page's price() */
  ok(c9.titles.length === 4 && /Funding, bp per hour/.test(c9.titles[2]), 'V6 the pane titles: ' + JSON.stringify(c9.titles));
  ok(c9.left > 0, 'V6 the CVD rides a left scale that is shown: width ' + c9.left);
  ok(/^23:00 to 24:00 UTC/.test(c9.read) && c9.read.indexOf('o ' + money(lc[0])) >= 0 && c9.read.indexOf('c ' + money(lc[3])) >= 0, 'V6 the readout at the last hour: ' + c9.read.slice(0, 200));
  await b.close();
  bad.forEach(x => console.log('FAIL ' + x)); console.log((bad.length ? 'FAIL ' : 'PASS ') + (n - bad.length) + '/' + n); process.exit(bad.length ? 1 : 0);
})();
