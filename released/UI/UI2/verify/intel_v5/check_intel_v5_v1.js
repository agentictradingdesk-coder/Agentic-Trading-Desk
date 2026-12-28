/* check_intel_v5_v1.js -- UI, 28 Oct 2026: THE PAGE VS THE FILE for the V5 dashboard (= the V4 checks + interface 12b, the new panels) (INTEL_UI_DATA_INTERFACE_V1 section 12 on 27 Oct,
   plus 3 coins cell by cell, words, glyphs, width). Playwright, against a running UI2 (spare port).
   USE: node check_intel_v5_v1.js <base url> <INTEL_20261027.json> [<out dir for shots>] [<HL base url serving intel_days_v3_hltest>]
   Prints PASS n/n or each failure; exit 1 on any failure. */
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const BASE = process.argv[2], D = JSON.parse(fs.readFileSync(process.argv[3], 'utf8')), OUT = process.argv[4] || null;
let n = 0; const bad = [];
function ok(c, what) { n++; if (!c) bad.push(what); }
function pct(x, signed) { const p = x * 100, a = Math.abs(p).toFixed(1); return (p > 0 && signed ? '+' : p < 0 ? '−' : '') + a + '%'; }
(async () => {
  const b = await chromium.launch(); const errs = [], outside = [];
  async function open(w, hash) {
    const p = await b.newPage({ viewport: { width: w, height: 1000 } });
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    p.on('request', r => { if (!r.url().startsWith(BASE) && !r.url().startsWith('data:')) outside.push(r.url()); });
    await p.goto(BASE + '/static/intel_v5.html' + (hash || '')); await p.waitForSelector('.keys', { timeout: 30000 });
    return p;
  }
  const txt = p => p.evaluate(() => document.body.innerText);
  // market at 1440
  let p = await open(1440, '#market'); let t = await txt(p);
  ok(t.includes(String(D.verdict).slice(0, 40)), 'market headline = verdict');
  ok(t.includes('$80,869') && t.includes('+0.9%'), 'BTC $80,869 +0.9%'); ok(t.includes('$2,349.49') && t.includes('+1.1%'), 'ETH $2,349.49 +1.1%');
  ok(t.includes('$9.9M') && t.includes('$33.8M'), 'forced $9.9M longs, $33.8M shorts');
  const q = D.market.QUADRANT_COUNTS; ['New longs ' + q.NEW_LONGS, 'Short covering ' + q.SHORT_COVERING, 'New shorts ' + q.NEW_SHORTS, 'Long unwind ' + q.LONG_UNWIND, 'No clear driver ' + q.NO_CLEAR_DRIVER].forEach(s => ok(t.includes(s), 'who drives: ' + s));
  const topUp = await p.evaluate(() => { const s = [...document.querySelectorAll('section')].find(x => /Which coins stand out/.test(x.textContent)); return s ? [...s.querySelectorAll('.lists > div:first-child .chip .c')].map(x => x.textContent) : []; }); ok(topUp[0] === D.market.TOP_UP[0], 'top up first ' + D.market.TOP_UP[0] + ' got ' + topUp[0]);
  ok(/Wed 28 Oct[\s\S]{0,20}18:00[\s\S]{0,200}FOMC statement/.test(t), 'calendar first: Wed 28 Oct 18:00 FOMC statement');
  ok(t.includes(String(D.news_market.count)), 'crypto market news count ' + D.news_market.count);
  ok(await p.$$eval('.keys .spark', e => e.length) === 4, 'market: 4 tiles with a 14-day line');
  ok(t.includes('last 14 days') && t.includes('14 Oct to 27 Oct'), 'market: the lines span the 14 good days 14 Oct to 27 Oct');
  const SHA = require('crypto').createHash('sha256').update(fs.readFileSync(process.argv[3])).digest('hex').slice(0, 16);
  ok(t.includes('sha16 ' + SHA), 'footer names the file sha16 ' + SHA);
  // 12b market
  ok(t.includes('Takers sold $85.5M more than they bought'), '12b market: takers sold $85.5M more than they bought');
  ok(/−5%\s*\$5\.11B/.test(t) && /\+5%\s*\$4\.72B/.test(t), '12b market ladder: -5% $5.11B, +5% $4.72B');
  ok(t.includes('−5.8 bp'), '12b market premium median −5.8 bp');
  const atr = await p.$$eval('.lists.two-col > div', e => e.slice(0, 2).map(x => (x.querySelector('.chip .c') || {}).textContent));
  ok(atr[0] === 'HBAR' && atr[1] === 'BCH', '12b most at risk: down first HBAR, up first BCH, got ' + atr);
  ok(t.includes('Unavailable for this day'), '12b Hyperliquid 27 Oct: Unavailable for this day');
  ok((await p.$$eval('#mheat .hrow', e => e.length)) === Object.keys(D.coins).length, 'market heatmap: one row per coin');
  ok(t.includes('Coming'), 'whale vs retail: Coming');
  if (OUT) await p.screenshot({ path: path.join(OUT, 'v5_market_1440.png'), fullPage: true });
  ok(!/\bNaN\b|undefined|\bnull\b|NEW_LONGS|SHORT_COVERING|NEW_SHORTS|LONG_UNWIND|NO_CLEAR_DRIVER|BELOW_BASE|LONGS_PAY_MORE|NO_VALUE|UNAVAILABLE_PART_MISSING/.test(t), 'market: no NaN/undefined/null/raw code');
  // ZEC
  await p.goto(BASE + '/static/intel_v5.html#coin=ZEC'); await p.waitForSelector('.coinhead'); t = await txt(p);
  ['$1,309.68', '+6.2%', '+5.3%', 'New longs', '+7.5%', '$617.2M', '0.2% a year', '11% a year', 'Below base', '0.9× usual', 'Zcash co-founder proposes ending grants subsidy'].forEach(s => ok(t.includes(s), 'ZEC shows ' + s));
  ok(await p.$$eval('.keys .spark', e => e.length) === 4, 'ZEC: 4 tiles with a 14-day line');
  ok(t.includes('Takers bought $57.3M more than they sold'), '12b ZEC takers bought $57.3M');
  ok(/\+5%\s*\$260\.7M\s*42% of OI/.test(t), '12b ZEC +5% $260.7M 42% of OI');
  if (OUT) await p.screenshot({ path: path.join(OUT, 'v5_coin_ZEC_1440.png'), fullPage: true });
  ok(!/\bNaN\b|undefined|\bnull\b|NEW_LONGS|BELOW_BASE|NO_VALUE/.test(t), 'ZEC: no NaN/undefined/null/raw code');
  // BTC
  await p.goto(BASE + '/static/intel_v5.html#coin=BTC'); await p.waitForSelector('.coinhead'); t = await txt(p);
  ok(t.includes('$80,869') && t.includes('BTC is the benchmark'), 'BTC page: $80,869, benchmark, no vs BTC number');
  ['Takers sold $146.0M more than they bought', '$15.2M', '$151.0M', '$1.38B', '$2.68B', '35% of OI', '−7.0 bp', '99 to 99.9% of its negative values', '−0.71 more asks', 'Funding higher than 49% of coins', 'Binance pays 4.8% a year less than Hyperliquid', 'Exchange notices', 'Lightning Maintenance'].forEach(x => ok(t.includes(x), '12b BTC shows ' + x));
  ok(/\+5%\s*\$2\.10B[\s\S]{0,40}\+3%\s*\$1\.29B[\s\S]{0,40}\+2%\s*\$973\.2M[\s\S]{0,40}\+1%\s*\$355\.7M/.test(t), 'BTC ladder above in order +5/+3/+2/+1% (2.10B, 1.29B, 973.2M, 355.7M)');
  ok(/−1%\s*\$15\.2M[\s\S]{0,40}−2%\s*\$151\.0M[\s\S]{0,40}−3%\s*\$1\.38B[\s\S]{0,40}−5%\s*\$2\.68B/.test(t), '12b BTC ladder in order -1/-2/-3/-5%');
  ok(!/\bNaN\b|undefined|\bnull\b|NO_VALUE|UNAVAILABLE_PART_MISSING|BELOW_BASE/.test(t), 'BTC: no NaN/undefined/null/raw code');
  await p.goto(BASE + '/static/intel_v5.html#coin=HYPE'); await p.waitForSelector('.coinhead'); ok((await txt(p)).includes('HYPE'), 'HYPE page');
  // PEPE + unknown
  await p.goto(BASE + '/static/intel_v5.html#coin=PEPE'); await p.waitForSelector('.coinhead'); t = await txt(p); ok(t.includes('PEPE'), 'PEPE page');
  await p.goto(BASE + '/static/intel_v5.html#coin=NOPE'); await p.waitForSelector('.keys'); t = await txt(p); ok(t.includes("NOPE is not in this day's file"), 'unknown coin says so and shows the market');
  // 3 coins cell by cell (RET, VS_BTC, price) from the file
  const names = Object.keys(D.coins).sort(); const pick = [names[3], names[Math.floor(names.length / 2)], names[names.length - 2]];
  for (const c of pick) {
    await p.goto(BASE + '/static/intel_v5.html#coin=' + c); await p.waitForSelector('.coinhead'); t = await txt(p);
    const r = D.coins[c].RET.value, vb = D.coins[c].derived.VS_BTC, act = D.coins[c].derived.ACTIVITY;
    ok(r == null ? true : t.includes(pct(r, true)), c + ' RET ' + (r == null ? 'null' : pct(r, true)));
    ok(vb == null ? true : t.includes(pct(vb, true) + ' vs BTC'), c + ' VS_BTC ' + (vb == null ? 'null' : pct(vb, true)));
    ok(act == null ? t.includes('No data') : t.includes(act.toFixed(1) + '× usual'), c + ' activity');
  }
  // the frame inside the UI2 tab
  await p.goto(BASE + '/dashboard/#coin=ZEC'); await p.waitForSelector('#intel-v4');
  const f = p.frame({ url: /intel_v5\.html/ }); await f.waitForSelector('.coinhead', { timeout: 30000 }); ok((await f.evaluate(() => document.body.innerText)).includes('$1,309.68'), 'UI2 tab frame opens #coin=ZEC');
  // 390
  const s = await open(390, '#market'); ok(await s.evaluate(() => document.documentElement.scrollWidth <= 392), 'market 390: no horizontal scroll');
  if (OUT) await s.screenshot({ path: path.join(OUT, 'v5_market_390.png'), fullPage: true });
  await s.goto(BASE + '/static/intel_v5.html#coin=ZEC'); await s.waitForSelector('.coinhead'); ok(await s.evaluate(() => document.documentElement.scrollWidth <= 392), 'ZEC 390: no horizontal scroll');
  ok(errs.length === 0, 'no console or page errors: ' + JSON.stringify(errs.slice(0, 3)));
  ok(outside.length === 0, 'no requests outside UI2: ' + JSON.stringify(outside.slice(0, 3)));
  if (process.argv[5]) {                                              // the Hyperliquid example (23 Oct, intel_days_v3_hltest)
    const h = await b.newPage({ viewport: { width: 1440, height: 1000 } }); await h.goto(process.argv[5] + '/static/intel_v5.html#coin=BTC'); await h.waitForSelector('.coinhead');
    const ht = await h.evaluate(() => document.body.innerText); ok(/Crowd \(accounts\)\s*72% long/.test(ht), '12b HL 23 Oct BTC: crowd 72% long');
    ok(!/\bNaN\b|undefined/.test(ht), 'HL page: no NaN/undefined');
  }
  await b.close();
  if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(x => console.log('  ' + x)); process.exit(1); }
  console.log('PASS ' + n + '/' + n);
})();
