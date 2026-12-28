/* static/dashboard.js -- THE DASHBOARD (UI, 23 Oct 2026; payload u2_faces/dashboard.py; PAPER F258).
   27 Oct 2026 (UI; QUANT 11:51:25Z): the tab opens on THE INTELLIGENCE DASHBOARD (look: QUANT's INTEL_MOCKUP_V4, the
   V2 style the owner chose; data: the newest INTEL_<D>.json, contract INTEL_FOR_UI_V1.md). The page PRINTS the file and computes
   nothing: INTEL_FMT below is only printing (units to words, the contract's reason words, its "unusual" rule on the band word) and
   ordering. The run-health view (is everything running, on one screen) is kept as the second view, unchanged. Symbols always beside
   colour (the owner is colour-blind, F3880): blue ▲ up, orange ▼ down, amber ◆ unusual. */
var INTEL_FMT = (function () {
  var MINUS = '−';
  function num(v) { return typeof v === 'number' && isFinite(v); }
  function signed(s, v) { return v > 0 ? '+' + s : v < 0 ? MINUS + s : s; }
  function signedPct(v) { if (!num(v)) return null; return signed(Math.abs(v * 100).toFixed(1) + '%', Number((v * 100).toFixed(1))); }
  function dir(v) { return !num(v) || v === 0 ? '' : v > 0 ? 'up' : 'down'; }
  function pct1(v) { return num(v) ? v.toFixed(1) + '%' : null; }
  function fundH(v) { if (!num(v)) return null; var s = Math.abs(v * 100).toFixed(4); return (v < 0 && Number(s) !== 0 ? MINUS : '') + s + '%/h'; }
  function z(v) { if (!num(v)) return null; var s = Math.abs(v).toFixed(1); return (Number(s) === 0 ? '+' : v < 0 ? MINUS : '+') + s; }
  function bp(v) { if (!num(v)) return null; return (Math.abs(v) < 1 ? v.toFixed(2) : v.toFixed(1)) + ' bp'; }
  function usd(v) {
    if (!num(v)) return null; var a = Math.abs(v), s = v < 0 ? MINUS : '';
    if (a >= 1e9) return s + '$' + (a / 1e9).toFixed(1) + 'B';
    if (a >= 1e6) return s + '$' + (a / 1e6).toFixed(1) + 'M';
    if (a >= 1e4) return s + '$' + Math.round(a / 1e3) + 'k';
    if (a >= 1e3) return s + '$' + (a / 1e3).toFixed(1) + 'k';
    return s + '$' + Math.round(a);
  }
  function share(v) { return num(v) ? Math.round(v * 100) + '%' : null; }
  var HIGH = ['top', '95 to 99%', '99 to 99.9%'], LOW = ['bottom', '0.1 to 1%', '1 to 5%'];
  function starts(w, list) { return list.some(function (p) { return w.indexOf(p) === 0; }); }
  var MINUS_TAIL = ', minus';                                         // QUANT 12:14:00Z: below zero, the band ranks its SIZE among the coin's own below-zero values
  function isMinus(w) { return typeof w === 'string' && w.slice(-MINUS_TAIL.length) === MINUS_TAIL; }
  function side(w) {
    if (!w || typeof w !== 'string') return '';
    if (isMinus(w)) return starts(w, HIGH) ? 'low' : '';                // a big below-zero value is unusually LOW; a tiny one sits near zero
    return starts(w, HIGH) ? 'high' : starts(w, LOW) ? 'low' : '';
  }
  function bandText(w, long) {                                       // the band word as a reader reads it
    if (!isMinus(w)) return w;
    var core = w.slice(0, -MINUS_TAIL.length);
    return long ? 'below zero, ' + core + ' of its own below-zero values' : 'below zero · ' + core;
  }
  function unusual(w) { return side(w) !== ''; }
  var REASONS = { UNAVAILABLE_PART_MISSING: 'Unavailable', NO_VALUE: 'No data', STALE: 'Not updated', NOT_LISTED: 'Not listed',
                  NO_BAND: 'No comparison', NO_SIZE: 'No comparison', NOT_GRADED: 'Not graded yet' };
  function reasonWord(r) { return (r && REASONS[r]) || 'Unavailable'; }
  var PRINT = { RET: signedPct, OI_CHG: signedPct, VOL: pct1, FUND_BN: fundH, FUND_Z: z, COST: bp, LIQ_LONG: usd, LIQ_SHORT: usd, UP: share };
  var NAMES = { RET: 'Return, 24 h', UP: 'Coins up', VOL: 'Realised volatility, 24 h', FUND_BN: 'Funding, Binance, now',
                FUND_Z: 'Funding vs its own 30 days', OI_CHG: 'Open interest change, day', COST: 'Cost to buy $10,000 now',
                LIQ_LONG: 'Long liquidations, day', LIQ_SHORT: 'Short liquidations, day' };
  function cell(key, c) {
    if (!c || typeof c !== 'object') return { text: 'Unavailable', missing: true, band: null, unusual: false, side: '', dir: '' };
    var f = PRINT[key], t = num(c.value) && f ? f(c.value) : null;
    var band = c.band_word ? bandText(c.band_word, false) : (c.band_reason ? reasonWord(c.band_reason) : null);
    return { text: t == null ? reasonWord(c.reason || (c.value == null ? 'NO_VALUE' : null)) : t, missing: t == null,
             band: band, bandLong: c.band_word ? bandText(c.band_word, true) : band, unusual: unusual(c.band_word), side: side(c.band_word), dir: (key === 'RET' || key === 'OI_CHG') && t !== '0.0%' ? dir(c.value) : '' };          // a value that prints 0.0% gets no arrow
  }
  function pad(x) { return (x < 10 ? '0' : '') + x; }
  function minute(m) { return num(m) ? pad(Math.floor(m / 60)) + ':' + pad(m % 60) + ' UTC' : 'whole day'; }
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function dayWord(d) { d = String(d); return Number(d.slice(6, 8)) + ' ' + MON[Number(d.slice(4, 6)) - 1] + ' ' + d.slice(0, 4); }
  function order(rows, key, sign) {                                    // ordering only; a missing value goes last, never as a zero
    return rows.slice().sort(function (a, b) {
      var x = key(a), y = key(b), nx = !num(x), ny = !num(y);
      if (nx || ny) return nx === ny ? 0 : nx ? 1 : -1;
      return sign * (x - y);
    });
  }
  function scale(vals) {                                              // DRAWING only: each value placed 0..1 between the series' own lowest and highest; null stays null
    var ok = (vals || []).filter(num); if (!ok.length) return (vals || []).map(function () { return null; });
    var lo = Math.min.apply(null, ok), hi = Math.max.apply(null, ok);
    return vals.map(function (v) { return num(v) ? (hi === lo ? 0.5 : (v - lo) / (hi - lo)) : null; });
  }
  function sparkPath(vals, w, h) {                                    // an SVG path through the values; a null breaks the line (no data is never drawn as a point)
    var s = scale(vals), n = s.length, d = '', pen = false;
    s.forEach(function (y, i) {
      if (y == null) { pen = false; return; }
      var x = n > 1 ? (i * w / (n - 1)) : w / 2, yy = h - 2 - y * (h - 4);
      d += (pen ? 'L' : 'M') + x.toFixed(1) + ' ' + yy.toFixed(1); pen = true;
    });
    return d;
  }
  function barHeights(vals) {                                         // DRAWING only: bar height 0..1 against the tallest bar of the panel; null stays null
    var ok = (vals || []).filter(num), hi = ok.length ? Math.max.apply(null, ok.map(Math.abs)) : 0;
    return (vals || []).map(function (v) { return num(v) ? (hi > 0 ? Math.abs(v) / hi : 0) : null; });
  }
  /* UI2 V2.22 (refactor R5, the Dashboard): the specs of the kit's one table, U2C.table.
     tableSpec: the run-health tables, the same columns and values; a column is a number column only when every value it holds is a
     number; a value the payload does not carry is the kit's ABSENT word, a page-made empty ('' for "no warm-up", "no direction") its
     HAVE word with the reason. coinRows: one row per coin for the coin table: each column's stored number (the sort), or its reason word
     when the file has no value; the cell drawing stays the page's (arrow, band). Pure: verify/intel_dash_r5_v1. */
  function tableSpec(cols, rows, from, empties) {
    rows = rows || []; empties = empties || {};
    return { read_from: from || '', maxH: 0,
      columns: cols.map(function (c) {
        var vals = rows.map(function (r) { return r[c[0]]; }).filter(function (v) { return v != null && v !== ''; });
        return { key: c[0], name: c[1], kind: vals.length && vals.every(num) ? 'number' : 'text' };
      }),
      rows: rows.map(function (r) {
        var o = {};
        cols.forEach(function (c) {
          var v = r[c[0]];
          o[c[0]] = v === '' && empties[c[0]] ? { word: 'HAVE', show: empties[c[0]][0], why: empties[c[0]][1] } : v === undefined ? null : v;
        });
        return o;
      }) };
  }
  function coinRows(list, keys, flagKeys, flagWords) {
    return (list || []).map(function (x) {
      var o = { coin: x.coin, _x: x };
      keys.forEach(function (k) {
        var src = k === 'LIQ' ? 'LIQ_LONG' : k, c = cell(src, x.r[src]), raw = x.r[src];
        o[k] = !c.missing && raw && num(raw.value) ? raw.value : { word: 'ABSENT', show: c.text, why: (raw && raw.reason) || 'the file has no value for ' + src };
      });
      var fl = (flagKeys || []).filter(function (k) { return cell(k, x.r[k]).unusual; });
      o.flag = fl.length ? '\u25c6 ' + fl.map(function (k) { return (flagWords || {})[k] || k; }).join(', ') : 'Normal';
      o._flag = fl.length > 0;
      return o;
    });
  }
  return { tableSpec: tableSpec, coinRows: coinRows, scale: scale, sparkPath: sparkPath, barHeights: barHeights, signedPct: signedPct, dir: dir, pct1: pct1, fundH: fundH, z: z, bp: bp, usd: usd, share: share, unusual: unusual, side: side,
           reasonWord: reasonWord, bandText: bandText, cell: cell, minute: minute, dayWord: dayWord, order: order, NAMES: NAMES, PRINT: PRINT };
})();
if (typeof module !== 'undefined' && module.exports) { module.exports = INTEL_FMT; }

(function () {
  if (typeof window === 'undefined' || !window.U2) { return; }
  var el = U2.el, EVERY = 30000, TIMER = null;
  var CSS = '#db-root .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:1em}'
    + '#db-root .big{font-size:15px;font-weight:600;margin:.2em 0 .5em}'
    + '#db-root .ok{color:var(--good)} #db-root .bad{color:var(--crit)} #db-root .warn{color:var(--warn)}'
    + '#db-root table{border-collapse:collapse;font-size:12.5px;width:100%} #db-root td{height:26px;padding:0 .5em}'
    + '#db-root td.num{font-family:var(--mono);text-align:right;white-space:nowrap}';
  function css() { if (!document.getElementById('db-css')) { var s = el('style'); s.id = 'db-css'; s.textContent = CSS; document.head.append(s); } }
  function state(ok, okWord, badWord, warn) {
    var s = el('div', 'big ' + (ok ? 'ok' : warn ? 'warn' : 'bad'), (ok ? '● ' : warn ? '◐ ' : '✖ ') + (ok ? okWord : badWord)); return s;
  }
  function ago(s) { if (s == null) return '?'; s = Math.round(s); return s < 120 ? s + ' s ago' : s < 7200 ? Math.round(s / 60) + ' min ago' : Math.round(s / 3600) + ' h ago'; }
  function hms(us) { return us ? new Date(Number(us) / 1000).toISOString().slice(11, 19) : ''; }
  function card(title) { var c = el('div', 'card'); c.append(el('h3', null, title)); return c; }
  function src(c, t) { c.append(el('div', 'src', 'from ' + (t || ''))); }
  function absent(c, x) { c.append(state(false, '', (x.word || 'ABSENT') + ': ' + (x.why || ''))); src(c, x.read_from); }
  function table(cols, rows, from, empties) {                          // V2.22 (refactor R5): the kit's one table
    var host = el('div'); U2C.table(host, INTEL_FMT.tableSpec(cols, rows, from, empties)); return host;
  }
  function recorder(p, g) {
    var c = card('The recorder (our own feed from Binance)'), r = p.recorder || {};
    if (r.word) { absent(c, r); g.append(c); return; }
    var ok = r.age_s != null && r.age_s < 120 && !r.disk_stopped;
    c.append(state(ok, 'Running: last health line ' + ago(r.age_s) + ', ' + r.symbols + ' coins',
                   'NOT running: last health line ' + ago(r.age_s)));
    var shed = (r.streams || []).reduce(function (a, s) { return a + (s.shed || 0); }, 0);
    c.append(el('div', null, 'memory ' + r.rss_mb + ' MB · CPU ' + r.cpu_pct + ' % · disk free ' + r.disk_free_gib + ' GiB · restarts today ' + r.exits_today +
      ' · holes marked today ' + ((r.marks || {}).GAP || 0) + ' (filled ' + ((r.marks || {}).FILLED || 0) + ')' +
      ' · messages dropped ' + shed + ((r.seal_failed || []).length ? ' · ✖ SEAL FAILED ' + r.seal_failed.join(', ') : '')));
    c.append(table([['stream', 'stream'], ['per_s', 'messages a second'], ['lag_p50_ms', 'delay p50 ms'], ['lag_p99_ms', 'delay p99 ms'], ['write_p99_ms', 'write delay p99 ms'], ['shed', 'dropped'], ['spooled', 'spooled']], r.streams || [], r.read_from));
    src(c, r.read_from); g.append(c);
  }
  function live(p, g) {
    var c = card('The live layer (metrics and alarms as they happen)'), L = p.live || {};
    if (L.word) { absent(c, L); g.append(c); return; }
    var ok = L.save_age_s != null && L.save_age_s < 180;
    c.append(state(ok, 'Running: last save ' + ago(L.save_age_s) + ', ' + L.coins + ' coins', 'NOT saving: last save ' + ago(L.save_age_s)));
    (L.alarm_lines || []).forEach(function (l) { c.append(el('div', 'bad', '⚠ ' + l)); });
    var m = /RAM now (\d+) MB footprint (\d+) MB/.exec(L.status || ''), q = /compute p99 ([\d.]+) s max ([\d.]+) s, over 1 s (\d+)/.exec(L.status || '');
    c.append(el('div', null, (m ? 'memory ' + m[2] + ' MB (resident ' + m[1] + ' MB)' : '') + (q ? ' · step time p99 ' + q[1] + ' s, slowest ' + q[2] + ' s, steps over 1 s: ' + q[3] : '') +
      ' · holes in the trade stream today ' + ((L.counts || {}).gaps || 0)));
    var det = el('details'); det.append(el('summary', 'src', 'its own status line')); det.append(el('div', 'src', L.status || '')); c.append(det);
    src(c, L.read_from + ' (engine ' + (L.version || '?') + ')'); g.append(c);
  }
  function alarms(p, g) {
    var c = card('Alarms today'), L = p.live || {};
    if (L.word) { absent(c, L); g.append(c); return; }
    var words = { C0: 'C0 price swing', A01: 'A01 liquidation burst starts', A02: 'A02 liquidation burst peaks' };
    c.append(el('div', 'big', '⚑ ' + (L.fires_n || 0) + ' alarms today: ' + Object.keys(L.fires_by || {}).sort().map(function (k) { return (words[k] || k) + ' ' + L.fires_by[k]; }).join(' · ')));
    var rows = (L.fires_last || []).slice().reverse().map(function (f) {
      return { t: hms(f.as_of_us), coin: f.coin, alarm: words[f.alarm] || f.alarm, dir: f.side === 1 ? '▲ up' : f.side === -1 ? '▼ down' : '', note: f.warm_up ? 'warm-up' : '' };
    });
    if (rows.length) c.append(table([['t', 'time (UTC)'], ['coin', 'coin'], ['alarm', 'alarm'], ['dir', 'direction'], ['note', 'note']], rows, L.read_from,
      { dir: ['no side', 'the alarm names no side'], note: ['none', 'not in its warm-up'] }));
    var a = el('a', null, 'every alarm on the chart: the Live page →'); a.href = '/live/'; c.append(a);
    g.append(c);
  }
  function days(p, g) {
    var c = card('Day builds'), d = p.days || {};
    if (d.word) { absent(c, d); g.append(c); return; }
    var y = new Date(Date.now() - 864e5).toISOString().slice(0, 10).replace(/-/g, '');
    var lab = d.lab_days || {}, lv = d.lab_days_live || {};
    c.append(state(lab.newest >= y, 'The lab\'s days are up to date: newest ' + lab.newest + ' (' + lab.n + ' days)',
                   'The lab\'s newest day is ' + lab.newest + ', yesterday (' + y + ') is not built yet', true));
    c.append(state(lv.newest >= y, 'The live layer sealed yesterday: newest ' + lv.newest + ' (' + lv.n + ' days)',
                   'The live layer\'s newest sealed day is ' + lv.newest + ', not yesterday (' + y + ')', true));
    if ((d.last_seal || {}).line) c.append(el('div', 'src', 'its last seal: ' + d.last_seal.line));
    src(c, lab.read_from + ' and ' + lv.read_from); g.append(c);
  }
  function machine(p, g) {
    var c = card('The Mac'), m = p.machine || {};
    if (m.word) { absent(c, m); g.append(c); return; }
    var allUp = (m.procs || []).every(function (x) { return x.running; });
    c.append(state(allUp, 'The recorder, the live layer and the UI are all running', 'Something is not running: see below'));
    c.append(table([['what', 'process'], ['state', 'state'], ['rss_mb', 'memory MB'], ['cpu_pct', 'CPU %']],
      (m.procs || []).map(function (x) { return { what: x.what, state: x.running ? '● running' : '✖ not running', rss_mb: x.rss_mb, cpu_pct: x.cpu_pct }; }), m.read_from));
    c.append(table([['disk', 'disk'], ['state', 'state'], ['free_gib', 'free GiB'], ['used_pct', 'used %']], m.disks || [], m.read_from));
    c.append(el('div', null, 'load ' + (m.load || []).join(' · ') + ' (of ' + m.cores + ' cores; 1, 5 and 15 min)'));
    src(c, m.read_from); g.append(c);
  }
  /* ---------- THE INTELLIGENCE VIEW (27 Oct 2026): prints p.intel.data, the newest INTEL_<D>.json, as it is ---------- */
  var F = INTEL_FMT, VIEW = { view: 'hour', sort: 'RET', filter: '', unusualOnly: false, light: false, sha: null };
  /* 28 Oct 2026 (the owner via QUANT's PROMPT_UI_INTEL_V4_PAGES): the tab opens on V4 (market + coin pages, static/intel_v4.html in a frame,
     the page asks /api/dashboard/ itself); ?v=3 keeps the 27 Oct page until the owner retires it; ?view=health the run health. */
  try { var _q = new URLSearchParams(location.search); if (_q.get('view') === 'health') VIEW.view = 'health'; else if (_q.get('view') === 'day') VIEW.view = 'v4'; else if (_q.get('v') === '3') VIEW.view = 'market'; } catch (e) { /* old browser */ }
  /* V2.71 (Scribe, 8 Dec 2026): the tab opens on
     LAST HOUR (the live layer's newest closed hour, u2_readers/last_hour.py); the daily page is one click away (?view=day). */
  var ICSS = '#in-root{--bg:#0b0d10;--surface:#12151a;--surface2:#171b21;--line:#1f242c;--ink:#e7e9ec;--mute:#8b929c;--faint:#5c636e;'
    + '--up:#5b9dff;--down:#ff8a3d;--amber:#f2c94c;--ambbg:rgba(242,201,76,.12);background:var(--bg);color:var(--ink);margin:-1.2em -1.4em;'
    + 'padding:28px 40px 64px;font:14px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;font-feature-settings:"tnum" 1;min-height:100vh}'
    + '#in-root[data-theme=light]{--bg:#fafafa;--surface:#fff;--surface2:#f3f4f6;--line:#e7e8eb;--ink:#111317;--mute:#5f6670;--faint:#9aa0a8;'
    + '--up:#1d63d8;--down:#c2540f;--amber:#9a7300;--ambbg:rgba(154,115,0,.1)}'
    + '#in-root .in-wrap{max-width:none;margin:0}'
    + '#in-root .up{color:var(--up)} #in-root .down{color:var(--down)} #in-root .amb{color:var(--amber)} #in-root .mute{color:var(--mute)}'
    + '#in-root .code{font:500 10.5px/1.4 ui-monospace,Menlo,monospace;color:var(--faint)}'
    + '#in-root .top{display:flex;align-items:center;gap:16px;justify-content:space-between;flex-wrap:wrap}'
    + '#in-root .brand{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap} #in-root .brand h1{font-size:15px;font-weight:600;margin:0}'
    + '#in-root .fresh{font-size:12px;color:var(--mute);display:flex;gap:14px;flex-wrap:wrap}'
    + '#in-root .ctrls{display:flex;gap:8px;align-items:center;flex-wrap:wrap}'
    + '#in-root .seg{display:inline-flex;background:var(--surface2);border-radius:9px;padding:3px}'
    + '#in-root .seg button{background:none;border:0;color:var(--mute);font:500 12.5px inherit;font-family:inherit;padding:6px 13px;border-radius:7px;cursor:pointer}'
    + '#in-root .seg button.on{background:var(--surface);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.25)}'
    + '#in-root .seg button[disabled]{cursor:default;opacity:.55}'
    + '#in-root .note{margin-top:14px;font-size:12px;color:var(--amber)}'
    + '#in-root .hero{padding:40px 0 32px} #in-root .eyebrow{font-size:12px;color:var(--mute);margin-bottom:12px}'
    + '#in-root .verdict{font-size:28px;line-height:1.3;font-weight:500;letter-spacing:-.5px;margin:0;max-width:960px}'
    + '#in-root .keys{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--line)}'
    + '#in-root .key{padding:20px 20px 18px;border-bottom:1px solid var(--line);border-left:1px solid var(--line);min-width:0} #in-root .key:nth-child(4n+1){padding-left:0;border-left:0}'
    + '#in-root .key .lbl{font-size:12.5px;color:var(--mute)} #in-root .key .v{font-size:24px;font-weight:500;letter-spacing:-.4px;margin:8px 0 2px}'
    + '#in-root .key .sub{font-size:12px;color:var(--mute);min-height:18px}'
    + '#in-root section{margin-top:52px} #in-root .sh{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:16px;flex-wrap:wrap}'
    + '#in-root .sh h2{font-size:17px;font-weight:600;margin:0} #in-root .sh p{margin:4px 0 0;font-size:12.5px;color:var(--mute)}'
    + '#in-root .three{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:40px}'
    + '#in-root .subh{font-size:12px;color:var(--mute);margin:16px 0 8px} #in-root .subh:first-child{margin-top:0}'
    + '#in-root .lst{display:grid;grid-template-columns:64px 1fr auto;gap:6px 12px;font-size:13px;align-items:center}'
    + '#in-root .lst .cn{font-weight:600;cursor:pointer}'
    + '#in-root table{width:100%;border-collapse:collapse} #in-root th{white-space:nowrap;font-size:11.5px;font-weight:500;color:var(--faint);text-align:left;padding:0 10px 10px 0;cursor:default;background:var(--bg);text-transform:none;letter-spacing:0;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:2}'
    + '#in-root td{padding:10px 10px 10px 0;border-top:1px solid var(--line);font-size:13px;vertical-align:middle;white-space:nowrap}'
    + '#in-root th.r,#in-root td.r{text-align:right} #in-root td .bw{display:block;font-size:11px;color:var(--faint)} #in-root td .bw.amb{color:var(--amber)}'
    + '#in-root #in-coins tbody tr{cursor:pointer} #in-root #in-coins tbody tr:hover td{background:var(--surface)} #in-root #in-coins td:first-child,#in-root #in-coins th:first-child{padding-left:8px} #in-root #in-coins td:first-child{font-weight:600} #in-root #in-coins tbody tr:first-child td{border-top:0}'
    + '#in-root .tblwrap{overflow-x:auto} #in-root .flag{font-size:11.5px;color:var(--amber)}'
    + '#in-root .search{background:var(--surface2);border:0;border-radius:9px;color:var(--ink);font:13px inherit;font-family:inherit;padding:8px 12px;width:180px}'
    + '#in-root .chip{display:inline-block;font-size:11.5px;color:var(--mute);background:var(--surface2);border-radius:6px;padding:2px 8px;margin-top:8px}'
    + '#in-root .chip.rev{color:var(--amber);background:var(--ambbg);font-weight:600}'
    + '#in-root .rows div{display:flex;justify-content:space-between;border-top:1px solid var(--line);padding:10px 0;font-size:13px}'
    + '#in-root .limits{margin-top:56px;padding-top:16px;border-top:1px solid var(--line);font-size:12px;color:var(--mute)} #in-root .limits div{margin:2px 0}'
    + '#in-root .absent{padding:60px 0;font-size:18px}'
    + '#drawer .in-dr h3{margin:.2em 0 0;font-size:22px} #drawer .in-dr .facts{display:grid;grid-template-columns:1fr 1fr;gap:18px 22px;margin-top:20px}'
    + '#drawer .in-dr .l{font-size:12px;color:var(--ink2)} #drawer .in-dr .v{font-size:17px;font-weight:500;margin-top:3px} #drawer .in-dr .s{font-size:11.5px;color:var(--muted)}'
    + '#drawer .in-dr .up{color:#5b9dff} #drawer .in-dr .down{color:#ff8a3d} #drawer .in-dr .amb{color:#f2c94c} #drawer .in-dr h4{margin:26px 0 6px;font-size:13px}'
    + '#app>div{min-width:0} #in-root{min-width:0}'
    + '#in-root .key svg{display:block;margin-top:12px;width:100%;height:34px} #in-root .key .pl{display:flex;justify-content:space-between;font-size:11.5px;margin-top:8px;color:var(--mute)}'
    + ''
    + '#in-root .two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:56px}'
    + '#in-root .crowd{display:grid;grid-template-columns:64px 1fr 72px;gap:8px 12px;align-items:center;font-size:13px}'
    + '#in-root .crowd .cn{font-weight:600;cursor:pointer} #in-root .crowd .bar{height:6px;background:var(--surface2);border-radius:3px;position:relative}'
    + '#in-root .crowd .bar i{position:absolute;top:0;height:6px;border-radius:3px} #in-root .crowd .mid{position:absolute;left:50%;top:-3px;width:1px;height:12px;background:var(--faint)}'
    + '#in-root .crowd .r{text-align:right;white-space:nowrap}'
    + '#in-root .liq{display:flex;align-items:stretch;gap:2px;height:120px} #in-root .liq .col{flex:1;display:flex;flex-direction:column}'
    + '#in-root .liq .tp,#in-root .liq .bt{flex:1;display:flex} #in-root .liq .tp{align-items:flex-end;border-bottom:1px solid var(--line)} #in-root .liq .bt{align-items:flex-start}'
    + '#in-root .liq i{display:block;width:100%;border-radius:2px} #in-root .liq .nd{flex:1;display:flex;align-items:center;justify-content:center;color:var(--faint);font-size:9px}'
    + '#in-root .liq.sm{height:64px} #in-root .hl{list-style:none;margin:18px 0 0;padding:0;max-width:980px} #in-root .hl li{display:grid;grid-template-columns:130px 1fr;gap:12px;align-items:baseline;padding:6px 0;font-size:15px;line-height:1.45;border-top:1px solid var(--line)}'
    + '#in-root .hl li b{font-size:11px;font-weight:600;letter-spacing:.4px;text-transform:uppercase;color:var(--mute)}'
    + '#in-root .h24{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:28px 40px}'
    + '#in-root .so div{padding:6px 0;border-top:1px solid var(--line);font-size:13px}'
    + '#in-root .axis{display:flex;justify-content:space-between;font-size:11px;color:var(--faint);margin-top:6px}'
    + '#in-root .legend{display:flex;gap:16px;font-size:12px;color:var(--mute);margin-bottom:12px;flex-wrap:wrap}'
    + '#in-root .tops{margin-top:18px;display:grid;grid-template-columns:64px 1fr;gap:6px 12px;font-size:13px;align-items:center} #in-root .tops .cn{font-weight:600;cursor:pointer}'
    + '@media (max-width:900px){#in-root .keys{grid-template-columns:1fr 1fr} #in-root .key{padding-left:20px;border-left:1px solid var(--line)} #in-root .key:nth-child(odd){padding-left:0;border-left:0}}'
    // V2.92 (Scribe, 9 Dec 2026; "Maybe what you should do is improve the style of the dashboard. Now I cannot unsee that it
    // looks too plain"): The Project's designed look (V2.79/V2.88) for the Last hour: the same palette, a hero card, cards for the key
    // numbers and each section, eyebrow labels in blue, titles with a coloured mark. Drawing only; no value changes.
    + '#in-root{--bg:#0e1116;--surface:#151a21;--surface2:#1a2029;--line:rgba(255,255,255,.065);--ink:#eef2f7;--mute:#8b95a3;--faint:#606a78;--up:#7fb3ff}'
    + '#in-root .ptitle{margin:44px 0 18px} #in-root .ptitle:first-child{margin-top:8px} #in-root .ptitle .ey{font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;color:#7fb3ff;font-weight:600}'
    + '#in-root .ptitle h1{font-size:30px;font-weight:650;letter-spacing:-.7px;margin:6px 0 4px} #in-root .ptitle .mute{font-size:13.5px}'
    + '#in-root .hero{position:relative;overflow:hidden;border-radius:20px;padding:30px 34px 22px;margin-top:22px;background:radial-gradient(120% 140% at 0% 0%,#22345a 0%,#141c2e 45%,#0f141f 100%);border:1px solid rgba(255,255,255,.07)}'
    + '#in-root .hero:after{content:"";position:absolute;right:-80px;top:-80px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,rgba(79,176,255,.22),transparent 70%);pointer-events:none}'
    + '#in-root .hero>*{position:relative;z-index:1} #in-root .hero .eyebrow{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:#7fb3ff;font-weight:600}'
    + '#in-root .hero .verdict{font-size:30px;font-weight:650;letter-spacing:-.7px;line-height:1.22}'
    + '#in-root .hero .hl{margin-top:20px} #in-root .hero .hl li{border-top:1px solid rgba(255,255,255,.08);font-size:14.5px} #in-root .hero .hl li b{color:#7fb3ff}'
    + '#in-root .keys{gap:14px;border-top:0;margin-top:16px;grid-template-columns:repeat(4,1fr)} @media (max-width:900px){#in-root .keys{grid-template-columns:1fr 1fr}}'
    + '#in-root .key,#in-root .key:nth-child(4n+1),#in-root .key:nth-child(odd){padding:18px 20px;border:1px solid var(--line);border-radius:16px;background:linear-gradient(170deg,var(--surface2),var(--surface))}'
    + '#in-root .key .lbl{font-size:11px;letter-spacing:.1em;text-transform:uppercase;font-weight:600;color:var(--mute)} #in-root .key .v{font-size:26px;font-weight:600}'
    + '#in-root section{margin-top:18px;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:22px 24px}'
    + '#in-root .sh h2{font-size:18px;font-weight:650;letter-spacing:-.2px;display:flex;align-items:center;gap:10px} #in-root .sh h2:before{content:"";width:4px;height:18px;border-radius:2px;background:linear-gradient(#7fb3ff,#6fd3a8)}'
    + '#in-root th{background:var(--surface)} #in-root .limits{border-top:0;margin-top:26px}'
    + '#in-root #dash-hour-body>div:first-child{border-radius:16px;overflow:hidden}'
    + '@media (max-width:700px){#in-root{padding:20px 16px 48px;margin:-1.2em -1em} #in-root .verdict{font-size:22px} #in-root .keys{grid-template-columns:1fr} #in-root .hero{padding:22px 18px} #in-root .hero .verdict{font-size:22px}}';
  function icss() { if (!document.getElementById('in-css')) { var s = el('style'); s.id = 'in-css'; s.textContent = ICSS; document.head.append(s); } }
  function sym(c) { return c.dir === 'up' ? '▲ ' : c.dir === 'down' ? '▼ ' : ''; }
  function valEl(tag, c, cls) {                                       // a printed value: its direction symbol and colour, or the reason word
    var e = el(tag, (cls || '') + (c.missing ? ' mute' : c.dir ? ' ' + c.dir : ''), (c.missing ? '' : sym(c)) + c.text); return e;
  }
  function bandEl(c) {
    if (!c.band) return null;
    var e = el('span', 'bw' + (c.unusual ? ' amb' : ''), (c.unusual ? '◆ ' : '') + c.band); return e;
  }
  function segBtns(items, onKey, cb) {
    var s = el('div', 'seg');
    items.forEach(function (it) {
      var b = el('button', it[0] === onKey ? 'on' : null, it[1]);
      if (it[2]) { b.disabled = true; b.title = it[2]; } else b.onclick = function () { cb(it[0]); };
      s.append(b);
    });
    return s;
  }
  function topbar(p, root, m) {
    var I = p.intel || {}, D = I.data || {};
    var t = el('div', 'top'), br = el('div', 'brand');
    if (VIEW.view === 'v4' || VIEW.view === 'hour') br.style.display = 'none';                  // the V4 page carries its own title, day and coin picker
    br.append(el('h1', null, VIEW.view === 'health' ? 'Run health' : 'Market Intelligence' + (VIEW.view === 'market' ? ' (previous version)' : '')));
    var fr = el('div', 'fresh');
    if (I.day) { fr.append(el('span', null, '● day ' + F.dayWord(I.day) + ' (UTC)')); fr.append(el('span', null, Object.keys(D.coins || {}).length + ' coins')); }
    br.append(fr); t.append(br);
    var c = el('div', 'ctrls');
    if (VIEW.view === 'market') c.append(segBtns([['24h', '24h'], ['7d', '7d', 'Unavailable: not in this version'], ['30d', '30d', 'Unavailable: not in this version']], '24h', function () {}));
    if (VIEW.view === 'hour' || VIEW.view === 'v4') {                  // V2.76: one page; the buttons scroll to its two parts
      t.style.cssText = 'position:sticky;top:0;z-index:5;background:var(--bg);padding:8px 0';
      c.append(segBtns([['hour', 'Last hour'], ['v4', 'Last day']], '', function (k) { var e = document.getElementById(k === 'v4' ? 'dash-day' : 'dash-hour'); if (e) e.scrollIntoView({ behavior: 'smooth', block: 'start' }); }));
    } else c.append(segBtns([['hour', 'Last hour'], ['v4', 'Last day']], VIEW.view,   // V2.75: Run health and Previous version off the bar (still at ?view=health and ?v=3)
      function (k) {
      VIEW.view = k; try { history.replaceState(null, '', '/dashboard/' + (k === 'v4' ? '?view=day' : '')); } catch (e) { /* */ }
      render(p, m);
    }));
    if (VIEW.view === 'market') c.append(segBtns([['light', VIEW.light ? 'Dark' : 'Light']], '', function () { VIEW.light = !VIEW.light; render(p, m); }));
    t.append(c); root.append(t);
  }
  function tile(g, label, c, sub) {
    var k = el('div', 'key'); k.append(el('div', 'lbl', label)); k.append(valEl('div', c, 'v'));
    var s = el('div', 'sub'); if (sub) s.append(sub); k.append(s); g.append(k);
  }
  function mcell(D, key) { var x = (D.market || {})[key]; return F.cell(key, x ? { value: x.value, reason: x.reason } : undefined); }
  function how(D, key) { var x = (D.market || {})[key]; return x && x.how ? x.how : ''; }
  var LASTH = [];
  function spark(vals, hot) {                                         // V2.27 (R5): the kit's spark line (was drawn here): the days, the newest as a dot
    return U2C.spark(vals, { hot: hot, why: (vals || []).length + ' days, oldest first, as the intel files store them' });
  }
  function series(H, key, coin) { return (H || []).map(function (d) { return coin ? ((d.coins || {})[coin] || {})[key] : (d.market || {})[key]; }); }
  function keyTile(g, label, valNode, sub, vals, H) {
    var k = el('div', 'key'); k.append(el('div', 'lbl', label)); k.append(valNode);
    var s = el('div', 'sub'); if (sub) s.append(sub); k.append(s);
    if (vals) { k.append(spark(vals)); var pl = el('div', 'pl'); pl.append(el('span', null, 'last ' + vals.length + ' days'), el('span', null, (H && H.length) ? F.dayWord(H[0].day).replace(/ 20\d\d$/, '') + ' to ' + F.dayWord(H[H.length - 1].day).replace(/ 20\d\d$/, '') : '')); k.append(pl); }
    g.append(k);
  }
  function keys(D, w, H) {
    var g = el('div', 'keys');
    var fb = mcell(D, 'FUND_BN'), fz = mcell(D, 'FUND_Z'), oi = mcell(D, 'OI_CHG');
    var sub = el('span'); sub.append(el('span', null, (fz.missing ? 'z ' + fz.text : fz.text + ' z vs own 30 days') + ' · OI '), valEl('span', oi));
    keyTile(g, 'Funding · Binance, now', valEl('div', fb, 'v'), sub, series(H, 'FUND_BN'), H);
    var lv = el('div', 'v'), ll = mcell(D, 'LIQ_LONG'), ls = mcell(D, 'LIQ_SHORT'); lv.style.cssText = 'font-size:20px;white-space:nowrap;margin-top:12px';
    lv.append(el('span', ll.missing ? 'mute' : 'down', (ll.missing ? '' : '▼ ') + ll.text), el('span', 'mute', ' / '), el('span', ls.missing ? 'mute' : 'up', (ls.missing ? '' : '▲ ') + ls.text));
    keyTile(g, 'Liquidations · the day', lv, el('span', null, 'longs / shorts · Binance, sampled'), series(H, 'LIQ_LONG'), H);
    keyTile(g, 'Volatility · last 24 h', valEl('div', mcell(D, 'VOL'), 'v'), el('span', null, 'realised, not annualised · ' + how(D, 'VOL')), series(H, 'VOL'), H);
    var up = mcell(D, 'UP'), rt = mcell(D, 'RET'), bs = el('span'); bs.append(el('span', null, 'of coins up · median coin '), valEl('span', rt));
    keyTile(g, 'Breadth · last 24 h', valEl('div', up, 'v'), bs, series(H, 'UP'), H);
    w.append(g);
  }
  function leverage(D, w, H) {                                        // the mockup's "Who is leveraged, and where it broke"
    var s = el('section'), h = el('div', 'sh'), hd = el('div');
    hd.append(el('h2', null, 'Who is leveraged, and where it broke'), el('p', null, 'Funding by coin against its own 30 days, and the liquidations of the day by hour.'));
    h.append(hd); s.append(h);
    var two = el('div', 'two'), left = el('div'), right = el('div'), rows = coinList(D);
    var fz = function (x) { return (x.r.FUND_Z || {}).value; };
    [['Most crowded longs · funding z vs own 30 days', rows.filter(function (x) { return fz(x) > 0; }), -1, 'up', '▲ '],
     ['Most crowded shorts', rows.filter(function (x) { return fz(x) < 0; }), 1, 'down', '▼ ']].forEach(function (g) {
      left.append(el('div', 'subh', g[0]));
      var c = el('div', 'crowd'), got = F.order(g[1], fz, g[2]).slice(0, 4);
      if (!got.length) c.append(el('span', 'mute', 'none'), el('span'), el('span'));
      var tall = F.barHeights(got.map(fz).concat([3]));                 // the bar's full half is 3 z, or the biggest value when larger
      got.forEach(function (x, i) {
        var n = el('span', 'cn', x.coin); n.onclick = function () { drawerFor(D, x.coin); };
        var bar = U2C.meter({ kind: 'signed', f: tall[i], side: g[3], cls: { track: 'bar', mid: 'mid' } });   // V2.29: the kit's bar
        var fl = F.cell('FUND_BN', x.r.FUND_BN), cz = F.cell('FUND_Z', x.r.FUND_Z);
        var rv = el('span', 'r'); if (fl.unusual) rv.append(el('span', 'amb', '◆ ')); rv.append(el('span', g[3], g[4] + cz.text));
        c.append(n, bar, rv);
      });
      left.append(c);
    });
    left.append(el('div', 'subh', 'Long or short account ratio'), el('span', 'chip', 'Unavailable'));
    var lg = el('div', 'legend'); lg.append(el('span', 'down', '▼ Longs liquidated (price fell)'), el('span', 'up', '▲ Shorts liquidated (price rose)'));
    right.append(lg);
    var L = ((D.market || {}).LIQ_LONG_H || {}).value, S = ((D.market || {}).LIQ_SHORT_H || {}).value;
    if (Array.isArray(L) && Array.isArray(S) && L.length === 24 && S.length === 24) {
      var hs = F.barHeights(L.concat(S)), cols = [];
      for (var hr = 0; hr < 24; hr++) {           // V2.29: the kit's columns, shorts rising (money), longs hanging (bleed)
        cols.push({ tip: (hr < 10 ? '0' : '') + hr + ':00 UTC · longs ' + (L[hr] == null ? 'No data' : F.usd(L[hr])) + ' · shorts ' + (S[hr] == null ? 'No data' : F.usd(S[hr])),
                    halves: [{ f: hs[24 + hr], role: 'money' }, { f: hs[hr], role: 'bleed' }] });
      }
      right.append(U2C.columns({ cls: { wrap: 'liq', col: 'col', half: 'h' }, cols: cols }));
      var ax = el('div', 'axis'); ['00:00', '06:00', '12:00', '18:00', '24:00 UTC'].forEach(function (t) { ax.append(el('span', null, t)); }); right.append(ax);
    } else right.append(el('span', 'chip', 'Unavailable'));
    right.append(el('div', 'subh', 'Most liquidated coins · by long liquidations'));
    var tops = el('div', 'tops');
    F.order(rows, function (x) { return (x.r.LIQ_LONG || {}).value; }, -1).slice(0, 5).forEach(function (x) {
      var n = el('span', 'cn', x.coin); n.onclick = function () { drawerFor(D, x.coin); };
      var a = F.cell('LIQ_LONG', x.r.LIQ_LONG), b = F.cell('LIQ_SHORT', x.r.LIQ_SHORT), v = el('span');
      v.append(el('span', a.missing ? 'mute' : 'down', (a.missing ? '' : '▼ ') + a.text), el('span', 'mute', ' / '), el('span', b.missing ? 'mute' : 'up', (b.missing ? '' : '▲ ') + b.text));
      tops.append(n, v);
    });
    right.append(tops);
    two.append(left, right); s.append(two); w.append(s);
  }
  function coinList(D) { var C = D.coins || {}; return Object.keys(C).sort().map(function (k) { return { coin: k, r: C[k] || {} }; }); }
  function pressure(D, w, m) {
    var s = el('section'), h = el('div', 'sh'), hd = el('div');
    hd.append(el('h2', null, 'What is unusual'), el('p', null, 'Each coin against its own last 14 days. ◆ marks the top or bottom 5 percent. Funding is not a position count.'));
    h.append(hd); s.append(h);
    var grid = el('div', 'three'), rows = coinList(D);
    [['VOL', 'Volatility'], ['FUND_BN', 'Funding'], ['COST', 'Cost to buy']].forEach(function (kv) {
      var col = el('div');
      [['high', 'Unusually high ' + kv[1].toLowerCase()], ['low', 'Unusually low ' + kv[1].toLowerCase()]].forEach(function (sd) {
        col.append(el('div', 'subh', sd[1]));
        var got = rows.filter(function (x) { var c = F.cell(kv[0], x.r[kv[0]]); return c.side === sd[0]; });
        got = F.order(got, function (x) { return (x.r[kv[0]] || {}).band; }, sd[0] === 'high' ? -1 : 1);
        var l = el('div', 'lst'), CAP = 8;
        if (!got.length) l.append(el('span', 'mute', 'none'), el('span'), el('span'));
        got.slice(0, CAP).forEach(function (x) {
          var c = F.cell(kv[0], x.r[kv[0]]), n = el('span', 'cn', x.coin); n.onclick = function () { drawerFor(D, x.coin); };
          l.append(n, el('span', null, c.text), el('span', 'amb', '◆ ' + c.band));
        });
        col.append(l);
        if (got.length > CAP) col.append(el('div', 'code', 'and ' + (got.length - CAP) + ' more: see Coins, Unusual'));
      });
      grid.append(col);
    });
    s.append(grid); w.append(s);
  }
  var COLS = [['RET', 'Return'], ['VOL', 'Volatility'], ['FUND_BN', 'Funding /h'], ['FUND_Z', 'Funding z'], ['OI_CHG', 'OI change'],
              ['LIQ', 'Liq long / short'], ['COST', 'Cost $10k']];
  function flags(r) { return ['VOL', 'FUND_BN', 'COST'].filter(function (k) { return F.cell(k, r[k]).unusual; }); }
  var FLAGW = { VOL: 'volatility', FUND_BN: 'funding', COST: 'cost' };
  function coinsTable(D, w, m, from) {
    var s = el('section'), h = el('div', 'sh'), hd = el('div');
    hd.append(el('h2', null, 'Coins'), el('p', null, 'Select a coin for its report.'));
    var tb = el('div', 'ctrls'), q = el('input', 'search'); q.placeholder = 'Filter coins'; q.value = VIEW.filter;
    tb.append(q, segBtns([['RET', 'Move'], ['FUND_Z', 'Funding'], ['LIQ_LONG', 'Liq'], ['UNUSUAL', 'Unusual']], VIEW.unusualOnly ? 'UNUSUAL' : VIEW.sort, function (k) {
      if (k === 'UNUSUAL') VIEW.unusualOnly = !VIEW.unusualOnly; else { VIEW.sort = k; VIEW.unusualOnly = false; }
      draw(); seg();
    }));
    h.append(hd, tb); s.append(h);
    var wrap = el('div', 'tblwrap'); wrap.id = 'in-coins'; s.append(wrap);
    var more = el('div', 'code'); s.append(more);
    function seg() { var on = VIEW.unusualOnly ? 'UNUSUAL' : VIEW.sort; Array.prototype.forEach.call(tb.querySelectorAll('.seg button'), function (b, i) { b.className = ['RET', 'FUND_Z', 'LIQ_LONG', 'UNUSUAL'][i] === on ? 'on' : ''; }); }
    function cellNode(k, r) {                                           // the page's drawing of a stored value: arrow and colour, its band
      var x = r._x, f = el('span');
      if (k === 'LIQ') {
        var a = F.cell('LIQ_LONG', x.r.LIQ_LONG), b = F.cell('LIQ_SHORT', x.r.LIQ_SHORT);
        f.append(el('span', a.missing ? 'mute' : 'down', (a.missing ? '' : '\u25bc ') + a.text), el('span', 'mute', ' / '), el('span', b.missing ? 'mute' : 'up', (b.missing ? '' : '\u25b2 ') + b.text));
        return f;
      }
      var c = F.cell(k, x.r[k]); f.append(valEl('span', c)); var be = bandEl(c); if (be) f.append(be); return f;
    }
    function draw() {                                                   // V2.22 (refactor R5): the kit's one table; the page keeps its filter and sort buttons
      wrap.innerHTML = '';
      var f = VIEW.filter.trim().toUpperCase();
      var rows = coinList(D).filter(function (x) { return (!f || x.coin.indexOf(f) >= 0) && (!VIEW.unusualOnly || flags(x.r).length); });
      var spec = { read_from: from || 'the intelligence file of day ' + D.day, maxH: 0,
        sortKey: VIEW.sort === 'LIQ_LONG' ? 'LIQ' : VIEW.sort, sortDir: -1,
        columns: [{ key: 'coin', name: 'Coin' }].concat(COLS.map(function (cc) {
          return { key: cc[0], name: cc[1], kind: 'number', node: (function (k) { return function (r) { return cellNode(k, r); }; })(cc[0]) };
        })).concat([{ key: 'flag', name: 'Flag', cell_class: function (r) { return r._flag ? 'flag' : 'mute'; } }]),
        rows: INTEL_FMT.coinRows(rows, COLS.map(function (cc) { return cc[0]; }), ['VOL', 'FUND_BN', 'COST'], FLAGW),
        on_row: function (r) { drawerFor(D, r.coin); } };
      U2C.table(wrap, spec);
      more.textContent = rows.length + ' of ' + Object.keys(D.coins || {}).length + ' coins shown · bands compare each coin with its own last 14 days';
    }
    q.oninput = function () { VIEW.filter = q.value; draw(); };
    draw(); w.append(s);
  }
  function drawerFor(D, coin) {
    var r = (D.coins || {})[coin] || {};
    U2.drawer.open(function (d) {
      var x = el('div', 'in-dr'); x.append(el('h3', null, coin), el('div', 'src', 'Last 24 h · day ' + F.dayWord(D.day)));
      x.append(el('p', null, 'Read this coin\'s return beside its funding, open interest, liquidations and trading cost. The readings describe the move; they do not identify its cause.'));
      var g = el('div', 'facts');
      ['RET', 'VOL', 'FUND_BN', 'FUND_Z', 'OI_CHG', 'LIQ_LONG', 'LIQ_SHORT', 'COST'].forEach(function (k) {
        var c = F.cell(k, r[k]), f = el('div');
        f.append(el('div', 'l', F.NAMES[k]));
        var v = el('div', 'v' + (c.missing ? '' : k === 'LIQ_LONG' ? ' down' : k === 'LIQ_SHORT' ? ' up' : c.dir ? ' ' + c.dir : ''),
          (c.missing ? '' : k === 'LIQ_LONG' ? '▼ ' : k === 'LIQ_SHORT' ? '▲ ' : sym(c)) + c.text);
        f.append(v);
        var sub = [];
        if (c.band) sub.push((c.unusual ? '◆ ' : '') + (r[k] && r[k].band_word ? (r[k].band_word.slice(-7) === ', minus' ? c.bandLong + ', last 14 days' : c.band + ' of own 14 days') : c.band));
        if (r[k] && !c.missing) sub.push(r[k].minute == null ? 'whole day' : 'as of ' + F.minute(r[k].minute));
        if (sub.length) f.append(el('div', 's' + (c.unusual ? ' amb' : ''), sub.join(' · ')));
        var hv = series(LASTH, k, coin); if (hv.some(function (v) { return typeof v === 'number'; })) { var sp = spark(hv); sp.style.cssText = 'display:block;width:100%;height:22px;margin-top:6px'; f.append(sp); }
        g.append(f);
      });
      x.append(g);
      x.append(el('h4', null, 'Why it moved'), el('div', 's', 'Unavailable'));
      x.append(el('h4', null, 'Our alarms on ' + coin), el('div', 's', 'Unavailable'));
      d.append(x);
    });
  }
  function lower(D, w) {
    var s = el('section'), g = el('div', 'three');
    var a = el('div'); a.append(el('div', 'sh')); a.firstChild.append((function () { var h = el('div'); h.append(el('h2', null, 'Coming up'), el('p', null, 'Next 7 days.')); return h; })());
    a.append(el('span', 'chip', 'Unavailable'));
    var b = el('div'), bh = el('div', 'sh'), bd = el('div'); bd.append(el('h2', null, 'Our alarms today'), el('p', null, 'Every alarm on the chart: the Live page.')); bh.append(bd); b.append(bh);
    var al = el('a', null, 'Open the Live page →'); al.href = '/live/'; b.append(al);
    var c = el('div'), ch = el('div', 'sh'), cd = el('div'); cd.append(el('h2', null, 'Strategies'), el('p', null, 'Graded after cost.')); ch.append(cd); c.append(ch);
    c.append(el('span', 'chip rev', '◆ NOT REVIEWED'));
    var rows = el('div', 'rows'), gw = F.reasonWord('NOT_GRADED');            // V1: grades are not supplied yet
    ['24 h', '7 d', '30 d'].forEach(function (x) { var r = el('div'); r.append(el('span', null, x), el('span', 'mute', gw)); rows.append(r); });
    c.append(rows);
    g.append(a, b, c); s.append(g); w.append(s);
    var s2 = el('section'), h2 = el('div', 'sh'), hd = el('div');
    hd.append(el('h2', null, 'Is the move built to last?'), el('p', null, 'Demand, supply and participation help investors judge whether a move can last.'));
    h2.append(hd); s2.append(h2);
    var g2 = el('div', 'three');
    [['Spot demand', 'Are spot buyers confirming the move? Spot and perpetual flow, with ETF demand where relevant.'],
     ['Supply ahead', 'What unlocks next, how much circulating supply changes, and who receives it.'],
     ['Participation', 'Is strength broadening beyond Bitcoin? Sectors, relative performance and concentration.']].forEach(function (x) {
      var d = el('div'); d.append(el('div', null, x[0]), el('div', 'mute', x[1]), el('span', 'chip', 'Unavailable')); g2.append(d);
    });
    s2.append(g2); w.append(s2);
  }

  /* LAST HOUR (V2.71): the newest closed hour of the live layer, as stored, from /api/dashboard/ p.lasthour. Printing only: % to words,
     the "unusual" mark the reader set (position 90+ or 10-), dollars the reader made from the stored bp and open interest. */
  var LH = (function () {
    function num(v) { return typeof v === 'number' && isFinite(v); }
    function pct(v, d) { if (!num(v)) return null; var s = Math.abs(v).toFixed(d == null ? 2 : d); return (Number(s) === 0 ? '' : v > 0 ? '+' : '−') + s + '%'; }
    function bal(v) { if (!num(v)) return null; var s = Math.abs(v * 100).toFixed(0); return (Number(s) === 0 ? '' : v > 0 ? '+' : '−') + s + '%'; }
    function usd(v) { if (!num(v)) return null; var a = Math.abs(v); return '$' + (a >= 1e6 ? (a / 1e6).toFixed(1) + 'M' : a >= 1e3 ? Math.round(a / 1e3) + 'k' : Math.round(a)); }
    function hm(us) { var d = new Date(us / 1000); return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: false }); }
    function cls(v) { return !num(v) || v === 0 ? '' : v > 0 ? 'up' : 'down'; }
    return { num: num, pct: pct, bal: bal, usd: usd, hm: hm, cls: cls };
  })();
  function lhCell(td, x, text, dirCls) {
    var s = el('span', dirCls || '', text == null ? '—' : text); td.append(s);
    var sub = [];
    if (x && LH.num(x.position)) sub.push((x.unusual ? '◆ ' : '') + Math.round(x.position) + ' of 100');
    if (x && !LH.num(x.value) && x.reason) sub.push(x.reason);
    if (sub.length) td.append(el('span', 'bw' + (x && x.unusual ? ' amb' : ''), sub.join(' · ')));
    if (x && x.unusual) td.title = 'unusual for this coin: its own past puts this hour at ' + Math.round(x.position) + ' of 100';
  }
  var SKY = null, SKY_ON = true;
  function skyBox(w, L) {                                             // V2.73: the market sky above the Last hour, kept across redraws, with its own hide button
    if (!SKY) {
      SKY = el('div'); var bar = el('div'), btn = el('button', null, ''), box = el('div');
      bar.style.cssText = 'display:flex;justify-content:flex-end;margin:6px 0 0'; btn.style.cssText = 'background:none;border:0;color:var(--mute);font:500 12px inherit;font-family:inherit;cursor:pointer';
      try { SKY_ON = localStorage.getItem('u2-dash-sky') !== 'off'; } catch (e) { }
      btn.textContent = SKY_ON ? 'Hide the sky' : 'Show the sky'; box.hidden = !SKY_ON; box.style.marginTop = '14px';
      btn.addEventListener('click', function () { SKY_ON = !SKY_ON; box.hidden = !SKY_ON; btn.textContent = SKY_ON ? 'Hide the sky' : 'Show the sky'; try { localStorage.setItem('u2-dash-sky', SKY_ON ? 'on' : 'off'); } catch (e) { } });
      bar.append(btn); SKY.append(box, bar); SKY.box = box;
    }
    w.append(SKY);
    function go() { try { window.U2S.update(SKY.box, L); } catch (e) { } }
    if (window.U2S) go();
    else if (!document.getElementById('u2-dashfloor')) { var sc = document.createElement('script'); sc.id = 'u2-dashfloor'; sc.src = '/static/dashfloor.js'; sc.onload = go; document.body.append(sc); }
  }
  function secHead(w, title, sub) { var s = el('section'), h = el('div', 'sh'), d = el('div'); d.append(el('h2', null, title), el('p', null, sub)); h.append(d); s.append(h); w.append(s); return s; }
  function signedCols(vals, tip) {                                     // V2.74: one column an hour, up rising (money), down hanging (bleed), no value = '·'
    var mx = Math.max.apply(null, vals.map(function (v) { return LH.num(v) ? Math.abs(v) : 0; }).concat([1e-9]));
    return vals.map(function (v, i) { var f = LH.num(v) ? Math.abs(v) / mx : null;
      return { tip: tip(i, v), halves: [{ f: f === null ? null : v > 0 ? f : 0, role: 'money' }, { f: f === null ? null : v < 0 ? f : 0, role: 'bleed' }] }; });
  }
  function day24(L, w) {                                               // V2.74: the 24 closed hours to this one, from each hour's own stored last minute
    var Hs = L.history || []; if (!Hs.length) return;
    var s = secHead(w, 'The last 24 hours, hour by hour', 'Each column is one closed hour, the newest on the right; hover a column for its numbers. A dot is an hour with no stored file.');
    var g = el('div', 'h24'), hm = function (i) { return LH.hm(Hs[i].hour_us) + '–' + LH.hm(Hs[i].hour_us + 3600e6); };
    function chart(title, cols) {
      var b = el('div'); b.append(el('div', 'subh', title), U2C.columns({ cls: { wrap: 'liq sm', col: 'col', half: 'h' }, cols: cols }));
      var ax = el('div', 'axis'); [0, 6, 12, 18, Hs.length - 1].forEach(function (i) { if (Hs[i]) ax.append(el('span', null, LH.hm(Hs[i].hour_us))); }); b.append(ax); g.append(b);
    }
    chart('BTC move', signedCols(Hs.map(function (x) { return x.btc; }), function (i, v) { return hm(i) + ' · BTC ' + (LH.pct(v) || (Hs[i].missing ? 'no stored hour' : 'the live layer stored no value (' + (Hs[i].btc_reason || '?') + ')')); }));
    chart('Middle coin move', signedCols(Hs.map(function (x) { return x.median; }), function (i, v) { return hm(i) + ' · middle coin ' + (LH.pct(v) || 'no data'); }));
    chart('Open interest, all coins', signedCols(Hs.map(function (x) { return x.oi; }), function (i, v) { return hm(i) + ' · open interest ' + (LH.pct(v) || 'no data'); }));
    var lq = Hs.map(function (x) { return [x.liq_short, x.liq_long]; }), mx = Math.max.apply(null, lq.map(function (a) { return Math.max(a[0] || 0, a[1] || 0); }).concat([1]));
    chart('Liquidations · ▲ shorts forced · ▼ longs forced', lq.map(function (a, i) {
      return { tip: hm(i) + ' · shorts ' + (LH.usd(a[0]) || 'no data') + ' · longs ' + (LH.usd(a[1]) || 'no data'),
               halves: [{ f: LH.num(a[0]) ? a[0] / mx : null, role: 'money' }, { f: LH.num(a[1]) ? a[1] / mx : null, role: 'bleed' }] }; }));
    s.append(g);
  }
  function standOut(L, w) {                                            // V2.74: every coin with a reading unusual against its own past, most extreme first
    var S = L.standouts || [];
    var s = secHead(w, 'What stands out', S.length ? S.length + ' coins with a reading in the top or bottom 10% of their own past, most extreme first.' : 'No coin had a reading in the top or bottom 10% of its own past this hour.');
    var b = el('div', 'so'); S.forEach(function (x) { var d = el('div'); d.append(el('span', 'amb', '◆ '), el('b', null, x.coin), document.createTextNode(x.line.slice(x.coin.length))); b.append(d); }); s.append(b);
  }
  function nextHours(L, w) {                                           // V2.74: what is ahead: the calendar's next 24 h and where funding is most stretched
    var X = L.next || [], M = L.market || {}, mv = function (k) { return (M[k] || {}).value; }, mt = function (k) { return (M[k] || {}).text; };
    var s = secHead(w, 'Next hours', 'Scheduled events in the next 24 hours (the news calendar), and the coins paying the most and least funding now.');
    var b = el('div', 'so');
    if (!X.length) b.append(el('div', 'mute', 'Nothing on the calendar in the next 24 hours.'));
    X.forEach(function (e) { var d = el('div'), hrs = (e.time_utc / 1e6 - Date.now() / 1e3) / 3600;
      d.append(el('span', e.impact === 'P1' ? 'amb' : 'mute', (e.impact || '') + ' '), el('b', null, new Date(e.time_utc / 1000).toLocaleString([], { weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false })),
               el('span', 'mute', ' (in ' + (hrs < 1 ? Math.max(0, Math.round(hrs * 60)) + ' min' : hrs.toFixed(1) + ' h') + ') · '), document.createTextNode(e.name || '')); b.append(d); });
    if (mt('mr_fund_max_coin')) {
      var f = function (v) { return LH.pct(LH.num(v) ? v * 100 : null, 4); }, d = el('div');
      d.append(el('b', null, 'Funding '), document.createTextNode('highest ' + mt('mr_fund_max_coin') + ' ' + f(mv('mr_fund_max_value')) + ' (longs pay), lowest ' + mt('mr_fund_min_coin') + ' ' + f(mv('mr_fund_min_value')) + ' (shorts pay), per funding period.'));
      b.append(d);
    }
    s.append(b);
  }
  function lastHour(p, w) {
    var L = p.lasthour || {};
    if (L.word || !L.coins) { w.append(el('div', 'absent mute', 'The last hour is unavailable right now.')); w.append(el('div', 'code', (L.word || '') + ': ' + (L.why || '') + ' · ' + (L.read_from || ''))); return; }
    skyBox(w, L);                                                      // V2.73: the market sky, static/dashfloor.js
    var M = L.market || {}, mv = function (k) { return (M[k] || {}).value; }, mt = function (k) { return (M[k] || {}).text; };
    var hero = el('div', 'hero'); hero.append(el('div', 'eyebrow', 'The 60 minutes to ' + LH.hm(L.as_of_us) + ' your time (the live layer\'s last stored minute of that hour)'));
    var B = (L.coins.BTC || {}).move || {};
    var line = 'BTC ' + (LH.pct(B.value) || 'unavailable') + '. ' + (LH.num(mv('mr_hour_n_up')) ? mv('mr_hour_n_up') + ' coins up, ' + mv('mr_hour_n_down') + ' down, the middle coin ' + LH.pct(mv('mr_hour_median')) + '.' : '');
    var HL = L.headlines || [];                                        // V2.74: headlines on the market and what stands out, words from the reader
    hero.append(el('p', 'verdict', HL.length ? HL[0].text : line));
    var KW = { market: 'Market', flow: 'Who moved it', liq: 'Liquidations', leaders: 'Leaders', standout: 'Stands out', funding: 'Funding', next: 'Next' };
    if (HL.length > 1) {
      var ul = el('ul', 'hl');
      HL.slice(1).forEach(function (h) { var li = el('li', h.kind === 'standout' ? 'amb' : null); li.append(el('b', null, (h.kind === 'standout' ? '◆ ' : '') + (KW[h.kind] || h.kind)), document.createTextNode(h.kind === 'standout' ? h.text.replace(/^Stands out: /, '') : h.kind === 'next' && h.at_us ? h.name + ', ' + new Date(h.at_us / 1000).toLocaleString([], { weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false }) + ' your time' + (h.more > 0 ? ' (' + h.more + ' more in the next 24 h)' : '') + '.' : h.text)); ul.append(li); });
      hero.append(ul);
    }
    w.append(hero);
    var g = el('div', 'keys');
    tile(g, 'Biggest mover', { text: (mt('mr_hour_max_coin') || '—') + ' ' + (LH.pct(mv('mr_hour_max_value')) || ''), dir: LH.cls(mv('mr_hour_max_value')) }, 'among ' + (mv('mr_hour_n') || '?') + ' coins');
    tile(g, 'Weakest', { text: (mt('mr_hour_min_coin') || '—') + ' ' + (LH.pct(mv('mr_hour_min_value')) || ''), dir: LH.cls(mv('mr_hour_min_value')) }, 'among ' + (mv('mr_hour_n') || '?') + ' coins');
    tile(g, 'Open interest, all coins', { text: LH.pct(mv('mkt_oi_chg_1h')) || '—', dir: LH.cls(mv('mkt_oi_chg_1h')) }, 'change over the hour');
    tile(g, 'Funding, middle coin', { text: LH.pct(LH.num(mv('mr_fund_median')) ? mv('mr_fund_median') * 100 : null, 4) || '—', dir: LH.cls(mv('mr_fund_median')) },
      (mv('mr_fund_n_up') || 0) + ' coins up, ' + (mv('mr_fund_n_down') || 0) + ' down · highest ' + (mt('mr_fund_max_coin') || '?') + ' ' + (LH.pct(LH.num(mv('mr_fund_max_value')) ? mv('mr_fund_max_value') * 100 : null, 4) || '') + ', lowest ' + (mt('mr_fund_min_coin') || '?') + ' ' + (LH.pct(LH.num(mv('mr_fund_min_value')) ? mv('mr_fund_min_value') * 100 : null, 4) || ''));
    w.append(g);
    day24(L, w); standOut(L, w);
    var s = el('section'), sh = el('div', 'sh'), sd = el('div');
    sd.append(el('h2', null, 'Coins in the hour'), el('p', null, 'Your five coins first, then the hour\'s biggest movers either way. ◆ = unusual for that coin against its own past.'));
    sh.append(sd); s.append(sh);
    var names = Object.keys(L.coins), focus = (L.focus || []).filter(function (c) { return L.coins[c]; });
    var rest = names.filter(function (c) { return focus.indexOf(c) < 0 && LH.num(((L.coins[c] || {}).move || {}).value); })
      .sort(function (a, b) { return Math.abs(L.coins[b].move.value) - Math.abs(L.coins[a].move.value); }).slice(0, 10);
    function nodeOf(key, text, dirCls) {                              // the page's own drawing of a stored value: the value, its colour, its place in the coin's past
      return function (row) { var x = row._r[key], d = el('span'); lhCell(d, x, text(x), dirCls(x)); return d; };
    }
    var rows = focus.concat(rest).map(function (c, i) {
      var r = L.coins[c];
      return { coin: c + (i < focus.length ? '' : ' ·'), move: r.move.value, oi: r.oi.value, taker: r.taker.value, liq_long: r.liq_long.usd, liq_short: r.liq_short.usd, _r: r };
    });
    var spec = { read_from: String((L.read_from || [])[0] || '').split('/').slice(-3).join('/'), maxH: 0,
      columns: [
        { key: 'coin', name: 'Coin', kind: 'text', head_title: 'your five coins first, then the 10 biggest movers of the hour either way (marked ·)' },
        { key: 'move', name: 'Move', kind: 'number', head_title: (L.how || {}).move, node: nodeOf('move', function (x) { return LH.pct(x.value); }, function (x) { return LH.cls(x.value); }) },
        { key: 'oi', name: 'Open interest', kind: 'number', head_title: (L.how || {}).oi, node: nodeOf('oi', function (x) { return LH.pct(x.value); }, function (x) { return LH.cls(x.value); }) },
        { key: 'taker', name: 'Takers', kind: 'number', head_title: (L.how || {}).taker, node: nodeOf('taker', function (x) { return LH.num(x.value) ? LH.bal(x.value) + (x.value >= 0 ? ' buying' : ' selling') : null; }, function (x) { return LH.cls(x.value); }) },
        { key: 'liq_long', name: 'Longs liquidated', kind: 'number', head_title: (L.how || {}).liq, node: nodeOf('liq_long', function (x) { return LH.usd(x.usd); }, function (x) { return x.usd > 0 ? 'down' : ''; }) },
        { key: 'liq_short', name: 'Shorts liquidated', kind: 'number', head_title: (L.how || {}).liq, node: nodeOf('liq_short', function (x) { return LH.usd(x.usd); }, function (x) { return x.usd > 0 ? 'up' : ''; }) }
      ],
      rows: rows };
    var host = el('div'); U2C.table(host, spec); s.append(host); w.append(s);
    nextHours(L, w);
    var N = L.news || {}, s2 = el('section'), h2 = el('div', 'sh'), d2 = el('div');
    d2.append(el('h2', null, 'News in the hour'), el('p', null, (N.total || 0) + ' P1 and P2 stories, P1 first.')); h2.append(d2); s2.append(h2);
    if (!(N.rows || []).length) s2.append(el('div', 'mute', 'No P1 or P2 story in this hour.'));
    (N.rows || []).forEach(function (r) {
      var d = el('div'); d.style.cssText = 'padding:6px 0;border-top:1px solid var(--line);font-size:13px';
      d.append(el('span', r.level === 'P1' ? 'amb' : 'mute', r.level + ' '), el('span', 'mute', LH.hm(r.known_at_utc) + ' · ' + (r.coin || '') + ' · '));
      var a = el('a', null, r.title || ''); if (r.url) { a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; } d.append(a);
      d.append(el('span', 'mute', ' · ' + (r.source || ''))); s2.append(d);
    });
    w.append(s2);
    var H = L.how || {}, lim = el('div', 'limits');
    ['move', 'oi', 'taker', 'liq', 'position'].forEach(function (k) { if (H[k]) lim.append(el('div', null, H[k])); });
    lim.append(el('div', null, 'Funding: the rate each coin pays now, as published, per funding period.'));
    lim.append(el('div', 'code', 'from ' + (L.read_from || []).map(function (f) { return String(f).split('/').slice(-3).join('/'); }).join(' + ') + ' · read in ' + L.read_ms + ' ms · a new hour lands about 2 minutes after the hour ends · PAPER F258'));
    w.append(lim);
  }
  function market(p, root, m) {
    var I = p.intel || {}, D = I.data; LASTH = I.history || [];
    var w = el('div', 'in-wrap'); root.append(w);
    topbar(p, w, m);
    if (!D) { w.append(el('div', 'absent mute', 'The intelligence file is unavailable right now.')); w.append(el('div', 'code', (I.word || '') + ': ' + (I.why || '') + ' · ' + (I.read_from || ''))); return; }
    if (I.status === 'PARTIAL') w.append(el('div', 'note', '◆ Partial day: some readings were not available when this day was made.'));
    var hero = el('div', 'hero'); hero.append(el('div', 'eyebrow', 'Last 24 h · market read · day ' + F.dayWord(I.day)));
    hero.append(el('p', 'verdict', D.sentence || 'Unavailable')); w.append(hero);
    keys(D, w, I.history); leverage(D, w, I.history); pressure(D, w, m); coinsTable(D, w, m, I.read_from); lower(D, w);
    var lim = el('div', 'limits'); (D.limits || []).forEach(function (l) { lim.append(el('div', null, l)); });
    lim.append(el('div', 'code', 'from ' + I.read_from + ' · sha16 ' + I.sha16 + ' · receipt ' + I.status + ' · Blue ▲ up · orange ▼ down · amber ◆ unusual · PAPER F258'));
    w.append(lim);
  }
  function intelCard(p, g) {                                          // the run-health card of the intelligence file (internal)
    var c = card('The intelligence file (QUANT\'s intel_day)'), I = p.intel || {};
    if (I.word) { absent(c, I); g.append(c); return; }
    var y = new Date(Date.now() - 864e5).toISOString().slice(0, 10).replace(/-/g, '');
    c.append(state(I.day >= y, 'Up to date: day ' + I.day + ', receipt ' + I.status, 'The newest good day is ' + I.day + ', not yesterday (' + y + ')', true));
    c.append(el('div', null, 'file sha16 ' + I.sha16 + ' = receipt intel_sha16 · written ' + I.file_utc + ' · reasons ' + JSON.stringify((I.receipt || {}).reasons || {})));
    (I.skipped || []).forEach(function (s) { c.append(el('div', 'warn', '◐ day ' + s.day + ' passed over: ' + s.why)); });
    src(c, I.read_from); g.append(c);
  }
  function health(p, m, root) {                                       // THE RUN-HEALTH VIEW, as before (23 Oct), plus the intelligence file's card
    root.append(el('h2', null, 'Dashboard'), el('div', 'sub', p._sub || ''));
    var g = el('div', 'grid'); root.append(g);
    recorder(p, g); live(p, g); alarms(p, g); days(p, g); machine(p, g); intelCard(p, g);
    root.append(el('div', 'src', 'read at ' + (p.now_utc || '') + ' in ' + p.read_ms + ' ms; again in 30 s'));
  }
  // V2.93 (Scribe, 9 Dec 2026; to restyling the Last day part): The Project's look for the day page inside the frame. The
  // page itself (static/intel_v10.html) is made by tools/make_intel_v10_v3.py and never hand-edited, so the Dashboard lays this skin over it
  // when the frame loads; drawing only, the page's own value colours (green up, red down) are kept.
  var DAYSKIN = ':root{--bg:#0e1116;--surface:#151a21;--surface2:#1a2029;--line:rgba(255,255,255,.065);--ink:#eef2f7;--mute:#8b95a3;--faint:#606a78}'
    + '.wrap{padding-top:8px;max-width:none;padding-left:24px;padding-right:24px} .secbar{background:var(--bg)}'   // V2.94: as wide as the Last hour (the frame is 48 px wider, 24 a side)
    + '.grp+.grp{border-top:0} .gh .gt{color:#7fb3ff;letter-spacing:.16em;font-size:12px} .gh .gn{color:#7fb3ff;font-family:ui-monospace,Menlo,monospace}'
    + '.hero{position:relative;overflow:hidden;border-radius:20px;padding:30px 34px 26px;margin-top:22px;background:radial-gradient(120% 140% at 0% 0%,#22345a 0%,#141c2e 45%,#0f141f 100%);border:1px solid rgba(255,255,255,.07)}'
    + '.hero:after{content:"";position:absolute;right:-80px;top:-80px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,rgba(79,176,255,.22),transparent 70%);pointer-events:none}'
    + '.hero>*{position:relative;z-index:1} .hero .verdict{font-size:22px;font-weight:600;letter-spacing:-.4px;line-height:1.4} .hero .eyebrow{color:#7fb3ff}'
    + 'section:not(.hero){margin-top:18px;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:22px 24px}'
    + '.grp > section:first-of-type{margin-top:18px}'
    + '.sh h3{font-size:18px;font-weight:650;display:flex;align-items:center;gap:10px} .sh h3:before{content:"";flex:none;width:4px;height:18px;border-radius:2px;background:linear-gradient(#7fb3ff,#6fd3a8)}'
    + '.keys{gap:14px;border:0;margin-top:18px} .key{padding:18px 20px;border:1px solid var(--line);border-radius:16px;background:linear-gradient(170deg,var(--surface2),var(--surface))}'
    + '.key .t{font-size:11px;letter-spacing:.1em;text-transform:uppercase;font-weight:600} .key .t b{color:#7fb3ff} .key .v{font-weight:600}'
    + 'details.more{margin-top:14px} .foot{border-top:0}';
  function skinDay(fr) { try { var d = fr.contentDocument; if (!d || d.getElementById('u2-dayskin')) return; var st = d.createElement('style'); st.id = 'u2-dayskin'; st.textContent = DAYSKIN; d.head.append(st); } catch (e) { /* the frame not ready */ } }
  function partTitle(t, sub) {                                         // V2.76: the title between the page's two parts
    var d = el('div', 'ptitle');                                        // V2.92: styled by ICSS .ptitle (The Project's look)
    d.append(el('div', 'ey', 'Dashboard'), el('h1', null, t), el('div', 'mute', sub)); return d;
  }
  function fitFrame(fr) {                                              // V2.76: the day page is as tall as its content, so the page has one scroll
    function fit() { try { var h = fr.contentDocument.documentElement.scrollHeight; if (h > 0) fr.style.height = h + 'px'; } catch (e) { } }
    fit();
    try { if (window.ResizeObserver) new ResizeObserver(fit).observe(fr.contentDocument.body); } catch (e) { }
    [500, 1500, 4000].forEach(function (t) { setTimeout(fit, t); });
  }
  function render(p, m) {
    if (TIMER) clearTimeout(TIMER);
    css(); icss(); m.innerHTML = '';
    m.style.maxWidth = 'none';                                       // : the dashboard uses the whole screen width (the shell caps #main at 1220 px)
    VIEW.sha = (p.intel || {}).sha16 || null; VIEW.lh = (p.lasthour || {}).as_of_us || null;
    if (VIEW.view === 'v4' || VIEW.view === 'hour') {                // V2.76
      var oroot = el('div'); oroot.id = 'in-root'; m.append(oroot);
      var ow = el('div', 'in-wrap'); oroot.append(ow); topbar(p, ow, m);
      var hs = el('div'); hs.id = 'dash-hour'; hs.style.scrollMarginTop = '64px'; ow.append(hs);
      hs.append(partTitle('Last hour', 'The newest closed hour, read from the live layer; a new one lands about 2 minutes after each hour.'));
      var hb = el('div'); hb.id = 'dash-hour-body'; hs.append(hb); lastHour(p, hb);
      var ds = el('div'); ds.id = 'dash-day'; ds.style.scrollMarginTop = '64px'; ow.append(ds);
      ds.append(partTitle('Last day', 'The whole of the last finished day (UTC), from the daily intelligence file.'));
      var fr = el('iframe'); fr.id = 'intel-v4'; fr.title = 'Market Intelligence'; fr.scrolling = 'no';
      fr.src = '/static/intel_v10.html';   // V2.28 31 Oct: V10, its charts and table drawn by the kit (make_intel_v10_v1.py)
      fr.style.cssText = 'display:block;border:0;width:calc(100% + 48px);margin:0 -24px;height:900px;background:#0e1116';
      fr.addEventListener('load', function () { if (window.U2untitle) window.U2untitle(fr.contentDocument); skinDay(fr); fitFrame(fr);   // V2.80: no hover pop-ups inside the frame either
        if (VIEW.view === 'v4') ds.scrollIntoView({ block: 'start' }); });
      ds.append(fr);
    } else if (VIEW.view === 'market') {
      var root = el('div'); root.id = 'in-root'; if (VIEW.light) root.setAttribute('data-theme', 'light'); m.append(root);
      market(p, root, m);
    } else {
      var hroot = el('div'); hroot.id = 'db-root'; m.append(hroot);
      var bar = el('div'); bar.id = 'in-root'; bar.style.cssText = 'min-height:0;padding:16px 24px;margin:-1.2em -1.4em 1em'; m.insertBefore(bar, hroot);
      topbar(p, bar, m); health(p, m, hroot);
    }
    poll(m);
  }
  function poll(m) {                                                  // every 30 s; the same intelligence file keeps the reader's place (no redraw)
    if (TIMER) clearTimeout(TIMER);
    TIMER = setTimeout(function () {
      if (location.pathname.indexOf('/dashboard/') !== 0) return;
      fetch('/api/dashboard/').then(function (r) { return r.json(); }).then(function (q) {
        if (location.pathname.indexOf('/dashboard/') !== 0) return;
        if (VIEW.view === 'hour' || VIEW.view === 'v4') {
          var hb = document.getElementById('dash-hour-body'), fr = document.getElementById('intel-v4');
          if (hb && ((q.lasthour || {}).as_of_us || null) !== VIEW.lh) { VIEW.lh = (q.lasthour || {}).as_of_us || null; hb.innerHTML = ''; lastHour(q, hb); }
          if (fr && ((q.intel || {}).sha16 || null) !== VIEW.sha) { VIEW.sha = (q.intel || {}).sha16 || null; fr.src = '/static/intel_v10.html'; }
          poll(m); return;
        }
        if (VIEW.view !== 'health' && ((q.intel || {}).sha16 || null) === VIEW.sha) { poll(m); return; }
        render(q, m);
      }).catch(function () { TIMER = setTimeout(function () { U2.load(); }, EVERY); });
    }, EVERY);
  }
  U2.register('/dashboard/', render);
})();
