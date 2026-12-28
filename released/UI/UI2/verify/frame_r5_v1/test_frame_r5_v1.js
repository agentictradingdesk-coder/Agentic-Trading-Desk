/* test_frame_r5_v1.js (UI seat, 31 Oct 2026; UI2 V2.24, refactor R5, the page frame): the pure builders u2.js hands the kit's one table
   (frameName, frameRecords, frameFields). USE: node test_frame_r5_v1.js <static/u2.js>   (exit 0 = all PASS)
   F1 a list of records: a head per field in first-seen order, named with spaces (never the code alone); a number column only when
      every value is a number (a wrapped value by its v)
   F2 values: a record inside a cell is '(record)' for the sort and drawn by rend; a missing field is null (ABSENT); a wrapped value kept
   F3 node: a record cell drawn by rend, a plain cell left to the kit's text; F4 read_from; F5 frameName
   F6 one record: field and value rows, every value drawn by rend as before, a null value is null (ABSENT) */
var fs = require('fs'); var src = fs.readFileSync(process.argv[2], 'utf8');
var i = src.indexOf('function frameName'), j = src.indexOf('function rend(k,v){');
if (i < 0 || j < 0) { console.log('FAIL no frame builders'); process.exit(1); }
var rend = function (k, v) { return { rendered: k }; };
eval(src.slice(i, j));
var n = 0, bad = [];
function eq(g, w, m) { n++; if (JSON.stringify(g) !== JSON.stringify(w)) bad.push(m + ': got ' + JSON.stringify(g) + ' want ' + JSON.stringify(w)); }
var S = frameRecords([{ free_gib: 10, disk: '/', meta: { a: 1 } }, { free_gib: { v: 12, read_from: 'x' }, disk: '/Volumes/X', extra_col: '' }], 'from here');
eq(S.columns.map(function (c) { return [c.key, c.name, c.kind]; }), [['free_gib', 'free gib', 'number'], ['disk', 'disk', 'text'], ['meta', 'meta', 'text'], ['extra_col', 'extra col', 'text']], 'F1 heads with spaces, kinds');
eq([S.rows[0].meta, S.rows[1].meta, S.rows[0].extra_col, S.rows[1].free_gib], ['(record)', null, null, { v: 12, read_from: 'x' }], 'F2 values: a record, missing, wrapped kept');
eq(S.columns[2].node(S.rows[0]), { rendered: 'meta' }, 'F3 a record cell drawn by rend'); eq(S.columns[0].node(S.rows[0]), null, 'F3 a plain cell: the kit text');
eq(S.read_from, 'from here', 'F4 read_from');
eq(frameRecords([{ s: 'up' }, { s: 3 }]).columns[0].kind, 'text', 'F1 a mixed column is text');
eq(frameName('a.b_c:d'), 'a b c d', 'F5 code name spaced'); eq(frameName('disk'), 'disk', 'F5 plain kept');
var R = frameFields({ name: 'x', n: null, w: { word: 'ABSENT', why: 'y' } });
eq(R.rows.map(function (r) { return [r.field, r.value]; }), [['name', '(drawn)'], ['n', null], ['w', '(drawn)']], 'F6 field rows');
eq(R.columns[1].node(R.rows[0]), { rendered: 'name' }, 'F6 value drawn by rend');
if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(function (b) { console.log('  ' + b); }); process.exit(1); }
console.log('PASS ' + n + '/' + n);
