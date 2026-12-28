/* test_intel_dash_r5_v1.js (UI seat, 31 Oct 2026; UI2 V2.22, refactor R5, the Dashboard): the pure
   specs the Dashboard hands the kit's one table. USE: node test_intel_dash_r5_v1.js <static/dashboard.js>   (exit 0 = all PASS)
   D1 tableSpec: same columns in the same order, the head names kept, a number column only when every value is a number
   D2 tableSpec: a value the payload lacks is null (the kit's ABSENT), never ''; a page-made '' is the named HAVE word with its reason
   D3 tableSpec: the read_from reaches the spec; no rows is an empty list (the kit prints its HAVE sentence)
   D4 coinRows: the stored number per column (the sort), LIQ sorts on the long liquidations, a missing value is ABSENT named by its
      reason word (the page's own words: No data, Not listed ...)
   D5 coinRows: the flag column: the unusual readings named, else Normal; _flag drives the cell class */
var F = require(require('path').resolve(process.argv[2]));
var n = 0, bad = [];
function eq(got, want, what) { n++; var g = JSON.stringify(got), w = JSON.stringify(want); if (g !== w) bad.push(what + ': got ' + g + ' want ' + w); }
var cols = [['stream', 'stream'], ['per_s', 'messages a second'], ['shed', 'dropped']];
var S = F.tableSpec(cols, [{ stream: 'trades', per_s: 812.5, shed: 0 }, { stream: 'book', per_s: 40 }], 'health.json');
eq(S.columns.map(function (c) { return [c.key, c.name, c.kind]; }), [['stream', 'stream', 'text'], ['per_s', 'messages a second', 'number'], ['shed', 'dropped', 'number']], 'D1 columns');
eq(F.tableSpec([['state', 'state']], [{ state: '● running' }, { state: 3 }]).columns[0].kind, 'text', 'D1 mixed is text');
eq(S.rows[1].shed, null, 'D2 a lacking value is null');
var A = F.tableSpec([['dir', 'direction'], ['note', 'note']], [{ dir: '', note: 'warm-up' }, { dir: '▲ up', note: '' }], 'x', { dir: ['no side', 'the alarm names no side'], note: ['none', 'not in its warm-up'] });
eq(A.rows[0].dir, { word: 'HAVE', show: 'no side', why: 'the alarm names no side' }, 'D2 page-made empty is HAVE');
eq(A.rows[1].note, { word: 'HAVE', show: 'none', why: 'not in its warm-up' }, 'D2 note');
eq(A.rows[0].note, 'warm-up', 'D2 a value kept');
eq(F.tableSpec(cols, [{ stream: '', per_s: 1, shed: 1 }]).rows[0].stream, '', 'D2 an empty without a named reason stays as stored');
eq(S.read_from, 'health.json', 'D3 read_from'); eq(F.tableSpec(cols, null).rows, [], 'D3 no rows');
var list = [{ coin: 'BTC', r: { RET: { value: 0.012, band_word: 'top 1%' }, LIQ_LONG: { value: 5e6 }, LIQ_SHORT: { value: 1e6 }, VOL: { value: null, reason: 'NOT_LISTED' },
                                 FUND_BN: { value: 0.0001, band_word: '99 to 99.9%' }, COST: { value: 2.5, band_word: 'middle' } } },
            { coin: 'ETH', r: { RET: { value: -0.02 } } }];
var R = F.coinRows(list, ['RET', 'VOL', 'LIQ', 'COST'], ['VOL', 'FUND_BN', 'COST'], { VOL: 'volatility', FUND_BN: 'funding', COST: 'cost' });
eq([R[0].coin, R[0].RET, R[0].LIQ, R[0].COST], ['BTC', 0.012, 5e6, 2.5], 'D4 stored numbers, LIQ = long');
eq(R[0].VOL, { word: 'ABSENT', show: 'Not listed', why: 'NOT_LISTED' }, 'D4 missing named by its reason word');
eq(R[1].LIQ.word, 'ABSENT', 'D4 no LIQ'); eq(R[1].COST.show, 'Unavailable', 'D4 no field at all: Unavailable');
eq(R[1].RET, -0.02, 'D4 a negative value kept');
eq([R[0].flag, R[0]._flag], ['◆ funding', true], 'D5 flag named'); eq([R[1].flag, R[1]._flag], ['Normal', false], 'D5 normal');
eq(R[0]._x, list[0], 'D5 the stored coin kept for the drawing');
if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(function (b) { console.log('  ' + b); }); process.exit(1); }
console.log('PASS ' + n + '/' + n);
