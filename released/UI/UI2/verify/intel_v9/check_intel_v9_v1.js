/* check_intel_v9_v1.js -- UI, 28 Oct 2026: THE PAGE VS THE FILE for the V9 daily report (= the V8 checks + V9.0: what changed, worth watching, worst minute $ per coin; QUANT brief PROMPT_UI_INTEL_V9_CHARTS.md, interface 5k 213cda69); V8 was (QUANT brief PROMPT_UI_INTEL_V8_REPORT.md 2b5a312f, interface 5i; = the V7.3 checks: V5 + 5f + 5g + 5h + the report layout, 27 Oct c9a46d74) (INTEL_UI_DATA_INTERFACE_V1 section 12 on 27 Oct,
   plus 3 coins cell by cell, words, glyphs, width). Playwright, against a running UI2 (spare port).
   USE: node check_intel_v9_v1.js <base url> <INTEL_20261027.json> [<out dir for shots>] [<HL base url serving intel_days_v3_hltest>]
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
    await p.goto(BASE + '/static/intel_v9.html' + (hash || '')); await p.waitForSelector('.keys', { timeout: 30000 });
    return p;
  }
  const txt = p => p.evaluate(() => document.body.innerText);
  const AL = { next: 'risk', move: 'when', positioning: 'drove', flows: 'drove', brief: 'day' };
  const G = ['g-day', 'g-why', 'g-drove', 'g-forced', 'g-when', 'g-days14', 'g-unusual', 'g-risk', 'g-coins'];
  const grpOf = (pg, title) => pg.evaluate(t => { const h = [...document.querySelectorAll('.grp h3')].find(x => x.textContent.replace(/ (est\.|estimated)$/, '') === t); const g = h && h.closest('.grp'); return g ? g.id : null; }, title);
  const sec = async (pg, title) => pg.evaluate(t => { const x = [...document.querySelectorAll('section')].filter(s => [...s.querySelectorAll('h3')].some(h => h.textContent === t)); return x.map(s => s.innerText).join('\n'); }, title);
  // market at 1440
  let p = await open(1440, '#market'); let t = await txt(p);
  ok(t.includes(String(D.verdict).slice(0, 40)), 'market headline = verdict');
  ok(t.includes('$80,869') && t.includes('+0.9%'), 'BTC $80,869 +0.9%'); ok(t.includes('$2,349.49') && t.includes('+1.1%'), 'ETH $2,349.49 +1.1%');
  ok(t.includes('$9.9M') && t.includes('$33.8M'), 'forced $9.9M longs, $33.8M shorts');
  const q = D.market.QUADRANT_COUNTS; ['New longs ' + q.NEW_LONGS, 'Short covering ' + q.SHORT_COVERING, 'New shorts ' + q.NEW_SHORTS, 'Long unwind ' + q.LONG_UNWIND, 'No clear driver ' + q.NO_CLEAR_DRIVER].forEach(s => ok(t.includes(s), 'who drives: ' + s));
  const topUp = await p.evaluate(() => { const s = [...document.querySelectorAll('section')].find(x => /Which coins stood out/.test(x.textContent)); return s ? [...s.querySelectorAll('.lists > div:first-child .chip .c')].map(x => x.textContent) : []; }); ok(topUp[0] === D.market.TOP_UP[0], 'top up first ' + D.market.TOP_UP[0] + ' got ' + topUp[0]);
  ok(/Wed 28 Oct[\s\S]{0,20}18:00[\s\S]{0,200}FOMC statement/.test(t), 'calendar first: Wed 28 Oct 18:00 FOMC statement');
  ok(t.includes(String(D.news_market.count)), 'crypto market news count ' + D.news_market.count);
  ok(await p.$$eval('.keys .spark', e => e.length) === 4, 'market: 4 tiles with a 14-day line');
  ok(t.includes('last 14 days') && t.includes('14 Oct to 27 Oct'), 'market: the lines span the 14 good days 14 Oct to 27 Oct');
  const SHA = require('crypto').createHash('sha256').update(fs.readFileSync(process.argv[3])).digest('hex').slice(0, 16);
  ok(!t.includes('sha16 ') && (await p.$eval('details.about8', d => d.textContent)).includes('sha16 ' + SHA), 'V8 blind test: the file and sha16 sit in the closed About fold, not on the page');
  // 12b market
  ok(t.includes('Takers sold $85.5M more than they bought'), '12b market: takers sold $85.5M more than they bought');
  ok(/−5%\s*\$5\.11B/.test(t) && /\+5%\s*\$4\.72B/.test(t), '12b market ladder: -5% $5.11B, +5% $4.72B');
  ok(t.includes('−5.8 bp'), '12b market premium median −5.8 bp');
  const atr = await p.evaluate(() => { const s = [...document.querySelectorAll('section')].find(x => [...x.querySelectorAll('h3')].some(h => h.textContent === 'Most at risk at the close')); return s ? [...s.querySelectorAll('.lists.two-col > div')].slice(0, 2).map(x => (x.querySelector('.chip .c') || {}).textContent) : []; });
  ok(atr[0] === 'HBAR' && atr[1] === 'BCH', '12b most at risk: down first HBAR, up first BCH, got ' + atr);
  ok(!t.includes('Unavailable for this day') && (D.optional_missing || []).length === 0, '5h Hyperliquid 27 Oct FILLED (optional_missing empty): no Unavailable');
  { const w = await sec(p, 'Hyperliquid: who was positioned how?');
  ok(/Top 100 most long\s*ETC\s*top 100 53% long · crowd 26%/.test(w) && /INJ\s*top 100 43% long · crowd 78%/.test(w) && /BTC\s*whales \+\$66\.0M/.test(w) && /ASTER\s*82% of accounts long/.test(w), 'V7.3 HL market lists show the value they are ranked by (crowd %, top 100 long % = the ranking key, whales $)');
  ok(w.includes('Open interest on Hyperliquid (all coins)') && w.includes('$5.48B'), 'V7.3 HL market totals: OI $5.48B'); }
  ok((await p.$$eval('#mheat .hrow', e => e.length)) === Object.keys(D.coins).length, 'market heatmap: one row per coin');
  ok(!t.includes('Coming: the trade-by-size'), '5f whale vs retail FILLED: no Coming chip');
  // 5f market (interface 5f, 27 Oct)
  let w = await sec(p, 'Where did it happen?'); ['Asia', 'Europe', 'US', 'Late US'].forEach(k => ok(w.includes(k), '5f market sessions name ' + k));
  ok(/Asia[\s\S]*/.test(w) && /−0\.9%[\s\S]*−0\.3%[\s\S]*\+1\.3%[\s\S]*\+0\.7%/.test(w), '5f market sessions in order Asia −0.9%, Europe −0.3%, US +1.3%, Late US +0.7%');
  w = await sec(p, 'Was the move big?'); ok(w.includes('−6.5%') && w.includes('−17.9%') && w.includes('0.5× usual'), '5f market 7d −6.5%, 30d −17.9%, 0.5× usual');
  ok(w.includes('Usual = the last 30 days'), '5f market usual span = DAYS_BACK_USED 30 days');
  const big = await p.evaluate(() => { const s = [...document.querySelectorAll('section')].find(x => [...x.querySelectorAll('h3')].some(h => h.textContent === 'Was the move big?')); return s ? [...s.querySelectorAll('.chip .c')].map(x => x.textContent) : []; });
  ok(big.join(',') === D.market.BIGGEST_FOR_THEM.join(','), '5f market BIGGEST_FOR_THEM chips in file order, got ' + big);
  w = await sec(p, 'Who paid funding?'); ok(w.includes('Longs paid shorts about $4.2M in funding over the day'), '5f market funding paid $4.2M');
  w = await sec(p, 'Worst minute'); ok(w.includes('$11.4M forced out in one minute at 15:22 UTC') && /ETH[\s\S]*BTC[\s\S]*ZEC/.test(w), '5f market worst minute 15:22 UTC $11.4M ETH, BTC, ZEC');
  w = await sec(p, 'Large or small trades on Binance?'); ok(/Large fills\s*net bought \$44\.4M/.test(w) && /Small fills\s*net sold \$123\.9M/.test(w) && /Last minutes, not split\s*net sold \$6\.0M/.test(w) && Math.abs(D.market.BN_WHALE_NET.value + D.market.BN_RETAIL_NET.value + D.market.BN_FLOW_EDGE.value - D.market.NET_TAKER.value) < 1, '5j market large fills +$44.4M, small fills −$123.9M, last minutes −$6.0M (they add up to the takers net −$85.5M)');
  const sects = await p.$$eval('.sect .sd .sn', e => e.map(x => x.textContent)); ok(sects.join('|') === D.market.SECTORS.map(x => x.sector).join('|'), '5f sectors in file order (best first), got ' + sects.slice(0, 3));
  ok(sects[0] === 'Privacy' && sects[sects.length - 1] === 'DeFi', '5f sectors Privacy best, DeFi worst');
  w = await sec(p, 'Sectors'); ok(w.includes('+2.8%') && w.includes('−0.8%'), '5f sectors Privacy +2.8%, DeFi −0.8%');
  await p.click('.sect .sd summary'); ok(await p.$eval('.sect .sd', d => d.open && [...d.querySelectorAll('.chip .c')].map(x => x.textContent).join(',')) === D.market.SECTORS[0].coins.join(','), '5f click a sector shows its coins');
  // V7 layout (UX_RESEARCH_TRADER_INFO_V1 a159c0f7 section 4), market
  ok((await p.$$eval('.grp', e => e.map(x => x.id))).join() === G.join(), 'V8 market: the 9 sections in the brief order');
  ok((await p.$$eval('.secbar button', e => e.map(x => x.textContent))).join('|') === '1The day|2Why|3Who drove it|4Forced out|5When|6Last 14 days|7Unusual|8Into the next day|9Coins', 'V7 market: section bar names in order');
  ok((await p.$$('[data-unplaced]')).length === 0, 'V7 market: every panel placed in a section');
  for (const [t, g] of [['The day in 5 lines', 'g-day'], ['Totals', 'g-day'], ['Where did the money go?', 'g-day'], ['How broad was the move, coin by coin?', 'g-day'], ['Was the move big?', 'g-day'], ['Why did it move?', 'g-why'], ['Large or small trades on Binance?', 'g-drove'], ['Hyperliquid by account size', 'g-drove'], ['Hyperliquid: who was positioned how?', 'g-drove'], ['Who was aggressive?', 'g-drove'], ['Futures vs spot', 'g-drove'], ['Who paid funding?', 'g-drove'], ['Who was forced out?', 'g-forced'], ['Worst minute', 'g-forced'], ['When did it move, and when did it break?', 'g-when'], ['Where did it happen?', 'g-when'], ['Sectors', 'g-when'], ['The last 14 days', 'g-days14'], ['Unusual on Tue 27 Oct 2026', 'g-unusual'], ['Where were the forced orders?', 'g-risk'], ['What was scheduled after the day?', 'g-risk'], ['Which coins stood out?', 'g-coins'], ['All coins', 'g-coins']])
    ok((await grpOf(p, t)) === g, 'V7 market: ' + t + ' in ' + g);
  ok(await p.evaluate(() => { const h = [...document.querySelectorAll('h3')].find(x => /^Where were the forced orders\?/.test(x.textContent)); return !!(h && h.querySelector('.est')); }), 'V8 market: forced-order estimate marked estimated');
  ok(await p.evaluate(() => [...document.querySelectorAll('details.more > summary')].map(x => x.textContent).join('|')) === 'Show: Which coins moved when?|Show: All coins|Words used on this page|About this report (source file)', 'V8 market: heatmap, all-coins table, glossary and About collapsed');
  ok(await p.evaluate(() => [...document.querySelectorAll('details.more')].every(d => !d.open)), 'V7 market: collapsed by default');
  const strip = await p.$$eval('.unus .uchip', e => e.map(x => [x.textContent, x.dataset.go]));
  const MU = D.market.UNUSUAL_TODAY;
  ok(Array.isArray(MU) && strip.length === Math.min(5, MU.length) && strip.every((x, i) => x[0] === '◆ ' + MU[i].text && x[1] === (AL[MU[i].section] || MU[i].section)), 'V7 market strip = market.UNUSUAL_TODAY text and section in file order (5g), got ' + JSON.stringify(strip));
  ok(strip.length > 0 && strip.every(x => !/FOMC/.test(x[0])), '5k market 27 Oct: Unusual lists only what happened (no scheduled event chip)');
  ok(await p.evaluate(() => { const b = document.getElementById('g-unusual'); return !!(b && b.querySelector('.unus')); }), 'V8 market: Unusual on <D> is its own section (brief #10)');
  await p.click('.secbar button[data-go="risk"]'); await p.waitForTimeout(150);
  ok(await p.evaluate(() => { const r = document.getElementById('g-risk').getBoundingClientRect().top; return r >= 0 && r < 140; }), 'V7 market: the bar scrolls to Risk ahead');
  ok(await p.evaluate(() => location.hash) === '#market', 'V7 market: the bar keeps the address (#market)');
  ok(await p.evaluate(() => Math.abs(document.querySelector('.secbar').getBoundingClientRect().top) < 2), 'V7 market: the bar stays at the top when scrolled (sticky)');
  await p.waitForTimeout(250); ok(await p.evaluate(() => (document.querySelector('.secbar button.on') || {}).textContent) === '8Into the next day', 'V8 market: the bar marks the current section');
  await p.click('details.more > summary'); ok(await p.evaluate(() => document.querySelector('details.more').open && document.querySelectorAll('#mheat .hrow').length > 0), 'V7 market: opening the heatmap shows it');
  // V8 acceptance (QUANT brief 2b5a312f), market
  { const hl = await p.$$eval('.hl8 li', e => e.map(x => x.textContent)); const H = D.market.HEADLINES;
    ok(Array.isArray(H) && H.length === 5 && hl.join('|') === H.join('|'), 'V8 the day in 5 lines = market.HEADLINES as written, in order');
    ok(hl[0] === 'Median coin +0.7%, 65% of coins up; BTC +0.9% to $80,869.', 'V8 first headline matches the brief');
    const bk = await p.$$eval('.bkc .bn', e => e.map(x => +x.textContent)); const B = D.market.RETURN_BUCKETS;
    const withRet = Object.keys(D.coins).filter(k => D.coins[k].RET && D.coins[k].RET.value != null).length;
    ok(bk.length === 8 && bk.join() === B.map(b => b.n).join() && bk.reduce((a, b) => a + b, 0) === withRet, 'V8 return buckets: 8 bars = RETURN_BUCKETS n, adding up to the ' + withRet + ' coins with a return');
    await p.click('.bkc[data-i="4"]'); ok((await p.$eval('#bkl', e => e.innerText)).includes(B[4].coins[0]), 'V8 click a bucket lists its coins');
    const tm = await p.$$eval('.tm8 .tm', e => e.map(x => { const r = x.getBoundingClientRect(); return [x.dataset.coin, r.width * r.height, getComputedStyle(x).backgroundColor]; }));
    const withOI = Object.keys(D.coins).filter(k => D.coins[k].derived.OI_USD > 0).length;
    ok(tm.length === withOI && tm.length === 52, 'V8 treemap: one tile per coin with open interest (' + tm.length + ')');
    ok(tm.slice().sort((a, b) => b[1] - a[1])[0][0] === 'BTC', 'V8 treemap: the largest tile is BTC (largest OI)');
    { const named = await p.$$eval('.tm8 .tm b', e => e.map(x => x.textContent)), listed = await p.$$eval('.tms .chip .c', e => e.map(x => x.textContent));
      const all = new Set(named.concat(listed)); ok(all.size === withOI && named.length + listed.length === withOI, 'V8.1 (the owner: names not visible): every coin is named, on its tile (' + named.length + ') or in the list under the map (' + listed.length + ')');
      ok(await p.$$eval('.tm8 .tm', e => e.every(x => !x.querySelector('b') || (x.scrollWidth <= x.clientWidth + 1 && x.scrollHeight <= x.clientHeight + 1))), 'V8.1 treemap: no tile name is cut off'); }
    { const A = Object.fromEntries(tm.map(x => [x[0], x[1]])); const want = D.coins.BTC.derived.OI_USD / D.coins.ETH.derived.OI_USD, got = A.BTC / A.ETH;
      ok(Math.abs(got / want - 1) < 0.03, 'V8 treemap: tile areas follow open interest (BTC/ETH area ' + got.toFixed(2) + ' vs OI ' + want.toFixed(2) + ')'); }
    ok(tm.every(([k, , col]) => { const r = D.coins[k].RET.value; if (r == null || Math.abs(r) < 0.0025) return true; const m = /rgba?\((\d+), (\d+), (\d+)/.exec(col); return m && (r > 0 ? +m[3] > +m[1] : +m[1] > +m[3]); }), 'V8 treemap: tile colours match the sign of RET');
    const tot = await sec(p, 'Totals'); ok(tot.includes('$9.9M') && tot.includes('$33.8M') && tot.includes('0.4×') && tot.includes('+0.3%') && tot.includes('−$85.5M') && tot.includes('$4.2M') && tot.includes('Funding over the day') && tot.includes('+$134.7M'), 'V8 totals strip = the file (9.9M, 33.8M, 0.4x, +0.3%, -85.5M, 4.2M, +134.7M)');
    const co = await sec(p, 'Hyperliquid by account size'); ok(/Whales \(over \$1M\)\s*\+\$134\.7M\s*net buyers/.test(co) && /Retail \(under \$10k\)\s*\+\$8\.7M/.test(co), 'V8 HL cohort bars: whales +$134.7M net buyers, retail +$8.7M');
    const fo = await sec(p, 'Who was forced out?'); ok(fo.includes('$9.9M') && fo.includes('$33.8M') && fo.includes('0.4×') && fo.includes(D.market.MOST_LIQUIDATED[0]), 'V8 forced out: totals, x usual, most forced first coin');
    const g14 = await p.$$eval('.g14 .rl', e => e.length); const cols = await p.$$eval('.g14 .dh', e => e.length); const rep14 = await p.$$eval('.g14 .gc.rep', e => e.length);
    ok(g14 === Object.keys(D.coins).length && cols === 14 && rep14 === g14, 'V8 last 14 days: one row per coin, 14 columns, the report day outlined');
    const c0 = await p.$eval('.g14 .gc.rep', e => e.title); await p.click('#t14 button[data-i="2"]'); const c2 = await p.$eval('.g14 .gc.rep', e => e.title);
    ok(c0 !== c2 && /Tue 27 Oct 2026 · [+−]\d/.test(c2), 'V8 last 14 days: tabs switch the grid (day move ' + c2 + ')');
    const bad = ['trust ', '_proxy', "QUANT's list", 'not reviewed', "QUANT's sector", 'Did our system see it', 'Our alarms', /now/, /today/, /Today/];
    const pg = await p.evaluate(() => { const c = document.getElementById('page').cloneNode(true); c.querySelectorAll('ul.list li a').forEach(x => x.remove()); document.body.appendChild(c); const t = c.innerText; c.remove(); return t; });
    const hit = w => typeof w === 'string' ? pg.includes(w) : w.test(pg); ok(bad.every(w => !hit(w)), 'V8 blind test: no internal text, no now/today on the page (news titles are file data, left out): ' + bad.filter(hit));
    ok((await p.$eval('.gl8', d => d.textContent)).includes('basis point'), 'V8 blind test: plain words for the terms in a glossary fold');
    { const tips = await p.$$eval('abbr.tip8', e => e.map(x => x.textContent));
      ok(['bp', 'CVD', 'sampled', 'at base'].every(w => tips.includes(w)) && await p.$$eval('abbr.tip8', e => e.every(x => x.title.length > 10)), 'V8.3 plain words where the term stands: bp, CVD, sampled, base carry their meaning, got ' + [...new Set(tips)]);
      const gl = await p.$eval('.gl8', d => d.textContent); ok(gl.includes('Sampled') && gl.includes('Top 100 minus crowd'), 'V8.3 glossary adds sampled and top 100 minus crowd');
      const H = Object.keys(D.coins).map(k => [k, D.coins[k].derived.FUND_ANN_BN]).filter(x => x[1] != null).sort((a, b) => b[1] - a[1]);
      await p.click('#t14 button[data-i="0"]'); const w14 = await p.$eval('.w14', e => [...e.querySelectorAll('.chip14 b')].map(x => x.textContent)); const wt = await p.$eval('.w14', e => e.innerText);
      const F = Object.fromEntries(H); const topV = H.slice(0, 3).map(x => x[1]), botV = H.slice(-3).reverse().map(x => x[1]);
      ok(w14.length === 6 && w14.slice(0, 3).every((k, i) => F[k] === topV[i]) && w14.slice(3).every((k, i) => F[k] === botV[i]), 'V8.3 last 14 days in words: the 3 highest and 3 lowest funding on the report day (values), got ' + w14);
      const ties = H.filter(x => x[1] === topV[2]).length - topV.filter(v => v === topV[2]).length;
      ok(ties <= 0 || wt.includes('+' + ties + ' more at'), 'V8.3 ties at the funding cap said in words (+' + ties + ' more at the same value)');
      const allBuy = ['HL_RETAIL_NET', 'HL_SMALL_NET', 'HL_LARGE_NET', 'HL_WHALE_NET'].every(k => D.market[k].value > 0);
      ok(allBuy && (await p.$eval('.co8n', e => e.textContent)).includes('resting (limit) orders'), 'V8.3 HL sizes all net taker buyers: the page says the sellers were resting orders'); }
  }
 // V7.2 daily report
  t = await txt(p);
  ok(/Daily report: Tue 27 Oct 2026, 00:00-24:00 UTC, built \d{1,2} \w{3} \d{4} \d{2}:\d{2} UTC/.test(t), 'V7.2 header: Daily report: <D> 00:00-24:00 UTC, built <time>');
  ok(t.includes('Unusual on Tue 27 Oct 2026'), 'V7.2 strip reads Unusual on <D>');
  ok(t.includes('price at Tue 27 Oct 2026 24:00 UTC') && t.includes('median coin, at Tue 27 Oct 2026 24:00 UTC.'), 'V7.2 close values labelled at <D> 24:00 UTC');
  ok(t.includes('As of Tue 27 Oct 2026 24:00 UTC: key levels, forced orders, what was scheduled'), 'V7.2 Into the next day says as of <D> close');
  const OLD = ['price now', 'What can hit me next', 'Is this move big', 'Is leverage building', 'Before I trade it', 'Unusual today', 'None today', 'trades today', 'Today vs', 'Who is driving', 'How broad is', 'Where are the majors', 'Who is in,', 'how thick is', 'Risk ahead', 'What happened today'];
  const page = await p.evaluate(() => document.getElementById('page').innerText);
  ok(OLD.every(w => !page.includes(w)), 'V7.2 market: no present-tense / live wording left in the page (footer lines are the file\'s): ' + OLD.filter(w => page.includes(w)));
  await p.evaluate(() => window.scrollTo(0, 0)); await p.click('#pick'); await p.waitForTimeout(200);
  ok(await p.evaluate(() => { const d = document.getElementById('dd'), bb = d.getBoundingClientRect(); if (bb.height < 60) return false;
    return [12, 40, 80].every(y => { const e = document.elementFromPoint(bb.left + 20, bb.top + y); return !!(e && d.contains(e)); }); }), 'V7.1 : the coin list opens above the section bar, nothing covers it');
  await p.keyboard.press('Escape'); await p.click('body', { position: { x: 5, y: 400 } });
  if (OUT) await p.screenshot({ path: path.join(OUT, 'v8_market_1440.png'), fullPage: true });
  ok(!/\bNaN\b|undefined|\bnull\b|NEW_LONGS|SHORT_COVERING|NEW_SHORTS|LONG_UNWIND|NO_CLEAR_DRIVER|BELOW_BASE|LONGS_PAY_MORE|NO_VALUE|UNAVAILABLE_PART_MISSING/.test(t), 'market: no NaN/undefined/null/raw code');
  // ZEC
  await p.goto(BASE + '/static/intel_v9.html#coin=ZEC'); await p.waitForSelector('.coinhead'); t = await txt(p);
  ['$1,309.68', '+6.2%', '+5.3%', 'New longs', '+7.5%', '$617.2M', '0.2% a year', '11% a year', 'Below base', '0.9× usual', 'Zcash co-founder proposes ending grants subsidy'].forEach(s => ok(t.includes(s), 'ZEC shows ' + s));
  ok(await p.$$eval('.keys .spark', e => e.length) === 4, 'ZEC: 4 tiles with a 14-day line');
  ok(t.includes('Takers bought $57.3M more than they sold'), '12b ZEC takers bought $57.3M');
  ok(/\+5%\s*\$260\.7M\s*42% of OI/.test(t), '12b ZEC +5% $260.7M 42% of OI');
  if (OUT) await p.screenshot({ path: path.join(OUT, 'v8_coin_ZEC_1440.png'), fullPage: true });
  ok(!/\bNaN\b|undefined|\bnull\b|NEW_LONGS|BELOW_BASE|NO_VALUE/.test(t), 'ZEC: no NaN/undefined/null/raw code');
  // BTC
  await p.goto(BASE + '/static/intel_v9.html#coin=BTC'); await p.waitForSelector('.coinhead'); t = await txt(p);
  ok(t.includes('$80,869') && t.includes('BTC is the benchmark'), 'BTC page: $80,869, benchmark, no vs BTC number');
  ['Takers sold $146.0M more than they bought', '$15.2M', '$151.0M', '$1.38B', '$2.68B', '35% of OI', '−7.0 bp', '99 to 99.9% of its negative values', '−0.71 more asks', 'Funding higher than 49% of coins', 'Binance pays 4.8% a year less than Hyperliquid', 'Exchange notices', 'Lightning Maintenance'].forEach(x => ok(t.includes(x), '12b BTC shows ' + x));
  ok(/\+5%\s*\$2\.10B[\s\S]{0,40}\+3%\s*\$1\.29B[\s\S]{0,40}\+2%\s*\$973\.2M[\s\S]{0,40}\+1%\s*\$355\.7M/.test(t), 'BTC ladder above in order +5/+3/+2/+1% (2.10B, 1.29B, 973.2M, 355.7M)');
  ok(/−1%\s*\$15\.2M[\s\S]{0,40}−2%\s*\$151\.0M[\s\S]{0,40}−3%\s*\$1\.38B[\s\S]{0,40}−5%\s*\$2\.68B/.test(t), '12b BTC ladder in order -1/-2/-3/-5%');
  ok(!/\bNaN\b|undefined|\bnull\b|NO_VALUE|UNAVAILABLE_PART_MISSING|BELOW_BASE|ABOVE_YESTERDAYS_HIGH|INSIDE_YESTERDAYS_RANGE|BELOW_YESTERDAYS_LOW/.test(t), 'BTC: no NaN/undefined/null/raw code');
  // 5f BTC (interface 5f print column)
  w = await sec(p, 'Key levels'); ok(w.includes('$80,116 · $81,271 · $79,468'), '5f BTC open/high/low $80,116 / $81,271 / $79,468');
  ok(w.includes('high at 21:34 UTC') && w.includes('low at 10:16 UTC'), '5f BTC high at 21:34 UTC (1294), low at 10:16 UTC (616)');
  ok(w.includes('$80,313') && /closed ▲ \+0\.7% above VWAP/.test(w), '5f BTC VWAP $80,313, closed +0.7% above');
  ok(w.includes("Broke above yesterday's high") && w.includes('Sector: Majors'), "5f BTC broke above yesterday's high, sector Majors");
  w = await sec(p, 'Was the move big?'); ok(w.includes('−2.6%') && w.includes('−4.2%'), '5f BTC 7d −2.6%, 30d −4.2%');
  ok(w.includes('1.1× usual') && w.includes('usual move 0.8%') && w.includes('0.9× usual') && w.includes('high to low 2.3%'), '5f BTC 1.1× usual move 0.8%, range 0.9× usual, 2.3%');
  w = await sec(p, 'Where did it happen?'); ok(/−0\.4%[\s\S]*\+0\.3%[\s\S]*\+0\.9%[\s\S]*\+0\.1%/.test(w), '5f BTC sessions −0.4% / +0.3% / +0.9% / +0.1%');
  w = await sec(p, 'Who paid funding?'); ok(w.includes('Longs paid shorts about $2.1M in funding over the day'), '5f BTC longs paid about $2.1M');
  w = await sec(p, 'Worst minute'); ok(w.includes('$2.7M of shorts in one minute at 21:32 UTC'), '5f BTC worst minute $2.7M of shorts at 21:32 UTC');
  w = await sec(p, 'Large or small trades on Binance?'); ok(/Large fills\s*net sold \$30\.3M/.test(w) && /Small fills\s*net sold \$112\.9M/.test(w) && /Last minutes, not split\s*net sold \$2\.9M/.test(w), '5j BTC large fills −$30.3M, small fills −$112.9M, last minutes −$2.9M');
  ok(!w.includes('Coming'), '5f BTC whale panel filled');
  // V7 layout, BTC
  ok((await p.$$eval('.grp', e => e.map(x => x.id))).join() === G.join(), 'V8 BTC: the same 9 sections in order');
  ok((await p.$$eval('.secbar button', e => e.map(x => x.textContent))).pop() === '9Peers', 'V8 BTC: section 9 is Peers');
  ok((await p.$$('[data-unplaced]')).length === 0, 'V7 BTC: every panel placed');
  for (const [t, g] of [['Totals', 'g-day'], ['Key levels', 'g-risk'], ['Cost and crowding at the close', 'g-risk'], ['Futures vs spot, funding and the book', 'g-drove'], ['Why did BTC move?', 'g-why'], ['What was scheduled after the day?', 'g-risk'], ['Peers', 'g-coins'], ['Forced orders through the day', 'g-risk'], ['Who was forced out?', 'g-forced'], ['The last 14 days', 'g-days14'], ['Hyperliquid by account size', 'g-drove']])
    ok((await grpOf(p, t)) === g, 'V7 BTC: ' + t + ' in ' + g);
  { const pg = await p.evaluate(() => document.getElementById('page').innerText);
    ok(['price now', 'Before I trade it', 'Is funding stretched', 'Is the book thin', 'What is unusual for it', 'Who is driving it', 'Is it the coin', "Today's", 'at the day end', 'trades today', 'next 7 days', 'Unusual today'].every(w => !pg.includes(w)) && pg.includes('BTC at Tue 27 Oct 2026 24:00 UTC.') && pg.includes('to buy $10,000 at Tue 27 Oct 2026 24:00 UTC'), 'V7.2 BTC: report wording, close values at <D> 24:00 UTC'); }
  w = await sec(p, 'Hyperliquid: who was positioned how?');
  ok(/Accounts long \/ short\s*29,143 \/ 13,301/.test(w) && w.includes('$1.76B') && /Whales \(over \$1M\)\s*▲ \+\$66\.0M/.test(w) && /Top 100 positions\s*44% long/.test(w), '5h HL BTC 27 Oct: 29,143 vs 13,301 accounts, OI $1.76B, whales +$66.0M, top 100 44% long');
  { const pb = await p.evaluate(() => document.getElementById('page').innerText); const bb = ["QUANT's list", 'not reviewed', 'trust ', '_proxy', 'Our alarms', 'Did our system see it'];
    ok(bb.every(w => !pb.includes(w)), 'V8 BTC: no internal text: ' + bb.filter(w => pb.includes(w))); }
  ok((await p.$$('.co8n')).length === 0, 'V8.3 BTC HL sizes on both sides: no resting-orders note');
  { const w14b = await p.$eval('.w14', e => e.innerText); ok(/Its highest days/.test(w14b) && /Its lowest days/.test(w14b), 'V8.3 BTC last 14 days: its highest and lowest days in words'); }
  w = await sec(p, 'Peers'); ok(w.includes('Majors') && /BTC \(this coin\)/.test(w) && w.includes('ETH'), 'V7 BTC peers: Majors, BTC (this coin), ETH');
  const bs = await p.$$eval('.unus .uchip', e => e.map(x => [x.textContent, x.dataset.go]));
  const BU = D.coins.BTC.derived.UNUSUAL_TODAY;
  ok(bs.length === Math.min(5, BU.length) && bs.every((x, i) => x[0] === '◆ ' + BU[i].text && x[1] === (AL[BU[i].section] || BU[i].section)), 'V7 BTC strip = derived.UNUSUAL_TODAY in file order, got ' + JSON.stringify(bs));
  ok(bs.length === 3 && bs[0][0].includes('futures vs spot') && bs[1][0].includes('35% of OI') && bs[2][0].includes("above yesterday's high"), '5g BTC 27 Oct: futures vs spot, 35% of OI within 5% below (est.), above yesterday high');
  await p.click('.unus .uchip[data-go="risk"]'); await p.waitForTimeout(150);
  ok(await p.evaluate(() => { const r = document.getElementById('g-risk').getBoundingClientRect().top; return r >= 0 && r < 140 && /coin=BTC/.test(location.hash); }), 'V7 BTC: a strip chip scrolls to its section, the address stays #coin=BTC');
  await p.goto(BASE + '/static/intel_v9.html#coin=HYPE'); await p.waitForSelector('.coinhead'); ok((await txt(p)).includes('HYPE'), 'HYPE page');
  // PEPE + unknown
  await p.goto(BASE + '/static/intel_v9.html#coin=PEPE'); await p.waitForSelector('.coinhead'); t = await txt(p); ok(t.includes('PEPE'), 'PEPE page');
  await p.goto(BASE + '/static/intel_v9.html#coin=NOPE'); await p.waitForSelector('.keys'); t = await txt(p); ok(t.includes("NOPE is not in this day's file"), 'unknown coin says so and shows the market');
  // 3 coins cell by cell (RET, VS_BTC, price) from the file
  const names = Object.keys(D.coins).sort(); const pick = [names[3], names[Math.floor(names.length / 2)], names[names.length - 2]];
  for (const c of pick) {
    await p.goto(BASE + '/static/intel_v9.html#coin=' + c); await p.waitForSelector('.coinhead'); t = await txt(p);
    const r = D.coins[c].RET.value, vb = D.coins[c].derived.VS_BTC, act = D.coins[c].derived.ACTIVITY;
    ok(r == null ? true : t.includes(pct(r, true)), c + ' RET ' + (r == null ? 'null' : pct(r, true)));
    ok(vb == null ? true : t.includes(pct(vb, true) + ' vs BTC'), c + ' VS_BTC ' + (vb == null ? 'null' : pct(vb, true)));
    ok(act == null ? t.includes('No data') : t.includes(act.toFixed(1) + '× usual'), c + ' activity');
    const dv = D.coins[c].derived, PW = { ABOVE_YESTERDAYS_HIGH: "Broke above yesterday's high", BELOW_YESTERDAYS_LOW: "Broke below yesterday's low", INSIDE_YESTERDAYS_RANGE: "Stayed inside yesterday's range" };
    ok(dv.PRIOR_DAY == null ? true : t.includes(PW[dv.PRIOR_DAY]), c + ' 5f prior day ' + dv.PRIOR_DAY);
    ok(dv.MOVE_VS_USUAL == null ? true : t.includes(dv.MOVE_VS_USUAL.toFixed(1) + '× usual'), c + ' 5f move vs usual');
    ok(dv.SECTOR == null ? true : t.includes('Sector: ' + dv.SECTOR), c + ' 5f sector ' + dv.SECTOR);
    ok((await p.$$('.unus .uchip')).length === (Array.isArray(dv.UNUSUAL_TODAY) ? Math.min(5, dv.UNUSUAL_TODAY.length) : -1) && (dv.UNUSUAL_TODAY.length ? true : t.includes('Nothing unusual vs its usual days')), c + ' V7 strip chips = derived.UNUSUAL_TODAY (max 5; empty says so)');
    ok((await p.$$('[data-unplaced]')).length === 0 && (await p.$$('.grp')).length === 9, c + ' V8 9 sections, every panel placed');
  }

  // V9.0 (QUANT brief PROMPT_UI_INTEL_V9_CHARTS.md, interface 5k): what changed, worth watching, worst minute $ per coin
  { const q = await b.newPage({ viewport: { width: 1440, height: 1000 } }); q.on('pageerror', e => errs.push(e.message)); q.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await q.goto(BASE + '/static/intel_v9.html#market'); await q.waitForSelector('.keys', { timeout: 30000 });
    const T = await q.evaluate(() => [...document.querySelectorAll('#g-day > section h3')].map(x => x.textContent));
    const i5 = T.indexOf('The day in 5 lines');
    ok(i5 >= 0 && T[i5 + 1] === 'What changed since the day before' && T[i5 + 2] === 'Worth watching', 'V9 market: What changed, then Worth watching, right after The day in 5 lines: ' + T.join('|'));
    const CH = D.market.CHANGES, rows = await q.$$eval('.ch9r', e => e.map(x => [x.querySelector('.ct').textContent, x.querySelector('.cy') ? x.querySelector('.cy').textContent : null, x.querySelector('.cn') ? x.querySelector('.cn').textContent : null, x.dataset.go]));
    ok(Array.isArray(CH) && rows.length === Math.min(5, CH.length) && rows.every((r, i) => r[0] === CH[i].text && r[3] === (AL[CH[i].section] || CH[i].section)), 'V9 market CHANGES: text and section = the file, in order: ' + JSON.stringify(rows));
    const r0 = rows.find(r => /whales turned net buyers/.test(r[0])); ok(!!r0 && r0[1] === '−$56.4M' && r0[2] === '+$134.7M', '5k 27 Oct: HL whales before -> after = -$56.4M -> +$134.7M: ' + JSON.stringify(r0));
    const r1 = rows.find(r => /funding below base/.test(r[0])); ok(!!r1 && r1[1] === '18' && r1[2] === '28', '5k 27 Oct: funding below base 18 -> 28');
    const r2 = rows.find(r => /Binance takers turned net sellers/.test(r[0])); ok(!!r2 && r2[1] === '+$260.0M' && r2[2] === '−$85.5M', '5k 27 Oct: takers +$260.0M -> -$85.5M');
    const W = D.market.WATCH, cards = await q.$$eval('.w9c', e => e.map(x => ({ c: x.querySelector('.w9n').textContent, y: x.querySelector('.w9y').textContent, s: [...x.querySelectorAll('.w9g')].map(g => [g.firstChild.textContent, g.dataset.sec, g.getAttribute('href'), g.querySelector('.w9w') ? g.querySelector('.w9w').textContent : null]) })));
    ok(Array.isArray(W) && cards.length === Math.min(5, W.length) && cards.map(x => x.c).join(',') === W.slice(0, 5).map(x => x.coin).join(','), 'V9 WATCH: coins = the file in order (27 Oct ZEC, HYPE, PEPE, TRX, BTC): ' + cards.map(x => x.c));
    ok(cards.map(x => x.c).join(',') === 'ZEC,BCH,HYPE,BTC,PEPE', 'R20 27 Oct: WATCH ZEC, BCH, HYPE, BTC, PEPE (TRX out)');
    ok(cards.every((x, i) => x.y === W[i].why && x.s.length === W[i].signals.length && x.s.every((g, j) => g[0] === W[i].signals[j].text && g[3] === (W[i].signals[j].why || null) && g[1] === (AL[W[i].signals[j].section] || W[i].signals[j].section) && g[2] === '#coin=' + W[i].coin)), 'V9 WATCH: why + every signal text, its own why (R20 signals[].why), section and coin link = the file');
    ok(W.every(w => w.signals.every(x => typeof x.why === 'string' && x.why.length > 0)), 'R20 27 Oct: every WATCH signal has its why (so every chip shows one)');
    ok((await q.evaluate(() => document.body.innerText)).includes('Facts of the day that line up. Not advice.'), 'V9 WATCH label: Facts of the day that line up. Not advice.');
    const zr = await q.evaluate(() => [...document.querySelectorAll('.w9c')][0].querySelector('.w9h .num').textContent); ok(/6\.2%/.test(zr), 'V9 WATCH ZEC day move +6.2%: ' + zr);
    const wm = await q.evaluate(() => { const s = [...document.querySelectorAll('section')].find(x => [...x.querySelectorAll('h3')].some(h => h.textContent === 'Worst minute')); return s ? [...s.querySelectorAll('.chip')].map(c => c.textContent) : []; });
    ok(wm.join('|') === 'ETH$10.6M shorts|BTC$368k shorts|ZEC$233k shorts', '5k worst minute $ per coin: ETH $10.6M shorts, BTC $368k, ZEC $233k: ' + wm.join('|'));
    // a signal chip opens the coin page at its section
    await q.click('.w9g[data-sec="drove"]'); await q.waitForSelector('.coinhead'); await q.waitForTimeout(400);
    ok(await q.evaluate(() => { const g = document.getElementById('g-drove').getBoundingClientRect().top; return location.hash.startsWith('#coin=') && g >= 0 && g < 120; }), 'V9 WATCH signal chip opens the coin page at its section');
    // a CHANGES row jumps to its section
    await q.goto(BASE + '/static/intel_v9.html#market'); await q.waitForSelector('.keys'); await q.click('.ch9r[data-go="drove"]'); await q.waitForTimeout(300);
    ok(await q.evaluate(() => { const g = document.getElementById('g-drove').getBoundingClientRect().top; return g >= 0 && g < 120; }), 'V9 CHANGES row jumps to its section');
    // coin page: its own changes after Totals, no WATCH
    await q.goto(BASE + '/static/intel_v9.html#coin=BTC'); await q.waitForSelector('.coinhead');
    const BT = await q.evaluate(() => [...document.querySelectorAll('#g-day > section h3')].map(x => x.textContent)), BC = D.coins.BTC.derived.CHANGES;
    ok(BT[BT.indexOf('Totals') + 1] === 'What changed since the day before' && !BT.includes('Worth watching'), 'V9 BTC: What changed after Totals, no Worth watching');
    const brow = await q.$$eval('.ch9r', e => e.map(x => [x.querySelector('.ct').textContent, x.querySelector('.cy') ? x.querySelector('.cy').textContent : null, x.querySelector('.cn') ? x.querySelector('.cn').textContent : null]));
    ok(Array.isArray(BC) && brow.length === Math.min(5, BC.length) && brow.every((r, i) => r[0] === BC[i].text), 'V9 BTC CHANGES = derived.CHANGES text in order');
    const bf = brow.find(r => /^funding:/.test(r[0])); ok(!!bf && bf[1] === 'At base' && bf[2] === 'Below base', 'V9 BTC funding state before -> after in words (At base -> Below base): ' + JSON.stringify(bf));
    const nc = Object.keys(D.coins).find(k => D.coins[k].derived && D.coins[k].derived.CHANGES == null);
    if (nc) { await q.goto(BASE + '/static/intel_v9.html#coin=' + nc); await q.waitForSelector('.coinhead'); ok((await q.evaluate(() => document.body.innerText)).includes('No previous report for this coin.'), 'V9 coin with no CHANGES says so (' + nc + ')'); }
    const s390 = await b.newPage({ viewport: { width: 390, height: 900 } }); await s390.goto(BASE + '/static/intel_v9.html#market'); await s390.waitForSelector('.keys');
    ok(await s390.evaluate(() => document.documentElement.scrollWidth <= 392 && [...document.querySelectorAll('.w9c,.ch9r')].every(x => x.getBoundingClientRect().right <= 391)), 'V9 390 px: changes and watch cards fit, no horizontal scroll');
    await s390.close();
    // V9.1 coin chart (brief 2.1): candles + 4 panes, one crosshair, one read-out; Lightweight Charts 5.2.1 vendored
    for (const cc of ['BTC', 'ZEC', 'PEPE']) {
      await q.goto(BASE + '/static/intel_v9.html#coin=' + cc); await q.waitForSelector('.coinhead'); await q.waitForSelector('#c9 canvas', { timeout: 15000 });
      const CD = D.coins[cc].derived.CANDLES_H, cv = await q.evaluate(() => { const P = LWC9.panes(); return { v: LightweightCharts.version(), n: P.length, c: P[0].getSeries()[0].data().map(x => 'open' in x ? [x.open, x.high, x.low, x.close] : null),
        ls: P[1].getSeries()[0].data().map(x => 'value' in x ? x.value : null), ll: P[1].getSeries()[1].data().map(x => 'value' in x ? -x.value : null), oi: P[2].getSeries()[0].data().map(x => 'value' in x ? x.value : null),
        fu: P[3].getSeries()[0].data().map(x => 'value' in x ? x.value : null), nt: P[4].getSeries()[0].data().map(x => 'value' in x ? x.value : null), cvd: P[4].getSeries()[1].data().map(x => 'value' in x ? x.value : null),
        t: P[0].getSeries()[0].data().map(x => x.time) }; });
      const C = D.coins[cc], eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
      ok(cv.v === '5.2.1' && cv.n === 5, cc + ' V9.1 chart: Lightweight Charts 5.2.1, 5 panes (' + cv.v + ', ' + cv.n + ')');
      ok(eq(cv.c, CD), cc + ' V9.1 candles = derived.CANDLES_H, all 24 hours');
      ok(cv.t[0] === Date.UTC(2026, 9, 27) / 1000 && cv.t.every((x, i) => x === cv.t[0] + i * 3600), cc + ' V9.1 candles at 27 Oct 00:00..23:00 UTC, one an hour');
      ok(eq(cv.ls, C.LIQ_SHORT_H.value) && eq(cv.ll, C.LIQ_LONG_H.value), cc + ' V9.1 forced orders pane = LIQ_SHORT_H up, LIQ_LONG_H down');
      ok(eq(cv.oi, C.OI_H.value), cc + ' V9.1 open interest pane = OI_H');
      ok(cv.fu.every((x, i) => C.FUND_H.value[i] == null ? x == null : Math.abs(x - C.FUND_H.value[i] * 1e4) < 1e-9), cc + ' V9.1 funding pane = FUND_H in bp per hour');
      ok(eq(cv.nt, C.derived.NET_TAKER_H) && eq(cv.cvd, C.derived.CVD_H), cc + ' V9.1 takers pane = NET_TAKER_H bars + CVD_H line');
      const lab = await q.$$eval('#c9 .c9p', e => e.map(x => x.textContent));
      ok(lab.length === 4 && /^Forced orders/.test(lab[0]) && /^Open interest/.test(lab[1]) && /^Funding/.test(lab[2]) && /^Binance takers/.test(lab[3]), cc + ' V9.1 the 4 panes are labelled: ' + lab.join('|'));
      const rd = await q.$eval('#c9r', e => [e.dataset.hour, e.innerText]);
      ok(rd[0] === '23', cc + ' V9.1 read-out shows the last hour before any hover');
    }
    // BTC first 3 hours as printed by the job (5k: hour 0 = [80115.9, 80350.3, 80115.9, 80194.5]); hover each hour
    await q.goto(BASE + '/static/intel_v9.html#coin=BTC'); await q.waitForSelector('#c9 canvas', { timeout: 15000 });
    await q.evaluate(() => document.querySelector('#c9').scrollIntoView({ block: 'center' })); await q.waitForTimeout(300); const sx = await q.evaluate(() => { const r = document.querySelector('#c9').getBoundingClientRect(); return [r.left, r.top]; });
    const BC3 = [], HX = [];
    for (const h of [0, 1, 2]) { for (let dx = 2; dx < 400; dx += 6) { await q.mouse.move(sx[0] + dx, sx[1] + 120); await q.waitForTimeout(60); if (await q.$eval('#c9r', e => e.dataset.hour) === String(h)) { HX.push(dx); break; } } BC3.push(await q.$eval('#c9r', e => [e.dataset.hour, e.innerText.replace(/\n/g, ' ')])); }
    ok(BC3[0][0] === '0' && BC3[0][1].includes('$80,116 · $80,350 · $80,116 · $80,195'), 'V9.1 BTC hour 0 read-out = CANDLES_H [80115.9, 80350.3, 80115.9, 80194.5]: ' + BC3[0][1]);
    ok(BC3[1][0] === '1' && BC3[2][0] === '2' && BC3.every((r, h) => r[1].includes('Shorts forced out ' + (D.coins.BTC.LIQ_SHORT_H.value[h] >= 1e3 ? '$' : ''))), 'V9.1 BTC hours 1, 2: one read-out, every pane: ' + BC3.map(r => r[0]).join(','));
    const c01 = await q.evaluate(() => [0, 1].map(h => LWC9.timeScale().timeToCoordinate(Date.UTC(2026, 9, 27) / 1000 + h * 3600)));
    const bw = c01[1] - c01[0]; ok(HX.length === 3 && HX[0] < c01[1] && HX[1] - HX[0] < 1.5 * bw && HX[2] - HX[1] < 1.5 * bw && HX[1] - HX[0] > 0.5 * bw, 'V9.1 the read-out follows the crosshair: hour 0 shows while the pointer is on the first candle (x ' + HX.join(',') + ', candle 1 at ' + Math.round(c01[1]) + ')');
    ok(BC3[0][1].includes('Open interest ' + Math.round(D.coins.BTC.OI_H.value[0]).toLocaleString('en-US') + ' coins'), 'V9.1 BTC hour 0 read-out: open interest = OI_H[0] coins');
    ok(BC3[0][1].includes('Hour 00:00-01:00 UTC') && /Funding [0-9.−-]+ bp per hour/.test(BC3[0][1]) && /CVD [+−]\$/.test(BC3[0][1]), 'V9.1 BTC read-out names the hour in UTC, funding in bp, CVD');
    ok(await q.evaluate(() => /When did BTC move/.test(document.body.innerText) && !document.getElementById('chC')), 'V9.1 BTC: the old line chart is replaced by the candle chart');
    ok(await q.evaluate(() => /TradingView Lightweight Charts/.test(document.querySelector('.about8').textContent) && !!document.querySelector('#c9 a[href*="tradingview.com"]')), 'V9.1 attribution: About fold names TradingView Lightweight Charts, chart logo links tradingview.com');
    await q.goto(BASE + '/static/intel_v9.html#market'); await q.waitForSelector('.keys'); ok(await q.evaluate(() => !document.getElementById('c9') && !!document.getElementById('m9') && LWC9 && LWC9.panes().length === 3), 'V9.1/V9.3 market: no coin chart left, the market chart is there');
    // V9.2 (brief 2.2): forced orders by price at the close on the price axis (derived.LADDER), and the hour-by-level heatmap's $ scale
    for (const cc of ['BTC', 'ZEC']) {
      await q.goto(BASE + '/static/intel_v9.html#coin=' + cc); await q.waitForSelector('#c9 .c9mb', { timeout: 15000 });
      const LD = D.coins[cc].derived.LADDER, mb = await q.$$eval('#c9 .c9mb', e => e.map(x => ({ k: x.dataset.k, t: x.textContent, y: parseFloat(x.style.top), w: parseFloat(x.querySelector('i').style.width) })));
      const cl = await q.$eval('#c9 .c9mc', e => parseFloat(e.style.top)), usdT = v => { const a = Math.abs(v); return a >= 1e9 ? '$' + (a / 1e9).toFixed(2) + 'B' : a >= 1e6 ? '$' + (a / 1e6).toFixed(1) + 'M' : a >= 1e3 ? '$' + Math.round(a / 1e3) + 'k' : '$' + Math.round(a); };
      const want = []; LD.pct.forEach((p, i) => { want.push('up' + p + ':+' + p + '% ' + usdT(LD.up_usd[i])); want.push('down' + p + ':−' + p + '% ' + usdT(LD.down_usd[i])); });
      ok(mb.map(x => x.k + ':' + x.t).sort().join('|') === want.sort().join('|'), cc + ' V9.2 price-axis bars = derived.LADDER (each level, side, $): ' + mb.map(x => x.k + ':' + x.t).join('|'));
      const ups = mb.filter(x => x.k.startsWith('up')), dns = mb.filter(x => x.k.startsWith('down'));
      ok(ups.every(x => x.y + 6 < cl) && dns.every(x => x.y + 6 > cl), cc + ' V9.2 shorts levels sit above the close, longs below');
      const byP = a => a.slice().sort((x, y) => parseInt(x.k.replace(/\D/g, '')) - parseInt(y.k.replace(/\D/g, '')));
      const yx = await q.evaluate(() => { const cs = LWC9.panes()[0].getSeries()[0], d = cs.data(), last = d.filter(x => 'close' in x).pop().close; return [-5, -3, -2, -1, 1, 2, 3, 5].map(p => [(p > 0 ? 'up' : 'down') + Math.abs(p), cs.priceToCoordinate(last * (1 + p / 100))]); });
      ok(mb.every(x => { const w = yx.find(z => z[0] === x.k); return w && Math.abs(x.y + 6 - w[1]) < 1.5; }), cc + ' V9.2 each bar sits at its price level: close x (1 +/- pct%) on the price axis');
      ok(byP(ups).every((x, i, a) => i === 0 || x.y < a[i - 1].y) && byP(dns).every((x, i, a) => i === 0 || x.y > a[i - 1].y), cc + ' V9.2 farther levels sit farther from the close');
      const mxv = Math.max(...LD.up_usd, ...LD.down_usd); ok(mb.every(x => { const v = LD[(x.k.startsWith('up') ? 'up' : 'down') + '_usd'][LD.pct.indexOf(parseInt(x.k.replace(/\D/g, '')))]; return Math.abs(x.w - Math.max(2, v / mxv * 100)) < 0.11; }), cc + ' V9.2 bar length = $ against the largest level');
      ok((await q.$eval('#c9 .c9mh', e => e.textContent)) === 'Forced orders if price moves (estimated)', cc + ' V9.2 the price-axis map is labelled estimated');
      const LH = D.coins[cc].derived.LADDER_H, hmx = Math.max(...LH.up.flat().concat(LH.down.flat()).filter(v => typeof v === 'number'));
      ok((await q.$eval('.hs9', e => e.textContent)).includes('the darkest cell = ' + usdT(hmx)), cc + ' V9.2 heatmap legend: the $ scale ends at the grid max ' + usdT(hmx));
    }
    // V9.2 blind test V3 (QUANT 18:41:06Z): pane names on the chart, hourly axis, funding axis in bp, no error when routes change fast, treemap
    await q.goto(BASE + '/static/intel_v9.html#coin=BTC'); await q.waitForSelector('#c9 canvas', { timeout: 15000 }); await q.waitForTimeout(300);
    const hx = await q.$$eval('#c9x span', e => e.map(x => x.textContent)); ok(hx.join(',') === Array.from({ length: 24 }, (_, i) => String(i).padStart(2, '0')).join(','), 'V9.2 BTC 1440: an hour label for every hour 00..23: ' + hx.join(','));
    ok(await q.evaluate(() => { const p = LWC9.panes(); return p[3].getSeries()[0].priceFormatter().format(0.1) === '0.10 bp'; }), 'V9.2 the funding pane has its own axis in bp');
    ok(await q.evaluate(() => { const er = document.getElementById('c9').getBoundingClientRect(); const P = LWC9.panes(), L = [...document.querySelectorAll('#c9 .c9p')]; return L.length === 4 && L.every((d, i) => Math.abs(parseFloat(d.style.top) - (P[i + 1].getHTMLElement().getBoundingClientRect().top - er.top + 3)) < 2); }), 'V9.2 each pane name sits at the top of its own pane');
    const e0 = errs.length;
    for (const hsh of ['#market', '#coin=ZEC', '#coin=BTC', '#market', '#coin=PEPE', '#coin=ETH']) { await q.evaluate(h => { location.hash = h; }, hsh); await q.waitForTimeout(40); }
    await q.waitForTimeout(1500); ok(errs.length === e0, 'V9.2 fast route changes (market, ZEC, BTC, market, PEPE, ETH): no console error (blind test V3 labels() error): ' + JSON.stringify(errs.slice(e0, e0 + 2)));
    ok(await q.evaluate(() => location.hash === '#coin=ETH' && document.querySelectorAll('#c9 .c9p').length === 4 && document.querySelectorAll('#c9x span').length === 24), 'V9.2 after fast route changes the ETH chart has its pane names and hours');
    { const hp = await b.newPage({ viewport: { width: 1440, height: 1000 } }); await hp.goto(BASE + '/static/u2.css');
      await hp.setContent('<iframe id=f style="display:none;width:1200px;height:900px" src="' + BASE + '/static/intel_v9.html#coin=BTC"></iframe>'); await hp.waitForTimeout(3500);
      await hp.evaluate(() => { document.getElementById('f').style.display = 'block'; }); await hp.waitForTimeout(1200);
      const hf = hp.frames().find(x => /intel_v9/.test(x.url())); const st = hf ? await hf.evaluate(() => [document.querySelectorAll('#c9 .c9p').length, document.querySelectorAll('#c9x span').length, document.querySelectorAll('#c9 .c9mb').length]) : [];
      ok(st.join(',') === '4,24,8', 'V9.2 a page loaded hidden (UI2 tab not shown yet) draws pane names, 24 hours and the 8 price-axis bars once shown: ' + st.join(',')); await hp.close(); }
    await q.goto(BASE + '/static/intel_v9.html#market'); await q.waitForSelector('.tm8');
    const sw = await q.$$eval('.tm8 + .lnlab .sw', e => e.length); ok(sw === 7, 'V9.2 treemap legend: 7 colour steps (-5%, -2%, -0.5%, flat, +0.5%, +2%, +5%): ' + sw);
    const tm = await q.$$eval('.tm8 .tm', e => e.map(x => [x.dataset.coin, x.textContent, x.style.background]));
    const pe = tm.find(x => x[0] === 'PEPE'); ok(!!pe && pe[1].includes('PEPE') && pe[1].includes('+6.3%'), 'V9.2 a mid tile carries its % (PEPE +6.3%): ' + (pe && pe[1]));
    const bn = tm.find(x => x[0] === 'BNB'), al = bn && parseFloat((bn[2].match(/,\s*([0-9.]+)\)$/) || [])[1]); ok(al >= 0.5, 'V9.2 treemap: a small move (BNB +0.3%) is clearly coloured (was 0.32 before V9.2) (alpha ' + al + ')');
    // V9.3 (brief 2.3): the market chart: every coin's path, the median, top 3 / bottom 3 named at the right; forced orders and takers panes
    await q.goto(BASE + '/static/intel_v9.html#market'); await q.waitForSelector('#m9 canvas', { timeout: 15000 }); await q.waitForTimeout(400);
    const MK = D.market, NM = Object.keys(D.coins), TU = MK.TOP_UP.slice(0, 3), TD = MK.TOP_DOWN.slice(0, 3);
    const mv = await q.evaluate(() => { const P = LWC9.panes(); const s0 = P[0].getSeries(); return { n: P.length, lines: s0.map(s => ({ c: s.options().color, w: s.options().lineWidth, d: s.data().map(x => 'value' in x ? x.value : null) })),
      ls: P[1].getSeries()[0].data().map(x => 'value' in x ? x.value : null), ll: P[1].getSeries()[1].data().map(x => 'value' in x ? -x.value : null), nt: P[2].getSeries()[0].data().map(x => 'value' in x ? x.value : null), cv: P[2].getSeries()[1].data().map(x => 'value' in x ? x.value : null) }; });
    const near = (a, b) => a.length === b.length && a.every((x, i) => b[i] == null ? x == null : Math.abs(x - b[i] * 100) < 1e-9);
    ok(mv.n === 3 && mv.lines.length === NM.length + 1, 'V9.3 market chart: 3 panes, one line per coin (' + NM.length + ') + the median: ' + mv.n + ', ' + mv.lines.length);
    const paths = NM.map(k => D.coins[k].derived.PATH_OPEN).concat([MK.PATH_OPEN_MEDIAN]);
    ok(paths.every(p => mv.lines.some(l => near(l.d, p))), 'V9.4 (R21, 5l) every line = a coin\'s derived.PATH_OPEN (or market.PATH_OPEN_MEDIAN) x 100, 25 points from 00:00, every coin drawn');
    ok(paths.every(p => p.length === 25 && p[0] === 0) && Math.abs(D.coins.ZEC.derived.PATH_OPEN[24] - D.coins.ZEC.RET.value) < 1e-9, '5l acceptance: 25 points from 0.0, ZEC last = RET');
    ok(mv.lines.filter(l => l.c === '#26a69a').length === 3 && mv.lines.filter(l => l.c === '#ef5350').length === 3 && mv.lines.filter(l => l.w === 3).length === 1, 'V9.3 3 green (top), 3 red (bottom), 1 bold median');
    ok(TU.every(k => mv.lines.some(l => l.c === '#26a69a' && near(l.d, D.coins[k].derived.PATH_OPEN))) && TD.every(k => mv.lines.some(l => l.c === '#ef5350' && near(l.d, D.coins[k].derived.PATH_OPEN))), 'V9.3 the coloured lines are the file\'s TOP_UP / TOP_DOWN first 3: ' + TU + ' / ' + TD);
    ok(near(mv.lines.find(l => l.w === 3).d, MK.PATH_OPEN_MEDIAN), 'V9.4 the bold line is market.PATH_OPEN_MEDIAN');
    ok(JSON.stringify(mv.ls) === JSON.stringify(MK.LIQ_SHORT_H.value) && JSON.stringify(mv.ll) === JSON.stringify(MK.LIQ_LONG_H.value) && JSON.stringify(mv.nt) === JSON.stringify(MK.NET_TAKER_H) && JSON.stringify(mv.cv) === JSON.stringify(MK.CVD_H), 'V9.3 market panes = LIQ_SHORT_H / LIQ_LONG_H and NET_TAKER_H / CVD_H');
    const pt = x => (x * 100 > 0 ? '+' : x * 100 < 0 ? '−' : '') + Math.abs(x * 100).toFixed(1) + '%';
    const nl = await q.$$eval('#m9 .m9n', e => e.map(x => x.textContent));
    ok(nl.length === 7 && TU.concat(TD).every(k => nl.includes(k + ' ' + pt(D.coins[k].RET.value))) && nl.includes('median ' + pt(MK.PATH_OPEN_MEDIAN[24])), 'V9.4 right-edge names: top 3, bottom 3 with their day move (= RET, R21) and the median: ' + nl.join('|'));
    ok(await q.evaluate(() => { const ys = [...document.querySelectorAll('#m9 .m9n')].map(x => parseFloat(x.style.top)).sort((a, b) => a - b); return ys.every((y, i) => i === 0 || y - ys[i - 1] >= 12.9); }), 'V9.3 the right-edge names do not overlap');
    ok((await q.$$eval('#m9 .c9p', e => e.length)) === 3 && (await q.$$eval('#m9x span', e => e.length)) === 24, 'V9.3 market chart: 3 pane names, 24 hour labels');
    const mr = await q.$eval('#m9r', e => [e.dataset.hour, e.innerText.replace(/\n/g, ' ')]);
    ok(mr[0] === '24' && mr[1].includes('At 24:00 UTC, the close') && mr[1].includes('Top 3 ' + TU.map(k => k + ' ' + pt(D.coins[k].RET.value)).join(' · ')) && mr[1].includes('Median coin ' + pt(MK.PATH_OPEN_MEDIAN[24])), 'V9.4 market read-out at the close: median and top 3 = their day move: ' + mr[1].slice(0, 160));
    ok(await q.evaluate(() => !document.getElementById('chM')), 'V9.3 the old market line chart is replaced');
    // V9.4 (brief 3 + 2.7 + 2.8): green up / red down; longs orange / shorts blue; Binance waterfall ends at NET_TAKER; coin sessions next to the market's
    await q.goto(BASE + '/static/intel_v9.html#market'); await q.waitForSelector('.keys');
    const cv = await q.evaluate(() => { const g = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim(); return [g('--up'), g('--down'), g('--short'), g('--long')]; });
    ok(cv.join(',') === '#26a69a,#ef5350,#5b9dff,#ff8a3d', 'V9.4 dark colours: up green, down red, shorts blue, longs orange: ' + cv.join(','));
    ok(await q.evaluate(() => { const r = [...document.querySelectorAll('.tm8 .tm')]; const z = r.find(x => x.dataset.coin === 'ZEC'), u = r.find(x => x.dataset.coin === 'UNI'); return z && /rgba?\(38, 166, 154/.test(z.style.background) && u && /rgba?\(239, 83, 80/.test(u.style.background); }), 'V9.4 treemap: up tiles green (ZEC), down tiles red (UNI)');
    ok(await q.evaluate(() => { const f = document.querySelector('.forced'); if (!f) return false; const l = f.querySelector('.long'), s = f.querySelector('.short'); return !!l && !!s && getComputedStyle(l).color === 'rgb(255, 138, 61)' && getComputedStyle(s).color === 'rgb(91, 157, 255)'; }), 'V9.4 forced-out tile: longs orange, shorts blue');
    ok(await q.evaluate(() => [...document.querySelectorAll('.spark path.sl')].length > 0 && getComputedStyle(document.querySelector('.spark path.sl')).stroke === 'rgb(255, 138, 61)' && getComputedStyle(document.querySelector('.spark path.ss')).stroke === 'rgb(91, 157, 255)'), 'V9.4 forced-orders spark: longs line orange, shorts line blue');
    ok(await q.evaluate(() => { const i = document.querySelector('.lbar.up i'), j = document.querySelector('.lbar.down i'); return !i || (getComputedStyle(i).backgroundColor === 'rgb(91, 157, 255)' && getComputedStyle(j).backgroundColor === 'rgb(255, 138, 61)'); }), 'V9.4 forced orders by level: shorts above blue, longs below orange');
    const fbm = await q.$eval('.fb9', e => [[...e.querySelectorAll('.fbt i')].map(i => [i.className, i.title]), e.querySelector('.fbn').textContent]);
    const sU = v => (v > 0 ? '+' : '') + (v < 0 ? '−' : '') + (() => { const a = Math.abs(v); return a >= 1e9 ? '$' + (a / 1e9).toFixed(2) + 'B' : a >= 1e6 ? '$' + (a / 1e6).toFixed(1) + 'M' : a >= 1e3 ? '$' + Math.round(a / 1e3) + 'k' : '$' + Math.round(a); })();
    const BW = MK.BN_WHALE_NET.value, BR = MK.BN_RETAIL_NET.value, BE = MK.BN_FLOW_EDGE.value, BN = MK.NET_TAKER.value;
    ok(fbm[0].length === 3 && fbm[0][0][1] === 'Large fills: ' + sU(BW) && fbm[0][1][1] === 'Small fills: ' + sU(BR) && fbm[0][2][1] === 'Last minutes, not split: ' + sU(BE) && fbm[1] === "= Takers' net " + sU(BN), 'V9.4 Binance waterfall: large, small, last minutes = the file, ends at NET_TAKER ' + sU(BN) + ': ' + JSON.stringify(fbm));
    ok(fbm[0].every((x, i) => x[0] === ([BW, BR, BE][i] >= 0 ? 'up' : 'down')), 'V9.4 Binance waterfall: buying green, selling red');
    ok(await q.evaluate(() => { const t = document.querySelector('.fbt'), r = t.getBoundingClientRect(), n = t.querySelector('b.n').getBoundingClientRect(), I = [...t.querySelectorAll('i')], last = I[2].getBoundingClientRect(), fb = I[2].className === 'down' ? last.left : last.right; return Math.abs((n.left + 1.5) - fb) < 2.5; }), 'V9.4 Binance waterfall: the net mark sits where the last step ends (the three add up)');
    await q.goto(BASE + '/static/intel_v9.html#coin=ZEC'); await q.waitForSelector('.coinhead');
    const ss = await q.$$eval('.sbox.s9', e => e.map(x => [x.querySelector('em').title, x.parentNode.querySelector('.sl span').textContent]));
    ok(ss.length === 4 && ['Asia', 'Europe', 'US', 'Late US'].every((k, i) => ss[i][0] === 'median coin ' + pt(MK.SESSIONS[k]) && ss[i][1].endsWith('median ' + pt(MK.SESSIONS[k]))), 'V9.4 ZEC sessions: the median coin as the outlined bar behind each session = market.SESSIONS: ' + JSON.stringify(ss));
    const zf = await q.$eval('.fb9 .fbn', e => e.textContent); ok(zf === "= Takers' net " + sU(D.coins.ZEC.derived.NET_TAKER), 'V9.4 ZEC Binance waterfall ends at its NET_TAKER: ' + zf);
    const m390 = await b.newPage({ viewport: { width: 390, height: 900 } }); await m390.goto(BASE + '/static/intel_v9.html#coin=PEPE'); await m390.waitForSelector('#c9 canvas', { timeout: 15000 });
    ok(await m390.evaluate(() => document.documentElement.scrollWidth <= 392 && document.getElementById('c9').getBoundingClientRect().right <= 391), 'V9.1 390 px: the PEPE chart fits, no horizontal scroll');
    await m390.close(); await q.close(); }
  // the frame inside the UI2 tab
  await p.goto(BASE + '/dashboard/#coin=ZEC'); await p.waitForSelector('#intel-v4');
  let f = null; for (let i = 0; i < 100 && !f; i++) { f = p.frame({ url: /intel_v9\.html/ }); if (!f) await p.waitForTimeout(100); } await f.waitForSelector('.coinhead', { timeout: 30000 }); ok((await f.evaluate(() => document.body.innerText)).includes('$1,309.68'), 'UI2 tab frame opens #coin=ZEC');
  // 390
  const s = await open(390, '#market'); ok(await s.evaluate(() => document.documentElement.scrollWidth <= 392), 'market 390: no horizontal scroll');
  ok(await s.evaluate(() => document.querySelector('.secbar').getBoundingClientRect().right <= 392), 'V7 390: the section bar fits (scrolls inside itself)');
  if (OUT) await s.screenshot({ path: path.join(OUT, 'v8_market_390.png'), fullPage: true });
  await s.goto(BASE + '/static/intel_v9.html#coin=ZEC'); await s.waitForSelector('.coinhead'); ok(await s.evaluate(() => document.documentElement.scrollWidth <= 392), 'ZEC 390: no horizontal scroll');
  ok(errs.length === 0, 'no console or page errors: ' + JSON.stringify(errs.slice(0, 3)));
  ok(outside.length === 0, 'no requests outside UI2: ' + JSON.stringify(outside.slice(0, 3)));
  if (process.argv[5]) {                                              // the Hyperliquid example (23 Oct, intel_days_v3_hltest)
    const h = await b.newPage({ viewport: { width: 1440, height: 1000 } }); await h.goto(process.argv[5] + '/static/intel_v9.html#coin=BTC'); await h.waitForSelector('.coinhead');
    const ht = await h.evaluate(() => document.body.innerText); ok(/Crowd \(accounts\)\s*72% long/.test(ht), '12b HL 23 Oct BTC: crowd 72% long');
    ok(!/\bNaN\b|undefined/.test(ht), 'HL page: no NaN/undefined');
  }
  await b.close();
  if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(x => console.log('  ' + x)); process.exit(1); }
  console.log('PASS ' + n + '/' + n);
})();
