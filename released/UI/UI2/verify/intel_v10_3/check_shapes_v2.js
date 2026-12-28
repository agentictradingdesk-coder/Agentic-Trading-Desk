/* check_shapes_v2.js (UI2 V2.31, UI seat, 1 Nov 2026: v1 + S9, the quadrant glyph inked by a fixed class, LIVE4 UI-162937 item A; v1 in
   verify/archive. V1: UI seat, 31 Oct 2026; UI2 V2.29, refactor R5 finished; LIVE4 review UI-142041 must-fix 1): THE KIT'S SHAPES ON THE
   MARKET PAGE AGAINST THE DAY FILE. Playwright against a server answering /api/dashboard/ with the day file given (the cloud harness).
   USE: node check_shapes_v2.js <base url> <INTEL json served> [<file name>, default intel_v10.html]   Prints PASS n/n; exit 1 on a failure.
   S1 no page error, no refused shape; every shape of the page is the kit's (it carries the kit's data-kind)
   S2 every drawn ink is the kit's (money, bleed, mark, faint, soft at some strength, or none): no green, no red, no page colour
   S3 the hour heat map (Move): a row a coin, best day first; BTC's 24 cells shaded by the file's PATH: side by sign, strength
      0.1 + 0.9 * sqrt(|v| / the largest |v| of the grid); the hover says the file's value (the browser keeps an ink's strength in 1/255 steps: within 0.005)
   S4 the tile map: a tile per coin with open interest; BTC to ETH area = their open interest; shade by the day's move (0.4 + 0.6 * sqrt)
   S5 the buckets: a column per bucket, height n / largest n (at least 3%)   S6 the account sizes: side by sign, width |v| / largest * 50%
   S7 who drove the move: a part per quadrant with coins, as wide as its count, in the file's order
   S8 BTC: the crowd bars = the file's shares; the book marker at (imbalance + 1) / 2; where it closed = RANGE_POS; the sessions'
      columns |v| / largest of coin and median (whole percents, at least 2%); the flow steps from the file's large, small, edge nets
   S9 every quadrant glyph is inked by its fixed class (qg-<quadrant>, no style set from a value) in the page's ink of V2.30 (up, up2,
      down, down2, mute), and the glyph is on the page (market: the leaders' column; BTC: Who drove it) */
const { chromium } = require('playwright'); const fs = require('fs');
const BASE = process.argv[2], D = JSON.parse(fs.readFileSync(process.argv[3], 'utf8')), FILE = process.argv[4] || 'intel_v10.html';
let n = 0; const bad = []; function ok(c, w) { n++; if (!c) bad.push(w); }
const near = (a, b, e) => Math.abs(a - b) <= (e || 0.06);
const val = (x) => (x && typeof x === 'object' && 'value' in x) ? x.value : x;
const M = D.market, C = D.coins, names = Object.keys(C);
const ret = (c) => val(C[c].RET);
(async () => {
  const b = await chromium.launch();
  async function open(hash) { const p = await b.newPage({ viewport: { width: 1440, height: 1000 } }); const errs = [];
    p.on('pageerror', e => errs.push(String(e))); await p.goto(`${BASE}/static/${FILE}${hash}`); await p.waitForTimeout(3000); return [p, errs]; }
  const INK = await (async () => { const [p] = await open(''); const P = await p.evaluate(() => U2C.palette()); await p.close(); return P; })();
  const trip = (h) => [0, 2, 4].map(i => parseInt(h.slice(1).substr(i, 2), 16)).join(', ');
  const KIT = ['money', 'bleed', 'mark', 'faint', 'soft', 'ink', 'dim'].map(k => trip(INK[k]));
  const side = (bg) => bg.indexOf(trip(INK.money)) >= 0 ? 'money' : bg.indexOf(trip(INK.bleed)) >= 0 ? 'bleed' : bg.indexOf(trip(INK.faint)) >= 0 ? 'faint' : bg;
  const alpha = (bg) => { const m = /rgba\([^)]*,\s*([\d.]+)\)/.exec(bg); return m ? Number(m[1]) : 1; };
  for (const hash of ['', '#coin=BTC']) {
    const [p, errs] = await open(hash);
    const r = await p.evaluate(() => {
      const SH = ['.heat', '.g14', '.tm8', '.bk8', '.co8 .cb', '.sess', '.fbt', '.stack', '.cbar', '.gtrack', '.range .track', '.bar.up-track'];
      const notKit = SH.flatMap(s => [...document.querySelectorAll(s)].filter(e => !e.hasAttribute('data-kind')).map(() => s));
      const DR = '.hc,.gc,.tm,.sbox i,.sbox em,.bb i,.cb i,.fbt i,.cbar i,.cbar,.stack i,.gtrack,.range .track,.bar.up-track,.bar.up-track i';
      const inks = [...document.querySelectorAll(DR)].flatMap(e => { const s = getComputedStyle(e); return [s.backgroundColor, s.backgroundImage, e.tagName === 'EM' ? s.borderTopColor : ''].filter(Boolean); });
      return { notKit, inks, refused: document.querySelectorAll('[data-kind=refused]').length };
    });
    ok(!errs.length && !r.refused, `S1 ${hash || 'market'}: errors ${errs.slice(0, 2)} refused ${r.refused}`);
    ok(!r.notKit.length, `S1 ${hash || 'market'}: shapes not from the kit: ${r.notKit.slice(0, 5)}`);
    const off = r.inks.filter(x => x !== 'none' && x !== 'rgba(0, 0, 0, 0)' && !KIT.some(k => x.indexOf(k) >= 0) && !/^linear-gradient\(90deg, rgba\(0, 0, 0, 0\)/.test(x)
      && !(x.startsWith('linear-gradient') && x.match(/rgba?\([^)]*\)/g).every(c => c === 'rgba(0, 0, 0, 0)' || KIT.some(k => c.indexOf(k) >= 0))));
    ok(!off.length && r.inks.length > (hash ? 5 : 20), `S2 ${hash || 'market'}: inks not the kit's: ${[...new Set(off)].slice(0, 6)} (${r.inks.length} inks)`);
    if (!hash) {
      const h = await p.evaluate(() => [...document.querySelectorAll('#mheat .hrow')].map(a => ({ c: a.querySelector('.hl').textContent, cells: [...a.querySelectorAll('.hc')].map(i => [i.style.background, i.title]) })));
      const order = names.slice().sort((a, b) => (ret(b) == null ? -1e9 : ret(b)) - (ret(a) == null ? -1e9 : ret(a)));
      ok(h.length === names.length && h.map(x => x.c).join() === order.join(), `S3 rows: ${h.length} ${h.slice(0, 3).map(x => x.c)}`);
      let mx = 0; names.forEach(c => (C[c].derived.PATH || []).forEach(v => { if (typeof v === 'number' && Math.abs(v) > mx) mx = Math.abs(v); }));
      const bt = h.find(x => x.c === 'BTC'), P = C.BTC.derived.PATH;
      ok(bt && bt.cells.length === 24 && bt.cells.every((x, k) => typeof P[k] !== 'number' ? x[0] === 'transparent' :
        side(x[0]) === (P[k] >= 0 ? 'money' : 'bleed') && near(alpha(x[0]), 0.1 + 0.9 * Math.sqrt(Math.abs(P[k]) / mx), 0.005) && x[1].indexOf('BTC') > 0),
        `S3 BTC cells: ${bt && bt.cells.slice(0, 3).map(x => x.join(' | '))}`);
      const tm = await p.evaluate(() => [...document.querySelectorAll('.tm8 .tm')].map(a => ({ c: a.dataset.coin, bg: a.style.background, w: parseFloat(a.style.width), h: parseFloat(a.style.height) })));
      const withOI = names.filter(c => typeof C[c].derived.OI_USD === 'number' && C[c].derived.OI_USD > 0);
      ok(tm.length === withOI.length, `S4 tiles ${tm.length} of ${withOI.length}`);
      const T = (c) => tm.find(x => x.c === c), area = (x) => x.w * x.h * 1000 * 520 / 1e4;
      ok(near(area(T('BTC')) / area(T('ETH')), C.BTC.derived.OI_USD / C.ETH.derived.OI_USD, 0.01), `S4 BTC/ETH area ${area(T('BTC')) / area(T('ETH'))}`);
      ok(tm.every(x => { const r0 = ret(x.c); if (typeof r0 !== 'number') return side(x.bg) !== 'money' && side(x.bg) !== 'bleed'; if (Math.abs(r0) < 0.0025) return side(x.bg) === 'faint';
        return side(x.bg) === (r0 > 0 ? 'money' : 'bleed') && near(alpha(x.bg), 0.4 + 0.6 * Math.sqrt(Math.min(Math.abs(r0) / 0.05, 1)), 0.005); }), 'S4 shades by the day move');
      const bk = await p.evaluate(() => [...document.querySelectorAll('.bk8 .bkc .bb i')].map(i => parseFloat(i.style.height)));
      const B = Array.isArray(M.RETURN_BUCKETS) ? M.RETURN_BUCKETS : [], bm = Math.max(0, ...B.map(x => typeof x.n === 'number' ? x.n : 0)) || 1;
      ok(bk.length === B.length && bk.every((v, i) => near(v, B[i].n ? Math.max(3, B[i].n / bm * 100) : 0, 0.01)), `S5 buckets ${bk}`);
      const co = await p.evaluate(() => [...document.querySelectorAll('.co8 .cb i')].map(i => [i.className, parseFloat(i.style.width), i.style.left || '', i.style.right || '']));
      const HV = ['HL_RETAIL_NET', 'HL_SMALL_NET', 'HL_LARGE_NET', 'HL_WHALE_NET'].map(k => val(M[k])), hm = Math.max(...HV.map(v => typeof v === 'number' ? Math.abs(v) : 0)) || 1;
      ok(co.length === HV.filter(v => typeof v === 'number').length && co.every((x, i) => x[0] === (HV[i] >= 0 ? 'up' : 'down') && near(x[1], Math.abs(HV[i]) / hm * 50, 0.01) && (HV[i] >= 0 ? x[2] : x[3]) === '50%'),
        `S6 account sizes ${JSON.stringify(co)}`);
      const st = await p.evaluate(() => [...document.querySelectorAll('.stack i')].map(i => [parseFloat(i.style.flexGrow || i.style.flex), i.textContent.trim()]));
      const QC = M.QUADRANT_COUNTS || {}, QO = ['NEW_LONGS', 'SHORT_COVERING', 'NO_CLEAR_DRIVER', 'LONG_UNWIND', 'NEW_SHORTS'].filter(k => QC[k]);
      ok(st.length === QO.length && st.every((x, i) => x[0] === QC[QO[i]] && x[1].endsWith(String(QC[QO[i]]))), `S7 parts ${JSON.stringify(st)}`);
    } else {
      const cr = await p.evaluate(() => [...document.querySelectorAll('.crowd .cbar i')].map(i => parseFloat(i.style.width)));
      ok(typeof C.BTC.derived.HL_ACCTS_LONG_SHARE !== 'number' ? cr.length === 0 : cr.length === 2 && near(cr[0], C.BTC.derived.HL_ACCTS_LONG_SHARE * 100, 0.01) && near(cr[1], val(C.BTC.HL_TOP100_LONG) * 100, 0.01), `S8 crowd ${cr}`);
      const g = await p.evaluate(() => [...document.querySelectorAll('.gtrack .gmk')].map(i => parseFloat(i.style.left)));
      const i5 = val(C.BTC.BOOK_IMB5); ok(typeof i5 !== 'number' ? g.length === 0 : g.length >= 1 && near(g[0], (Math.max(-1, Math.min(1, i5)) + 1) / 2 * 100, 0.01), `S8 book marker ${g} for ${i5}`);
      const rp = await p.evaluate(() => { const m = document.querySelector('.range .track .mk'); return m ? parseFloat(m.style.left) : null; });
      ok(near(rp, C.BTC.derived.RANGE_POS * 100, 0.01), `S8 close in range ${rp}`);
      const S = C.BTC.derived.SESSIONS || {}, G = M.SESSIONS || {}, K = ['Asia', 'Europe', 'US', 'Late US'];
      const sm = Math.max(0, ...K.flatMap(k => [S[k], G[k]]).filter(v => typeof v === 'number').map(Math.abs));
      const ss = await p.evaluate(() => [...document.querySelectorAll('.sess .sc')].map(c => [c.querySelector('.sl').firstChild.textContent, parseFloat(c.querySelector('i').style.height), parseFloat((c.querySelector('em') || { style: {} }).style.height)]));
      const hgt = (v) => typeof v !== 'number' || !(sm > 0) ? 0 : v === 0 ? 0 : Math.max(2, Math.round(Math.abs(v) / sm * 100));
      ok((!C.BTC.derived.SESSIONS && !ss.length) || (ss.length === 4 && ss.every(x => x[1] === hgt(S[x[0]]) && (isNaN(x[2]) ? !M.SESSIONS : x[2] === hgt(G[x[0]])))), `S8 sessions ${JSON.stringify(ss)}`);
      const fl = await p.evaluate(() => [...document.querySelectorAll('.fbt i')].map(i => [i.className, parseFloat(i.style.left), parseFloat(i.style.width)]));
      const xs = [C.BTC.derived.BN_WHALE_NET, C.BTC.derived.BN_RETAIL_NET, C.BTC.derived.BN_FLOW_EDGE].map(val);
      let pos = 0, lo = 0, hi = 0; const seg = xs.map(v => { const a = pos, b2 = pos + v; pos = b2; lo = Math.min(lo, a, b2); hi = Math.max(hi, a, b2); return [a, b2, v]; }), sp = (hi - lo) || 1;
      ok(!xs.every(v => typeof v === 'number') ? fl.length === 0 : fl.length === 3 && fl.every((x, i) => x[0] === (seg[i][2] >= 0 ? 'up' : 'down') && near(x[1], (Math.min(seg[i][0], seg[i][1]) - lo) / sp * 100, 0.01)
        && near(x[2], Math.max(0.4, Math.abs(seg[i][2]) / sp * 100), 0.01)), `S8 flow ${JSON.stringify(fl)} from ${xs}`);
    }
    const qg = await p.evaluate(() => { const W = { '\u25b2': ['NEW_LONGS', '--up'], '\u25b3': ['SHORT_COVERING', '--up2'], '\u25bc': ['NEW_SHORTS', '--down'], '\u25bd': ['LONG_UNWIND', '--down2'], '\u25cb': ['NO_CLEAR_DRIVER', '--mute'] };
      const QW = /^\s*(New longs|Short covering|New shorts|Long unwind|No clear driver)/, probe = document.createElement('span'); document.body.appendChild(probe);
      const want = (v) => { probe.style.color = 'var(' + v + ')'; return getComputedStyle(probe).color; };
      const glyphs = [...document.querySelectorAll('span')].filter(e => e.children.length === 0 && W[e.textContent.trim()] && !e.closest('.stack,.dlegend') && e.nextSibling && QW.test(e.nextSibling.textContent || ''));
      const out = glyphs.map(e => { const w = W[e.textContent.trim()]; return [e.className === 'qg-' + w[0] && !e.hasAttribute('style'), getComputedStyle(e).color === want(w[1]), e.textContent.trim()]; });
      probe.remove(); return out; });
    ok(qg.length > 0 && qg.every(x => x[0] && x[1]), `S9 ${hash || 'market'}: quadrant glyphs ${qg.length}, off ${JSON.stringify(qg.filter(x => !(x[0] && x[1])).slice(0, 4))}`);
    await p.close();
  }
  await b.close();
  bad.forEach(x => console.log('FAIL', x));
  console.log(`${bad.length ? 'FAIL' : 'PASS'} ${n - bad.length}/${n}`); process.exit(bad.length ? 1 : 0);
})();
