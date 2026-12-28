// check_daystale_v2.js (UI, 30 Oct 2026; DAYSTALE V2): the Day page in a real browser, old vs new dayone.js, same served payloads.
// USE: node check_daystale_v2.js <old base> <new base> <shot dir>   exit 0 = PASS
const { chromium } = require('playwright');
const [OLD, NEW, SHOT] = process.argv.slice(2);
async function look(browser, base, day, w) {
  const pg = await browser.newPage({ viewport: { width: w, height: 1000 } });
  const errs = [];
  pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  pg.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  await pg.goto(base + '/day/?day=' + day + '&coin=BTC', { waitUntil: 'networkidle', timeout: 120000 });
  await pg.waitForTimeout(1500);
  const r = await pg.evaluate(() => {
    const m = document.getElementById('main');
    const st = [...document.querySelectorAll('.d0b-fstale')];
    const bands = [...document.querySelectorAll('.d0b-f')].filter(e => /^band /.test(e.textContent));
    return { text: m.innerText, stale: st.length, staleText: st.slice(0, 3).map(e => e.textContent), staleTitle: st.length ? st[0].title.slice(0, 200) : '',
             bandBadges: bands.length, bg: st.length ? getComputedStyle(st[0]).backgroundColor : '', border: st.length ? getComputedStyle(st[0]).borderStyle : '',
             bad: /NaN|undefined/.test(m.innerText), lanes: (m.innerText.match(/PCT stale/g) || []).length,
             wide: document.documentElement.scrollWidth > window.innerWidth + 1 };
  });
  if (SHOT) await pg.screenshot({ path: SHOT + '/day_' + day + '_' + w + '_' + (base === NEW ? 'new' : 'old') + '.png', fullPage: false });
  await pg.close();
  r.errs = errs; return r;
}
(async () => {
  const b = await chromium.launch();
  const res = []; let ok = true;
  const t = (name, pass, info) => { res.push(name); console.log((pass ? 'PASS ' : 'FAIL ') + name + (info ? '  ' + info : '')); if (!pass) ok = false; };
  for (const w of [1440, 390]) {
    const n29 = await look(b, NEW, '20261029', w), o29 = await look(b, OLD, '20261029', w);
    const n27 = await look(b, NEW, '20261027', w), o27 = await look(b, OLD, '20261027', w);
    t(w + ' 29 Oct new: grey PCT cells present', n29.stale > 0, n29.stale + ' grey of ' + n29.bandBadges + ' band badges; e.g. ' + JSON.stringify(n29.staleText));
    t(w + ' 29 Oct new: every band badge is grey (all 8 PCTs refused)', n29.stale === n29.bandBadges, n29.stale + '/' + n29.bandBadges);
    t(w + ' 29 Oct new: grey cell says why on screen', n29.staleText.every(x => / · PCT stale$/.test(x)));
    t(w + ' 29 Oct new: hover leads with the refusal', /^PCT CUTS REFUSED \(STALE_INPUT\): PCT: STALE/.test(n29.staleTitle), n29.staleTitle.slice(0, 90));
    t(w + ' 29 Oct new: grey background, dashed border', n29.bg !== 'rgba(0, 0, 0, 0)' && n29.border === 'dashed', n29.bg + ' ' + n29.border);
    t(w + ' 29 Oct old: no grey cells (tests first)', o29.stale === 0, String(o29.stale));
    t(w + ' 27 Oct new: no grey cells', n27.stale === 0, String(n27.stale));
    t(w + ' 27 Oct new = old (page text)', n27.text === o27.text, n27.text.length + ' vs ' + o27.text.length + ' chars');
    t(w + ' 0 console errors (new, both days)', n29.errs.length === 0 && n27.errs.length === 0, JSON.stringify(n29.errs.concat(n27.errs)).slice(0, 300));
    t(w + ' no NaN/undefined (new, both days)', !n29.bad && !n27.bad);
    t(w + ' sideways scroll same as old (29 Oct)', n29.wide === o29.wide, 'new ' + n29.wide + ', old ' + o29.wide);
  }
  await b.close();
  console.log((ok ? 'PASS ' : 'FAIL ') + res.length + ' checks');
  process.exit(ok ? 0 : 1);
})();
