/* check_intel_v8_v1.js -- UI, 28 Oct 2026: THE PAGE VS THE FILE for the V8 daily report (QUANT brief PROMPT_UI_INTEL_V8_REPORT.md 2b5a312f, interface 5i; = the V7.3 checks: V5 + 5f + 5g + 5h + the report layout, 27 Oct c9a46d74) (INTEL_UI_DATA_INTERFACE_V1 section 12 on 27 Oct,
   plus 3 coins cell by cell, words, glyphs, width). Playwright, against a running UI2 (spare port).
   USE: node check_intel_v8_v1.js <base url> <INTEL_20261027.json> [<out dir for shots>] [<HL base url serving intel_days_v3_hltest>]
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
    await p.goto(BASE + '/static/intel_v8.html' + (hash || '')); await p.waitForSelector('.keys', { timeout: 30000 });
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
  ok(!!strip[0] && strip[0][0].includes('FOMC statement') && strip[0][1] === 'risk', '5g market 27 Oct: FOMC statement chip links to Into the next day (Next merged, V7.2)');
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
    ok(hl[0] === 'Median coin +0.7%, 65% of coins up; BTC +0.9% to $80,868.', 'V8 first headline matches the brief');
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
    const bad = ['trust ', '_proxy', "QUANT's list", 'Did our system see it', 'Our alarms', /now/, /today/, /Today/];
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
  await p.goto(BASE + '/static/intel_v8.html#coin=ZEC'); await p.waitForSelector('.coinhead'); t = await txt(p);
  ['$1,309.68', '+6.2%', '+5.3%', 'New longs', '+7.5%', '$617.2M', '0.2% a year', '11% a year', 'Below base', '0.9× usual', 'Zcash co-founder proposes ending grants subsidy'].forEach(s => ok(t.includes(s), 'ZEC shows ' + s));
  ok(await p.$$eval('.keys .spark', e => e.length) === 4, 'ZEC: 4 tiles with a 14-day line');
  ok(t.includes('Takers bought $57.3M more than they sold'), '12b ZEC takers bought $57.3M');
  ok(/\+5%\s*\$260\.7M\s*42% of OI/.test(t), '12b ZEC +5% $260.7M 42% of OI');
  if (OUT) await p.screenshot({ path: path.join(OUT, 'v8_coin_ZEC_1440.png'), fullPage: true });
  ok(!/\bNaN\b|undefined|\bnull\b|NEW_LONGS|BELOW_BASE|NO_VALUE/.test(t), 'ZEC: no NaN/undefined/null/raw code');
  // BTC
  await p.goto(BASE + '/static/intel_v8.html#coin=BTC'); await p.waitForSelector('.coinhead'); t = await txt(p);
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
  { const pb = await p.evaluate(() => document.getElementById('page').innerText); const bb = ["QUANT's list", 'trust ', '_proxy', 'Our alarms', 'Did our system see it'];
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
  await p.goto(BASE + '/static/intel_v8.html#coin=HYPE'); await p.waitForSelector('.coinhead'); ok((await txt(p)).includes('HYPE'), 'HYPE page');
  // PEPE + unknown
  await p.goto(BASE + '/static/intel_v8.html#coin=PEPE'); await p.waitForSelector('.coinhead'); t = await txt(p); ok(t.includes('PEPE'), 'PEPE page');
  await p.goto(BASE + '/static/intel_v8.html#coin=NOPE'); await p.waitForSelector('.keys'); t = await txt(p); ok(t.includes("NOPE is not in this day's file"), 'unknown coin says so and shows the market');
  // 3 coins cell by cell (RET, VS_BTC, price) from the file
  const names = Object.keys(D.coins).sort(); const pick = [names[3], names[Math.floor(names.length / 2)], names[names.length - 2]];
  for (const c of pick) {
    await p.goto(BASE + '/static/intel_v8.html#coin=' + c); await p.waitForSelector('.coinhead'); t = await txt(p);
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
  // the frame inside the UI2 tab
  await p.goto(BASE + '/dashboard/#coin=ZEC'); await p.waitForSelector('#intel-v4');
  const f = p.frame({ url: /intel_v8\.html/ }); await f.waitForSelector('.coinhead', { timeout: 30000 }); ok((await f.evaluate(() => document.body.innerText)).includes('$1,309.68'), 'UI2 tab frame opens #coin=ZEC');
  // 390
  const s = await open(390, '#market'); ok(await s.evaluate(() => document.documentElement.scrollWidth <= 392), 'market 390: no horizontal scroll');
  ok(await s.evaluate(() => document.querySelector('.secbar').getBoundingClientRect().right <= 392), 'V7 390: the section bar fits (scrolls inside itself)');
  if (OUT) await s.screenshot({ path: path.join(OUT, 'v8_market_390.png'), fullPage: true });
  await s.goto(BASE + '/static/intel_v8.html#coin=ZEC'); await s.waitForSelector('.coinhead'); ok(await s.evaluate(() => document.documentElement.scrollWidth <= 392), 'ZEC 390: no horizontal scroll');
  ok(errs.length === 0, 'no console or page errors: ' + JSON.stringify(errs.slice(0, 3)));
  ok(outside.length === 0, 'no requests outside UI2: ' + JSON.stringify(outside.slice(0, 3)));
  if (process.argv[5]) {                                              // the Hyperliquid example (23 Oct, intel_days_v3_hltest)
    const h = await b.newPage({ viewport: { width: 1440, height: 1000 } }); await h.goto(process.argv[5] + '/static/intel_v8.html#coin=BTC'); await h.waitForSelector('.coinhead');
    const ht = await h.evaluate(() => document.body.innerText); ok(/Crowd \(accounts\)\s*72% long/.test(ht), '12b HL 23 Oct BTC: crowd 72% long');
    ok(!/\bNaN\b|undefined/.test(ht), 'HL page: no NaN/undefined');
  }
  await b.close();
  if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(x => console.log('  ' + x)); process.exit(1); }
  console.log('PASS ' + n + '/' + n);
})();
