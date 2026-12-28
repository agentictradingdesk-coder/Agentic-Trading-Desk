/* browser_timechart_v1.js (UI seat, 31 Oct 2026; UI2 V2.15, refactor R4b): U2C.timeChart in a real browser with the REAL library.
   USE: node browser_timechart_v1.js <static folder> <out folder>     exit 0 = every check PASS
   Needs Playwright and Chromium (the cloud workspace has both; the Mac has neither, so this runs there on a copy of static/,
   planted data only). It serves <static folder> on a free local port with a page that draws three charts (a line with a
   10-row gap and a word plus a signed histogram in a second pane; candles; a series with nothing stored), then checks:
   B1 no page error, the library is 5.2.1 from the versioned file
   B2 THE GAP IS REAL: in the pixels of the price pane, the line's ink is found on a column with values and NOT on a column
      inside the gap (the library alone joins across whitespace; the kit stops the line)
   B3 both panes and the time axis fit the box (the shell's table style does not reach inside the chart)
   B4 the readout under the chart prints the stored values where the pointer is (U+2212 for a minus)
   B5 the empty series prints its word card and no canvas
   and keeps a picture: <out>/timechart_browser_v1.png */
var http = require('http'), fs = require('fs'), path = require('path');
var { chromium } = require('playwright');
var ST = path.resolve(process.argv[2]), OUT = path.resolve(process.argv[3]);
fs.mkdirSync(OUT, { recursive: true });
var PAGE = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/static/u2.css"></head>'
  + '<body style="width:900px"><div id="a"></div><div id="b"></div><div id="c"></div><script src="/static/u2chart.js"></script><script>'
  + 'var T0=1793404800,line=[],hist=[],cand=[];for(var i=0;i<240;i++){var v=70000+300*Math.sin(i/20)+i;'
  + 'line.push([T0+i*60,(i>=100&&i<110)?null:(i===150?{word:"NOT_YET",why:"planted"}:v)]);hist.push([T0+i*60,Math.round(50*Math.sin(i/7))]);'
  + 'if(i%10===0)cand.push([T0+i*60,v,v+80,v-60,v+(i%20?30:-30)]);}'
  + 'window.HA=U2C.timeChart(document.getElementById("a"),{height:320,panes:[3,1],series:[{id:"px",name:"BTC close",role:"tape",unit:"USD",dp:1,points:line,prov:{fold:"planted",read_from:"planted"}},'
  + '{id:"pnl",name:"pnl",kind:"histogram",role:"dim",signed:true,pane:1,unit:"USD",points:hist,prov:"planted"}]});'
  + 'window.HB=U2C.timeChart(document.getElementById("b"),{height:240,series:[{id:"c",name:"BTC",kind:"candles",role:"tape",points:cand}]});'
  + 'window.HC=U2C.timeChart(document.getElementById("c"),{series:[{id:"x",points:[[T0,null]]}]});</script></body></html>';
var srv = http.createServer(function (q, r) {
  if (q.url === '/' || q.url === '/index.html') { r.writeHead(200, { 'content-type': 'text/html' }); r.end(PAGE); return; }
  var f = path.join(ST, decodeURIComponent(q.url.replace(/^\/static\//, '')));
  if (!f.startsWith(ST) || !fs.existsSync(f)) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.css') ? 'text/css' : 'application/octet-stream' });
  r.end(fs.readFileSync(f));
});
srv.listen(0, '127.0.0.1', async function () {
  var port = srv.address().port, res = [], n = 0;
  function t(name, c, why) { if (c) { n++; res.push('PASS ' + name); } else res.push('FAIL ' + name + ' ' + (why || '')); }
  var b = await chromium.launch(), p = await b.newPage({ viewport: { width: 960, height: 1100 } }), errs = [];
  p.on('pageerror', function (e) { errs.push(String(e)); }); p.on('console', function (m) { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('http://127.0.0.1:' + port + '/'); await p.waitForTimeout(1500);
  var r = await p.evaluate(function () {
    var c = HA.chart(), ts = c.timeScale(), T0 = 1793404800, tape = U2C.palette().tape;
    var rgb = [1, 3, 5].map(function (i) { return parseInt(tape.slice(i, i + 2), 16); });
    var pane0 = document.querySelector('#a .tchart-box table tr td:nth-child(2)');
    function inkAt(xCss) {                                      /* pixels of the tape's ink on one column of the price pane */
      var hits = 0;
      pane0.querySelectorAll('canvas').forEach(function (cv) {
        var k = cv.width / cv.getBoundingClientRect().width, x = Math.round(xCss * k), g = cv.getContext('2d');
        if (!g || x < 0 || x >= cv.width) return;
        var d = g.getImageData(x, 0, 1, cv.height).data;
        for (var y = 0; y < cv.height; y++) { var o = y * 4;
          if (d[o + 3] > 100 && Math.abs(d[o] - rgb[0]) < 30 && Math.abs(d[o + 1] - rgb[1]) < 30 && Math.abs(d[o + 2] - rgb[2]) < 30) hits++; }
      });
      return hits;
    }
    return { lib: window.LightweightCharts && window.LightweightCharts.version(), src: [].map.call(document.querySelectorAll('script[src]'), function (s) { return s.getAttribute('src'); }),
             inkLine: inkAt(ts.timeToCoordinate(T0 + 50 * 60)), inkGap: inkAt(ts.timeToCoordinate(T0 + 105 * 60)),
             panes: c.panes().map(function (x) { return x.getHeight(); }), axis: ts.height(), box: document.querySelector('#a .tchart-box').getBoundingClientRect().height,
             canvC: document.querySelectorAll('#c canvas').length, cardC: document.querySelector('#c').innerText };
  });
  var box = await p.locator('#a .tchart-box').boundingBox();
  await p.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.3); await p.waitForTimeout(300);
  r.read = await p.locator('#a .tchart-read').innerText();
  await p.screenshot({ path: path.join(OUT, 'timechart_browser_v1.png'), fullPage: true });
  t('B1 no page error, library 5.2.1 from the versioned file', !errs.length && r.lib === '5.2.1' && r.src.indexOf('/static/lightweight-charts-5.2.1.standalone.production.js') >= 0, JSON.stringify([errs, r.lib, r.src]));
  t('B2 the gap is real (ink on a value column, none inside the gap)', r.inkLine > 0 && r.inkGap === 0, 'ink ' + r.inkLine + ' / ' + r.inkGap);
  t('B3 panes and time axis fit the box', r.axis > 0 && Math.abs(r.panes[0] + r.panes[1] + 1 + r.axis - r.box) <= 2, JSON.stringify([r.panes, r.axis, r.box]));
  t('B4 the readout', /^\d\d:\d\d:00 · BTC close \d+\.\d USD · pnl (\u2212)?\d+ USD$/.test(r.read) && r.read.indexOf('-') < 0, r.read);
  t('B5 the empty series: its word, no canvas', r.canvC === 0 && /no stored value/.test(r.cardC), JSON.stringify([r.canvC, r.cardC]));
  await b.close(); srv.close();
  res.forEach(function (x) { console.log(x); });
  console.log('BROWSER ' + n + ' of ' + res.length + ' PASS (ink on a value column ' + r.inkLine + ', inside the gap ' + r.inkGap + '; picture ' + path.join(OUT, 'timechart_browser_v1.png') + ')');
  process.exit(n === res.length ? 0 : 1);
});
