/* browser_table_v1.js (UI seat, 31 Oct 2026; UI2 V2.16, refactor R4c): U2C.table in a real browser with the real kit and CSS.
   USE: node browser_table_v1.js <static folder> <out folder>     exit 0 = every check PASS
   Needs Playwright and Chromium (UI's cloud workspace has both; on the Mac only the node test runs). It serves <static folder> on a
   free local port with a page that draws one table of planted rows (numbers, a missing field, ABSENT, a NOT_YET word, a link), then:
   B1 no page error; U2C.table and U2C.tableModel exist
   B2 the heads are the plain names with units
   B3 A REAL CLICK on "price (USD)" sorts up: eth then BTC, the 3 rows with words last; a second click sorts down: BTC then eth,
      the words still last
   B4 the NOT_YET cell shows its name NOT-YET<px> as a chip; the BTC price cell's hover names its source "from row BTC"
   B5 number cells are right-aligned (computed style); the minus is U+2212
   B6 the footer counts the empty cells by column
   and keeps a picture: <out>/table_browser_v1.png */
var http = require('http'), fs = require('fs'), path = require('path');
var { chromium } = require('playwright');
var ST = path.resolve(process.argv[2]), OUT = path.resolve(process.argv[3]);
fs.mkdirSync(OUT, { recursive: true });
var PAGE = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/static/u2.css"></head>'
  + '<body style="width:900px"><div id="a"></div><script src="/static/u2chart.js"></script><script>'
  + 'window.H=U2C.table(document.getElementById("a"),{title:"coins (planted)",read_from:"the table store",columns:['
  + '{key:"coin",name:"coin"},{key:"px",name:"price",unit:"USD",kind:"number"},{key:"chg",name:"change",unit:"%",kind:"number",digits:2},'
  + '{key:"title",name:"headline",kind:"link",url:"url"}],rows:['
  + '{coin:"BTC",px:69012.5,chg:-1.234,title:"BTC up",url:"https://example.org/1",read_from:"row BTC"},'
  + '{coin:"eth",px:{v:2500.25,read_from:"cell ETH px"},chg:0.5,title:"ETH flat"},'
  + '{coin:"SOL",px:null,chg:"",title:"SOL"},'
  + '{coin:"HYPE",px:{word:"NOT_YET",show:"NOT-YET<px>",why:"no save yet"},title:"HYPE"},'
  + '{coin:"XRP",px:NaN,chg:3,title:"XRP"}]});</script></body></html>';
var srv = http.createServer(function (q, r) {
  if (q.url === '/' || q.url === '/index.html') { r.writeHead(200, { 'content-type': 'text/html' }); r.end(PAGE); return; }
  var f = path.join(ST, decodeURIComponent(q.url.replace(/^\/static\//, '')));
  if (!f.startsWith(ST) || !fs.existsSync(f)) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.css') ? 'text/css' : 'application/octet-stream' });
  r.end(fs.readFileSync(f));
});
var res = [], n = 0;
function check(name, c, why) { res.push((c ? 'PASS ' : 'FAIL ') + name + (c ? '' : ' ' + why)); if (c) n++; }
srv.listen(0, '127.0.0.1', async function () {
  var port = srv.address().port, errs = [];
  var b = await chromium.launch(), p = await b.newPage({ viewport: { width: 960, height: 700 } });
  p.on('pageerror', function (e) { errs.push(String(e)); });
  await p.goto('http://127.0.0.1:' + port + '/');
  await p.waitForSelector('table.dtab-t');
  var api = await p.evaluate(function () { return typeof U2C.table === 'function' && typeof U2C.tableModel === 'function'; });
  check('B1 no page error, exports there', !errs.length && api, JSON.stringify(errs));
  var heads = await p.$$eval('table.dtab-t thead tr:first-child th', function (a) { return a.map(function (x) { return x.textContent.replace(/[▴▾]/g, '').trim(); }); });
  check('B2 heads', JSON.stringify(heads) === JSON.stringify(['coin', 'price (USD)', 'change (%)', 'headline']), JSON.stringify(heads));
  function order() { return p.$$eval('table.dtab-t tbody tr', function (a) { return a.map(function (r) { return r.children[0].textContent.trim(); }); }); }
  await p.click('table.dtab-t thead th:nth-child(2)');
  var up = await order();
  await p.click('table.dtab-t thead th:nth-child(2)');
  var dn = await order();
  var lastUp = up.slice(2).sort().join(), lastDn = dn.slice(2).sort().join();
  check('B3 real clicks sort up then down, words last both times',
        up[0] === 'eth' && up[1] === 'BTC' && dn[0] === 'BTC' && dn[1] === 'eth' && lastUp === 'HYPE,SOL,XRP' && lastDn === 'HYPE,SOL,XRP',
        JSON.stringify([up, dn]));
  var cells = await p.$$eval('table.dtab-t tbody tr', function (a) {
    return a.map(function (r) { var c = r.children[1], ch = r.children[2]; return { coin: r.children[0].textContent.trim(), px: c.textContent.trim(),
      title: c.title, chip: !!c.querySelector('.chip'), align: getComputedStyle(c).textAlign, chg: ch.textContent.trim() }; });
  });
  var by = {}; cells.forEach(function (c) { by[c.coin] = c; });
  check('B4 word chip by name; source on the hover', by.HYPE.chip && by.HYPE.px === 'NOT-YET<px>' && /from row BTC$/.test(by.BTC.title),
        JSON.stringify([by.HYPE, by.BTC.title]));
  check('B5 numbers right-aligned, U+2212 minus', by.BTC.align === 'right' && by.BTC.chg === '−1.23', JSON.stringify(by.BTC));
  var foot = await p.$eval('.dtab-foot', function (x) { return x.textContent; });
  check('B6 the footer counts the empty cells', /price 2 ABSENT, 1 NOT-YET<px>/.test(foot) && /change 1 ABSENT, 1 NO-FIELD<chg>/.test(foot), foot);
  await p.screenshot({ path: path.join(OUT, 'table_browser_v1.png'), fullPage: true });
  await b.close(); srv.close();
  res.forEach(function (l) { console.log(l); });
  console.log('BROWSER ' + n + ' of ' + res.length + ' PASS');
  process.exit(n === res.length ? 0 : 1);
});
