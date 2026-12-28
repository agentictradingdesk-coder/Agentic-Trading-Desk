/* test_daytab_drop_v1.js (UI, 31 Oct 2026; DROP V1): the Day tab's printing of a dropped producer (dayone.js, between DROP V1 BEGIN and END).
   USE: node test_daytab_drop_v1.js <static/dayone.js>     exit 0 = every test PASS
   J1 d0bDropSplit: Y3, Y3@MARKET and TAIL:Y3 ids dropped; Y30, A1, X1 and a non-id stay others, order kept
   J2 no dropped rows, a card (ABSENT / REFUSED) or nothing: every id stays other; d0bDropLine says nothing
   J3 d0bDropLine: '<P> dropped from <day> by the owner's ruling (<parts>, the engine fires not built by design, not a failed build)'
   J4 the notes: the dropped ids get their own '○' line (never the amber '△'); the set's missing line names only the others
   J5 the PARTS stat names the drop, and its hover the line and the table */
var fs = require('fs');
var src = fs.readFileSync(process.argv[2], 'utf8');
var a = src.indexOf('/* DROP V1 BEGIN'), b = src.indexOf('/* DROP V1 END */');
var res = [], n = 0;
function t(name, fn) { try { fn(); res.push('PASS ' + name); n++; } catch (e) { res.push('FAIL ' + name + ' ' + e.message); } }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
if (a < 0 || b < a) { console.log('FAIL the DROP V1 block is not in ' + process.argv[2]); process.exit(1); }
var M = new Function(src.slice(a, b) + '\nreturn { split: d0bDropSplit, line: d0bDropLine, rows: d0bDropRows };')();
var DR = { v: [{ producer: 'Y3', parts: ['BASE.Y3', 'TAIL.Y3', 'BAND.BASE.Y3'], fires: true, from_day: '20261031', from_text: '31 Oct 2026',
                 ruling: 'r', source: 's' }], read_from: 'DAYTAB_DROPPED_V1.tsv@0123' };
t('J1 split', function () {
  eq(M.split(['A1:S01', 'Y3:S01', 'Y30:S01', 'Y3:S02@MARKET', 'TAIL:Y3.S01', 'X1.RETX:S01', 'Y3'], DR),
     { dropped: ['Y3:S01', 'Y3:S02@MARKET', 'TAIL:Y3.S01'], other: ['A1:S01', 'Y30:S01', 'X1.RETX:S01', 'Y3'] });
});
t('J2 nothing in force', function () {
  [{ v: [] }, { word: 'ABSENT', why: 'x' }, { word: 'REFUSED' }, null, undefined].forEach(function (d) {
    eq(M.split(['Y3:S01', 'A1:S01'], d), { dropped: [], other: ['Y3:S01', 'A1:S01'] }); eq(M.line(d), '');
  });
  eq(M.split(null, DR), { dropped: [], other: [] });
});
t('J3 the line', function () {
  eq(M.line(DR), 'Y3 dropped from 31 Oct 2026 by the owner\'s ruling (BASE.Y3, TAIL.Y3, BAND.BASE.Y3, the engine fires not built by design, not a failed build)');
});
t('J4 the notes', function () {
  var k = src.indexOf('var DSP = d0bDropSplit(S.missing || [], p.dropped)'); if (k < 0) throw new Error('no DSP line');
  var blk = src.slice(k, k + 900);
  if (blk.indexOf("notes.push('○ ' + d0bDropLine(p.dropped)") < 0) throw new Error('no ○ line');
  if (blk.indexOf("+ ': ' + DSP.other.join(', '))") < 0) throw new Error('the missing line does not name DSP.other');
  if (blk.indexOf('S.missing.join') >= 0) throw new Error('the missing line still names S.missing whole');
});
t('J5 the PARTS stat', function () {
  if (src.indexOf("return r.producer + ' dropped from ' + r.from_text; }).join(' · '));") < 0) throw new Error('no drop on the PARTS stat');
  if (src.indexOf("'\\n' + d0bDropLine(p.dropped) + '\\nfrom ' + p.dropped.read_from") < 0) throw new Error('no drop in the PARTS hover');
});
res.forEach(function (r) { console.log(r); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + process.argv[2] + ')');
process.exit(n === res.length ? 0 : 1);
