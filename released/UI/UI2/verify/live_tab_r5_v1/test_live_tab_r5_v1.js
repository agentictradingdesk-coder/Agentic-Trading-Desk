/* test_live_tab_r5_v1.js (UI seat, 31 Oct 2026; UI2 V2.23, refactor R5, the Live table): the pure
   specs the Live table hands the kit's one table. USE: node test_live_tab_r5_v1.js <static/livelayer.js>   (exit 0 = all PASS)
   L1 fireSpec: the same 10 columns in the same order; time sorts on the stored microseconds, size and line on their stored numbers
   L2 fireSpec: words as before (alarm, direction, forced side, kind, warm-up); a page-made empty is HAVE 'none' with its reason; a
      missing compute time is null (the kit's ABSENT); a fire new since the page opened keeps '⚑ NEW' and its row class
   L3 cellValue: a stored value; a stored record without a value is ABSENT 'empty' with the layer's own reason; no record is NOT_YET
   L4 matrixSpec: the coin column, then each group's keys in order; group heads with their spans; a key without a name is named so
      ('not named: <key>'), never its code alone; each head carries its meaning
   L5 matrixSpec: a NOW key takes the recorder's value; none read yet is NOT_YET; the live layer's keys their stored value or word */
var T = require(require('path').resolve(process.argv[2]));
var n = 0, bad = [];
function eq(got, want, what) { n++; var g = JSON.stringify(got), w = JSON.stringify(want); if (g !== w) bad.push(what + ': got ' + g + ' want ' + w); }
var t0 = Date.parse('2026-10-31T12:00:00Z') * 1000;
var fs = [{ alarm: 'A01', setting: 's', coin: 'BTC', as_of_us: t0, side: -1, forced: 1, mode: 'ONSET', S: 2500000, bar_or_kP: 1200000, warm_up: true, compute_us: t0 + 2400000, card: 'card A' },
          { alarm: 'C0', setting: 's', coin: 'ETH', as_of_us: t0 + 60e6, side: 1, mode: 'CHANGE', S: 0.0123, warm_up: false }];
var S = T.fireSpec(fs, (function () { var k = {}; k[T.fireKey(fs[1])] = 1; return k; })(), 'latest.json');
eq(S.columns.map(function (c) { return c.name; }), ['time', 'coin', 'alarm', 'direction', 'who was forced', 'kind', 'size', 'its line', 'note', 'seen after'], 'L1 columns');
eq([S.columns[0].order, S.columns[6].order, S.columns[7].order], ['t', 'S', 'kP'], 'L1 sort fields');
var a = S.rows[0], b = S.rows[1];
eq([a.seen, a.t, a.alarm, a.dir, a.forced, a.mode, a.size, a.line, a.note, a.after], ['12:00:00', t0, 'A01 liquidation burst starts', '▼ down', 'longs forced', 'start', '$2,500,000', '$1,200,000', 'warm-up (first 2 h)', 2.4], 'L2 A01 row');
eq([b.seen, b.dir, b.forced.word, b.forced.show, b.line.why, b.note.why, b.after, b.size], ['⚑ NEW 12:01:00', '▲ up', 'HAVE', 'none', 'only A01 stores its line', 'not in its warm-up', null, '0.0123 (log move)'], 'L2 C0 row');
eq([S.row_class(a), S.row_class(b), S.row_title(a)], [null, 'll-new', 'card A'], 'L2 row class and title');
eq(T.cellValue([1, 5.5, 2, 0, '']), 5.5, 'L3 value'); eq(T.cellValue([1, null, 2, 0, 'warming up']), { word: 'ABSENT', show: 'empty', why: 'warming up' }, 'L3 empty with reason');
eq(T.cellValue(undefined).word, 'NOT_YET', 'L3 no record');
var names = { 'PRICE.px': { name: 'price', unit: 'USD', meaning: 'last price', source: 'METRICS_V1' }, 'NOW.price': { name: 'price now', source: 'recorder' } };
var M = T.matrixSpec(['BTC', 'ETH'], [{ label: 'Now', keys: ['NOW.price'] }, { label: 'Price', keys: ['PRICE.px', 'X.y'] }],
  { BTC: { 'PRICE.px': [1, 69000, 2, 0, ''] }, ETH: { 'PRICE.px': [1, null, 2, 0, 'gap'] } }, names, function (c, k) { return c === 'BTC' ? 69010 : -Infinity; }, 'cache');
eq(M.columns.map(function (c) { return [c.key, c.name]; }), [['coin', 'coin'], ['NOW.price', 'price now'], ['PRICE.px', 'price'], ['X.y', 'not named: X.y']], 'L4 columns');
eq(M.groups, [{ head: '', span: 1 }, { head: 'Now', span: 1 }, { head: 'Price', span: 2 }], 'L4 group heads');
eq(M.columns[2].head_title, 'PRICE.px · USD\nlast price\nname from: METRICS_V1', 'L4 head meaning');
eq([M.rows[0]['NOW.price'], M.rows[0]['PRICE.px'], M.rows[1]['NOW.price'].word, M.rows[1]['PRICE.px'].why, M.rows[0]['X.y'].word], [69010, 69000, 'NOT_YET', 'gap', 'NOT_YET'], 'L5 values and words');
eq(M.read_from, 'cache', 'L5 read_from');
if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(function (x) { console.log('  ' + x); }); process.exit(1); }
console.log('PASS ' + n + '/' + n);
