/* check_intel_v7_v1.js -- UI, 28 Oct 2026: THE PAGE VS THE FILE for the V6 dashboard (= the V5 checks + interface 5f, context of the day, on 27 Oct f848507d) (INTEL_UI_DATA_INTERFACE_V1 section 12 on 27 Oct,
   plus 3 coins cell by cell, words, glyphs, width). Playwright, against a running UI2 (spare port).
   USE: node check_intel_v7_v1.js <base url> <INTEL_20261027.json> [<out dir for shots>] [<HL base url serving intel_days_v3_hltest>]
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
    await p.goto(BASE + '/static/intel_v7.html' + (hash || '')); await p.waitForSelector('.keys', { timeout: 30000 });
    return p;
  }
  const txt = p => p.evaluate(() => document.body.innerText);
  const G = ['g-brief', 'g-move', 'g-positioning', 'g-flows', 'g-why', 'g-risk', 'g-coins'];
  const grpOf = (pg, title) => pg.evaluate(t => { const h = [...document.querySelectorAll('.grp h3')].find(x => x.textContent.replace(/ est\.$/, '') === t); const g = h && h.closest('.grp'); return g ? g.id : null; }, title);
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
  ok(t.includes('sha16 ' + SHA), 'footer names the file sha16 ' + SHA);
  // 12b market
  ok(t.includes('Takers sold $85.5M more than they bought'), '12b market: takers sold $85.5M more than they bought');
  ok(/−5%\s*\$5\.11B/.test(t) && /\+5%\s*\$4\.72B/.test(t), '12b market ladder: -5% $5.11B, +5% $4.72B');
  ok(t.includes('−5.8 bp'), '12b market premium median −5.8 bp');
  const atr = await p.evaluate(() => { const s = [...document.querySelectorAll('section')].find(x => [...x.querySelectorAll('h3')].some(h => h.textContent === 'Most at risk at the close')); return s ? [...s.querySelectorAll('.lists.two-col > div')].slice(0, 2).map(x => (x.querySelector('.chip .c') || {}).textContent) : []; });
  ok(atr[0] === 'HBAR' && atr[1] === 'BCH', '12b most at risk: down first HBAR, up first BCH, got ' + atr);
  ok(!t.includes('Unavailable for this day') && (D.optional_missing || []).length === 0, '5h Hyperliquid 27 Oct FILLED (optional_missing empty): no Unavailable');
  { const w = await sec(p, 'Hyperliquid: who was positioned how?');
  ok(/Whales most long\s*ETC\s*whales 53% long · crowd 26%/.test(w) && /INJ\s*whales 43% long · crowd 78%/.test(w) && /BTC\s*whales \+\$66\.0M/.test(w) && /ASTER\s*82% of accounts long/.test(w), 'V7.3 HL market lists show the value they are ranked by (crowd %, top 100 long % = the ranking key, whales $)');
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
  w = await sec(p, 'Who paid funding?'); ok(w.includes('Longs paid shorts about $4.2M in funding'), '5f market funding paid $4.2M');
  w = await sec(p, 'Worst minute'); ok(w.includes('$11.4M forced out in one minute at 15:22 UTC') && /ETH[\s\S]*BTC[\s\S]*ZEC/.test(w), '5f market worst minute 15:22 UTC $11.4M ETH, BTC, ZEC');
  w = await sec(p, 'Whales or retail on Binance?'); ok(/Whales\s*net bought \$44\.4M/.test(w) && /Retail\s*net sold \$123\.9M/.test(w), '5f market whales +$44.4M, retail −$123.9M');
  const sects = await p.$$eval('.sect .sd .sn', e => e.map(x => x.textContent)); ok(sects.join('|') === D.market.SECTORS.map(x => x.sector).join('|'), '5f sectors in file order (best first), got ' + sects.slice(0, 3));
  ok(sects[0] === 'Privacy' && sects[sects.length - 1] === 'DeFi', '5f sectors Privacy best, DeFi worst');
  w = await sec(p, 'Sectors'); ok(w.includes('+2.8%') && w.includes('−0.8%'), '5f sectors Privacy +2.8%, DeFi −0.8%');
  await p.click('.sect .sd summary'); ok(await p.$eval('.sect .sd', d => d.open && [...d.querySelectorAll('.chip .c')].map(x => x.textContent).join(',')) === D.market.SECTORS[0].coins.join(','), '5f click a sector shows its coins');
  // V7 layout (UX_RESEARCH_TRADER_INFO_V1 a159c0f7 section 4), market
  ok((await p.$$eval('.grp', e => e.map(x => x.id))).join() === G.join(), 'V7.2 market: the 7 sections in order (Why before Into the next day)');
  ok((await p.$$eval('.secbar button', e => e.map(x => x.textContent))).join('|') === '1Brief|2Move|3Positioning|4Flows|5Why|6Into the next day|7Coins', 'V7 market: section bar names in order');
  ok((await p.$$('[data-unplaced]')).length === 0, 'V7 market: every panel placed in a section');
  for (const [t, g] of [['Was the move big?', 'g-brief'], ['When did it move, and when did it break?', 'g-move'], ['Sectors', 'g-move'], ['Where did it happen?', 'g-move'], ['Who paid funding?', 'g-positioning'], ['Futures vs spot', 'g-positioning'], ['Whales or retail on Binance?', 'g-positioning'], ['Hyperliquid: who was positioned how?', 'g-positioning'], ['Who was aggressive?', 'g-flows'], ['Where were the forced orders?', 'g-risk'], ['Why did it move?', 'g-why'], ['What was scheduled after the day?', 'g-risk'], ['Which coins stood out?', 'g-coins'], ['All coins', 'g-coins']])
    ok((await grpOf(p, t)) === g, 'V7 market: ' + t + ' in ' + g);
  ok(await p.evaluate(() => { const h = [...document.querySelectorAll('h3')].find(x => /^Where were the forced orders\?/.test(x.textContent)); return !!(h && h.querySelector('.est')); }), 'V7 market: forced orders marked est.');
  ok(await p.evaluate(() => [...document.querySelectorAll('details.more > summary')].map(x => x.textContent).join('|')) === 'Show: Which coins moved when?|Show: All coins', 'V7 market: heatmap and all-coins table collapsed');
  ok(await p.evaluate(() => [...document.querySelectorAll('details.more')].every(d => !d.open)), 'V7 market: collapsed by default');
  const strip = await p.$$eval('.unus .uchip', e => e.map(x => [x.textContent, x.dataset.go]));
  const MU = D.market.UNUSUAL_TODAY;
  ok(Array.isArray(MU) && strip.length === Math.min(5, MU.length) && strip.every((x, i) => x[0] === '◆ ' + MU[i].text && x[1] === ({ next: 'risk' }[MU[i].section] || MU[i].section)), 'V7 market strip = market.UNUSUAL_TODAY text and section in file order (5g), got ' + JSON.stringify(strip));
  ok(!!strip[0] && strip[0][0].includes('FOMC statement') && strip[0][1] === 'risk', '5g market 27 Oct: FOMC statement chip links to Into the next day (Next merged, V7.2)');
  ok(await p.evaluate(() => { const b = document.getElementById('g-brief'); const u = b.querySelector('.unus'), k = b.querySelector('.keys'); return !!(u && k && (k.compareDocumentPosition(u) & 2)); }), 'V7 market: unusual strip in the Brief, above the tiles');
  await p.click('.secbar button[data-go="risk"]'); await p.waitForTimeout(150);
  ok(await p.evaluate(() => { const r = document.getElementById('g-risk').getBoundingClientRect().top; return r >= 0 && r < 140; }), 'V7 market: the bar scrolls to Risk ahead');
  ok(await p.evaluate(() => location.hash) === '#market', 'V7 market: the bar keeps the address (#market)');
  ok(await p.evaluate(() => Math.abs(document.querySelector('.secbar').getBoundingClientRect().top) < 2), 'V7 market: the bar stays at the top when scrolled (sticky)');
  await p.waitForTimeout(250); ok(await p.evaluate(() => (document.querySelector('.secbar button.on') || {}).textContent) === '6Into the next day', 'V7 market: the bar marks the current section');
  await p.click('details.more > summary'); ok(await p.evaluate(() => document.querySelector('details.more').open && document.querySelectorAll('#mheat .hrow').length > 0), 'V7 market: opening the heatmap shows it');
 // V7.2 daily report
  t = await txt(p);
  ok(/Daily report: Tue 27 Oct 2026, 00:00-24:00 UTC, built \d{1,2} \w{3} \d{4} \d{2}:\d{2} UTC/.test(t), 'V7.2 header: Daily report: <D> 00:00-24:00 UTC, built <time>');
  ok(t.includes('Unusual on Tue 27 Oct 2026'), 'V7.2 strip reads Unusual on <D>');
  ok(t.includes('price at Tue 27 Oct 2026 24:00 UTC') && t.includes('median coin, at Tue 27 Oct 2026 24:00 UTC.'), 'V7.2 close values labelled at <D> 24:00 UTC');
  ok(t.includes('As of Tue 27 Oct 2026 24:00 UTC: key levels, forced orders, what was scheduled'), 'V7.2 Into the next day says as of <D> close');
  const OLD = ['price now', 'What can hit me next', 'Is this move big', 'Is leverage building', 'Before I trade it', 'Unusual today', 'None today', 'trades today', 'Today vs', 'Who is driving', 'How broad is', 'Where are the majors', 'Who is in,', 'how thick is', 'Risk ahead', 'What happened today'];
  const page = await p.evaluate(() => { const f = document.getElementById('foot'); return document.getElementById('page').innerText; });
  ok(OLD.every(w => !page.includes(w)), 'V7.2 market: no present-tense / live wording left in the page (footer lines are the file\'s): ' + OLD.filter(w => page.includes(w)));
  await p.evaluate(() => window.scrollTo(0, 0)); await p.click('#pick'); await p.waitForTimeout(200);
  ok(await p.evaluate(() => { const d = document.getElementById('dd'), bb = d.getBoundingClientRect(); if (bb.height < 60) return false;
    return [12, 40, 80].every(y => { const e = document.elementFromPoint(bb.left + 20, bb.top + y); return !!(e && d.contains(e)); }); }), 'V7.1 : the coin list opens above the section bar, nothing covers it');
  await p.keyboard.press('Escape'); await p.click('body', { position: { x: 5, y: 400 } });
  if (OUT) await p.screenshot({ path: path.join(OUT, 'v7_market_1440.png'), fullPage: true });
  ok(!/\bNaN\b|undefined|\bnull\b|NEW_LONGS|SHORT_COVERING|NEW_SHORTS|LONG_UNWIND|NO_CLEAR_DRIVER|BELOW_BASE|LONGS_PAY_MORE|NO_VALUE|UNAVAILABLE_PART_MISSING/.test(t), 'market: no NaN/undefined/null/raw code');
  // ZEC
  await p.goto(BASE + '/static/intel_v7.html#coin=ZEC'); await p.waitForSelector('.coinhead'); t = await txt(p);
  ['$1,309.68', '+6.2%', '+5.3%', 'New longs', '+7.5%', '$617.2M', '0.2% a year', '11% a year', 'Below base', '0.9× usual', 'Zcash co-founder proposes ending grants subsidy'].forEach(s => ok(t.includes(s), 'ZEC shows ' + s));
  ok(await p.$$eval('.keys .spark', e => e.length) === 4, 'ZEC: 4 tiles with a 14-day line');
  ok(t.includes('Takers bought $57.3M more than they sold'), '12b ZEC takers bought $57.3M');
  ok(/\+5%\s*\$260\.7M\s*42% of OI/.test(t), '12b ZEC +5% $260.7M 42% of OI');
  if (OUT) await p.screenshot({ path: path.join(OUT, 'v7_coin_ZEC_1440.png'), fullPage: true });
  ok(!/\bNaN\b|undefined|\bnull\b|NEW_LONGS|BELOW_BASE|NO_VALUE/.test(t), 'ZEC: no NaN/undefined/null/raw code');
  // BTC
  await p.goto(BASE + '/static/intel_v7.html#coin=BTC'); await p.waitForSelector('.coinhead'); t = await txt(p);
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
  w = await sec(p, 'Who paid funding?'); ok(w.includes('Longs paid shorts about $2.1M in funding'), '5f BTC longs paid about $2.1M');
  w = await sec(p, 'Worst minute'); ok(w.includes('$2.7M of shorts in one minute at 21:32 UTC'), '5f BTC worst minute $2.7M of shorts at 21:32 UTC');
  w = await sec(p, 'Whales or retail on Binance?'); ok(/Whales\s*net sold \$30\.3M/.test(w) && /Retail\s*net sold \$112\.9M/.test(w), '5f BTC whales −$30.3M, retail −$112.9M');
  ok(!w.includes('Coming'), '5f BTC whale panel filled');
  // V7 layout, BTC
  ok((await p.$$eval('.grp', e => e.map(x => x.id))).join() === G.join(), 'V7.2 BTC: the same 7 sections in order');
  ok((await p.$$eval('.secbar button', e => e.map(x => x.textContent))).pop() === '7Peers', 'V7 BTC: section 7 is Peers');
  ok((await p.$$('[data-unplaced]')).length === 0, 'V7 BTC: every panel placed');
  for (const [t, g] of [['Key levels', 'g-risk'], ['Cost and crowding at the close', 'g-risk'], ['Futures vs spot, funding and the book', 'g-positioning'], ['Why did BTC move?', 'g-why'], ['What was scheduled after the day?', 'g-risk'], ['Peers', 'g-coins'], ['Forced orders through the day', 'g-risk']])
    ok((await grpOf(p, t)) === g, 'V7 BTC: ' + t + ' in ' + g);
  { const pg = await p.evaluate(() => document.getElementById('page').innerText);
    ok(['price now', 'Before I trade it', 'Is funding stretched', 'Is the book thin', 'What is unusual for it', 'Who is driving it', 'Is it the coin', "Today's", 'at the day end', 'trades today', 'next 7 days', 'Unusual today'].every(w => !pg.includes(w)) && pg.includes('BTC at Tue 27 Oct 2026 24:00 UTC.') && pg.includes('to buy $10,000 at Tue 27 Oct 2026 24:00 UTC'), 'V7.2 BTC: report wording, close values at <D> 24:00 UTC'); }
  w = await sec(p, 'Hyperliquid: who was positioned how?');
  ok(/Accounts long \/ short\s*29,143 \/ 13,301/.test(w) && w.includes('$1.76B') && /Whales \(over \$1M\)\s*▲ \+\$66\.0M/.test(w) && /Whales \(top 100\)\s*44% long/.test(w), '5h HL BTC 27 Oct: 29,143 vs 13,301 accounts, OI $1.76B, whales +$66.0M, top 100 44% long');
  w = await sec(p, 'Peers'); ok(w.includes('Majors') && /BTC \(this coin\)/.test(w) && w.includes('ETH'), 'V7 BTC peers: Majors, BTC (this coin), ETH');
  const bs = await p.$$eval('.unus .uchip', e => e.map(x => [x.textContent, x.dataset.go]));
  const BU = D.coins.BTC.derived.UNUSUAL_TODAY;
  ok(bs.length === Math.min(5, BU.length) && bs.every((x, i) => x[0] === '◆ ' + BU[i].text && x[1] === ({ next: 'risk' }[BU[i].section] || BU[i].section)), 'V7 BTC strip = derived.UNUSUAL_TODAY in file order, got ' + JSON.stringify(bs));
  ok(bs.length === 3 && bs[0][0].includes('futures vs spot') && bs[1][0].includes('35% of OI') && bs[2][0].includes("above yesterday's high"), '5g BTC 27 Oct: futures vs spot, 35% of OI within 5% below (est.), above yesterday high');
  await p.click('.unus .uchip[data-go="risk"]'); await p.waitForTimeout(150);
  ok(await p.evaluate(() => { const r = document.getElementById('g-risk').getBoundingClientRect().top; return r >= 0 && r < 140 && /coin=BTC/.test(location.hash); }), 'V7 BTC: a strip chip scrolls to its section, the address stays #coin=BTC');
  await p.goto(BASE + '/static/intel_v7.html#coin=HYPE'); await p.waitForSelector('.coinhead'); ok((await txt(p)).includes('HYPE'), 'HYPE page');
  // PEPE + unknown
  await p.goto(BASE + '/static/intel_v7.html#coin=PEPE'); await p.waitForSelector('.coinhead'); t = await txt(p); ok(t.includes('PEPE'), 'PEPE page');
  await p.goto(BASE + '/static/intel_v7.html#coin=NOPE'); await p.waitForSelector('.keys'); t = await txt(p); ok(t.includes("NOPE is not in this day's file"), 'unknown coin says so and shows the market');
  // 3 coins cell by cell (RET, VS_BTC, price) from the file
  const names = Object.keys(D.coins).sort(); const pick = [names[3], names[Math.floor(names.length / 2)], names[names.length - 2]];
  for (const c of pick) {
    await p.goto(BASE + '/static/intel_v7.html#coin=' + c); await p.waitForSelector('.coinhead'); t = await txt(p);
    const r = D.coins[c].RET.value, vb = D.coins[c].derived.VS_BTC, act = D.coins[c].derived.ACTIVITY;
    ok(r == null ? true : t.includes(pct(r, true)), c + ' RET ' + (r == null ? 'null' : pct(r, true)));
    ok(vb == null ? true : t.includes(pct(vb, true) + ' vs BTC'), c + ' VS_BTC ' + (vb == null ? 'null' : pct(vb, true)));
    ok(act == null ? t.includes('No data') : t.includes(act.toFixed(1) + '× usual'), c + ' activity');
    const dv = D.coins[c].derived, PW = { ABOVE_YESTERDAYS_HIGH: "Broke above yesterday's high", BELOW_YESTERDAYS_LOW: "Broke below yesterday's low", INSIDE_YESTERDAYS_RANGE: "Stayed inside yesterday's range" };
    ok(dv.PRIOR_DAY == null ? true : t.includes(PW[dv.PRIOR_DAY]), c + ' 5f prior day ' + dv.PRIOR_DAY);
    ok(dv.MOVE_VS_USUAL == null ? true : t.includes(dv.MOVE_VS_USUAL.toFixed(1) + '× usual'), c + ' 5f move vs usual');
    ok(dv.SECTOR == null ? true : t.includes('Sector: ' + dv.SECTOR), c + ' 5f sector ' + dv.SECTOR);
    ok((await p.$$('.unus .uchip')).length === (Array.isArray(dv.UNUSUAL_TODAY) ? Math.min(5, dv.UNUSUAL_TODAY.length) : -1) && (dv.UNUSUAL_TODAY.length ? true : t.includes('Nothing unusual vs its usual days')), c + ' V7 strip chips = derived.UNUSUAL_TODAY (max 5; empty says so)');
    ok((await p.$$('[data-unplaced]')).length === 0 && (await p.$$('.grp')).length === 7, c + ' V7.2 7 sections, every panel placed');
  }
  // the frame inside the UI2 tab
  await p.goto(BASE + '/dashboard/#coin=ZEC'); await p.waitForSelector('#intel-v4');
  const f = p.frame({ url: /intel_v7\.html/ }); await f.waitForSelector('.coinhead', { timeout: 30000 }); ok((await f.evaluate(() => document.body.innerText)).includes('$1,309.68'), 'UI2 tab frame opens #coin=ZEC');
  // 390
  const s = await open(390, '#market'); ok(await s.evaluate(() => document.documentElement.scrollWidth <= 392), 'market 390: no horizontal scroll');
  ok(await s.evaluate(() => document.querySelector('.secbar').getBoundingClientRect().right <= 392), 'V7 390: the section bar fits (scrolls inside itself)');
  if (OUT) await s.screenshot({ path: path.join(OUT, 'v7_market_390.png'), fullPage: true });
  await s.goto(BASE + '/static/intel_v7.html#coin=ZEC'); await s.waitForSelector('.coinhead'); ok(await s.evaluate(() => document.documentElement.scrollWidth <= 392), 'ZEC 390: no horizontal scroll');
  ok(errs.length === 0, 'no console or page errors: ' + JSON.stringify(errs.slice(0, 3)));
  ok(outside.length === 0, 'no requests outside UI2: ' + JSON.stringify(outside.slice(0, 3)));
  if (process.argv[5]) {                                              // the Hyperliquid example (23 Oct, intel_days_v3_hltest)
    const h = await b.newPage({ viewport: { width: 1440, height: 1000 } }); await h.goto(process.argv[5] + '/static/intel_v7.html#coin=BTC'); await h.waitForSelector('.coinhead');
    const ht = await h.evaluate(() => document.body.innerText); ok(/Crowd \(accounts\)\s*72% long/.test(ht), '12b HL 23 Oct BTC: crowd 72% long');
    ok(!/\bNaN\b|undefined/.test(ht), 'HL page: no NaN/undefined');
  }
  await b.close();
  if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(x => console.log('  ' + x)); process.exit(1); }
  console.log('PASS ' + n + '/' + n);
})();
