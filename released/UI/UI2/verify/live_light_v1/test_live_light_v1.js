/* test_live_light_v1.js (UI2 V2.48, UI seat, 27 Nov 2026): the page half of the lighter Live tab, in node, seconds. The merge functions are
   read out of static/dayone.js by name (they live inside its page closure) and run on planted series; the live metrics counts by U2N.nOf.
   J1 the merge keeps the old rows before since and appends the new ones, every row list alike, rows recounted, tail marks gone; J2 a new
   series with no old one, or a whole answer, is taken as it comes; J3 the open minute's row is replaced, not doubled; J4 the price merge
   keeps each role by id; J5 nOf reads the full count when the rows were cut, else the rows; J6 the table asks every 30 s with open=1;
   J7 the chart is drawn on a price tick at most every 15 s; J8 nothing is asked while the tab is hidden; J9 a new day reloads the page; J10 (V2.54) in-place tail, copy fallback; J11 (V2.54) redraw only on change.
   USE: node test_live_light_v1.js <home>     exit 0 = all PASS */
var fs = require('fs'), path = require('path'), home = process.argv[2];
var day = fs.readFileSync(path.join(home, 'static', 'dayone.js'), 'utf8'), now = fs.readFileSync(path.join(home, 'static', 'livenow.js'), 'utf8');
function fn(src, name) { var i = src.indexOf('  function ' + name + '('), j = src.indexOf('\n  }\n', i); if (i < 0 || j < 0) throw new Error('no ' + name); return src.slice(i, j + 4); }
var merge = new Function(fn(day, 'd0bMergeTail') + fn(day, 'd0bMergePrice') + '; return { tail: d0bMergeTail, price: d0bMergePrice };')();
var res = [];
function check(n, ok, info) { res.push(!!ok); console.log((ok ? 'PASS ' : 'FAIL ') + n + (ok ? '' : ' ' + JSON.stringify(info))); }
var old = { id: 'A', rows: 3, as_of_us: ['10', '20', '30'], v: ['1', '2', '3'], flags: ['', '', 'OPEN_MINUTE'], clock: { a: 1 } };
var neu = { id: 'A', rows: 4, as_of_us: ['30', '40'], v: ['3.5', '4'], flags: ['', 'OPEN_MINUTE'], clock: { a: 2 }, tail_since: '25', tail_rows: 2 };
var m = merge.tail(old, neu, '25');
check('J1 old rows before since, then the new ones', JSON.stringify(m.as_of_us) === '["10","20","30","40"]' && JSON.stringify(m.v) === '["1","2","3.5","4"]'
      && JSON.stringify(m.flags) === '["","","","OPEN_MINUTE"]' && m.rows === 4 && m.clock.a === 2 && !('tail_since' in m) && !('tail_rows' in m), m);
check('J2 no old series, or a whole answer: taken as it comes', merge.tail(undefined, neu, '25') === neu && merge.tail(old, { id: 'A', as_of_us: ['1'], v: ['9'] }, '25').v[0] === '9');
check('J3 the open minute replaced, not doubled', m.as_of_us.filter(function (t) { return t === '30'; }).length === 1);
var pm = merge.price({ series: [old, { id: 'B', as_of_us: ['10'], v: ['7'] }] }, { roles: { close: 'A' }, series: [neu, { id: 'B', as_of_us: ['30'], v: ['8'], tail_since: '25' }] }, '25');
check('J4 the price merge keeps each role by id', pm.roles.close === 'A' && pm.series[0].v.length === 4 && JSON.stringify(pm.series[1].v) === '["7","8"]', pm);
global.window = {}; new Function('window', 'document', 'U2C', now)(global.window, {}, {});
var N = global.window.U2N;
check('J5 counts: the full count when cut, else the rows', N.nOf({ coin_n: 99, coin_rows: [] }, 'coin') === 99 && N.nOf({ coin_rows: [1, 2] }, 'coin') === 2 && N.nOf(null, 'coin') === 0);
check('J6 the table asks every 30 s, open groups only', N.EVERY_MS === 30000 && now.indexOf("'&open=1&cg='") > 0 && now.indexOf('}, 5000); })();') < 0);
check('J7 the chart on a price tick at most every 15 s', /D0B_PX_MS = 15000/.test(day) && /newMin \|\| \(px !== D0B_PX_LAST && Date\.now\(\) - D0B_PX_AT >= D0B_PX_MS\)/.test(day));
check('J8 nothing asked while hidden', day.indexOf("if (document.hidden) { d0bLiveTick(); return; }") > 0);
check('J9 a new day reloads once', day.indexOf('if (np.day !== p.day) { location.reload(); return; }') > 0);
var o2 = { id: 'B', as_of_us: ['10', '20', '30'], v: ['1', '2', '3'] }, arr = o2.v;
var m2 = merge.tail(o2, { id: 'B', as_of_us: ['30', '40'], v: ['3.5', '4'], tail_since: '25' }, '25');
var o3 = { id: 'C', as_of_us: ['10', '30', '20'], v: ['1', '3', '2'] };
var m3 = merge.tail(o3, { id: 'C', as_of_us: ['30'], v: ['3.5'], tail_since: '25' }, '25');
check('J10 V2.54: the tail is replaced in place (same object, same arrays); a late row in the middle falls back to a copy', m2 === o2 && m2.v === arr && JSON.stringify(arr) === '["1","2","3.5","4"]' && m2.rows === 4
      && m3 !== o3 && JSON.stringify(m3.as_of_us) === '["10","20","30"]' && JSON.stringify(m3.v) === '["1","2","3.5"]', [m2, m3]);
check('J11 V2.54: the chart is drawn again on a series ask only when a row came or changed', /if \(!np\.since \|\| d0bSig\(ids\) !== sig0 \|\| d0bLiveMin\(\) !== k0\) drawChart\(\);/.test(day));
console.log('LIVE LIGHT JS ' + (res.every(Boolean) ? 'PASS' : 'FAIL') + ' ' + res.filter(Boolean).length + ' of ' + res.length);
process.exit(res.every(Boolean) ? 0 : 3);
