/* test_intel_fmt_v1.js -- UI, 27 Oct 2026: unit tests for the printing rules of the intelligence dashboard (INTEL_FMT in
   static/dashboard.js), from the contract INTEL_FOR_UI_V1.md "Readings and how to print them" and "Reason words". Run:
       node test_intel_fmt_v1.js <path to static/dashboard.js>
   Prints PASS <n>/<n> or the failures, exit 1 on any failure. */
var path = process.argv[2] || __dirname + '/../static/dashboard.js';
var F = require(require('path').resolve(path));
var n = 0, bad = [];
function eq(got, want, what) { n++; if (got !== want) bad.push(what + ': got ' + JSON.stringify(got) + ' want ' + JSON.stringify(want)); }
var M = '−';
// RET and OI_CHG: ratio -> signed percent, 1 dp, with direction
eq(F.signedPct(-0.01092786810616353), M + '1.1%', 'RET market');
eq(F.signedPct(0.012), '+1.2%', 'RET up');
eq(F.signedPct(0), '0.0%', 'RET zero');
eq(F.signedPct(null), null, 'RET null');
eq(F.dir(0.012), 'up', 'dir up'); eq(F.dir(-0.001), 'down', 'dir down'); eq(F.dir(0), '', 'dir zero'); eq(F.dir(null), '', 'dir null');
// VOL: pct -> 1 dp
eq(F.pct1(2.8684345), '2.9%', 'VOL');
// FUND_BN: ratio per hour -> percent per hour, 4 dp
eq(F.fundH(9.364375e-06), '0.0009%/h', 'FUND_BN market');
eq(F.fundH(-2.1e-05), M + '0.0021%/h', 'FUND_BN negative');
// FUND_Z: signed 1 dp
eq(F.z(0.029923074004263233), '+0.0', 'FUND_Z small'); eq(F.z(-0.3613), M + '0.4', 'FUND_Z neg'); eq(F.z(1.26), '+1.3', 'FUND_Z pos');
// COST: bps
eq(F.bp(2.7049945734666436), '2.7 bp', 'COST'); eq(F.bp(0.006241881652675489), '0.01 bp', 'COST tiny'); eq(F.bp(12.34), '12.3 bp', 'COST big');
// LIQ: usd
eq(F.usd(27734183), '$27.7M', 'LIQ M'); eq(F.usd(28112), '$28k', 'LIQ k'); eq(F.usd(3919), '$3.9k', 'LIQ small k');
eq(F.usd(1.24e9), '$1.2B', 'LIQ B'); eq(F.usd(0), '$0', 'LIQ zero'); eq(F.usd(512), '$512', 'LIQ units');
// UP: share
eq(F.share(0.22), '22%', 'UP');
// unusual: top / bottom words and the 5 to 95 edges
['top 0.1%', 'bottom 0.1%', '95 to 99%', '99 to 99.9%', '0.1 to 1%', '1 to 5%', '95 to 99%, minus', 'top 0.1%, minus'].forEach(function (w) { eq(F.unusual(w), true, 'unusual ' + w); });
['10 to 15%', '5 to 10%', '90 to 95%', '45 to 50%', '40 to 45%, minus', '1 to 5%, minus', 'bottom 0.1%, minus', null, ''].forEach(function (w) { eq(F.unusual(w), false, 'not unusual ' + w); });
eq(F.side('top 0.1%'), 'high', 'side top'); eq(F.side('99 to 99.9%'), 'high', 'side 99'); eq(F.side('1 to 5%'), 'low', 'side 1-5');
eq(F.side('bottom 0.1%'), 'low', 'side bottom'); eq(F.side('50 to 55%'), '', 'side mid');
// ', minus' (QUANT 12:14:00Z): below zero, the band ranks the SIZE among the coin's own below-zero values
eq(F.side('95 to 99%, minus'), 'low', 'side big negative is low'); eq(F.side('top 0.1%, minus'), 'low', 'side top minus');
eq(F.side('1 to 5%, minus'), '', 'side tiny negative near zero');
eq(F.bandText('40 to 45%, minus', false), 'below zero \u00b7 40 to 45%', 'band short minus');
eq(F.bandText('40 to 45%, minus', true), 'below zero, 40 to 45% of its own below-zero values', 'band long minus');
eq(F.bandText('85 to 90%', true), '85 to 90%', 'band plain');
c = F.cell('FUND_BN', { value: -2e-06, unit: 'ratio_per_hour', minute: 1439, band: 9, band_word: '40 to 45%, minus', band_reason: null });
eq(c.band, 'below zero \u00b7 40 to 45%', 'cell minus band'); eq(c.unusual, false, 'cell minus mid not unusual');
// reason words: never blank or zero
eq(F.reasonWord('UNAVAILABLE_PART_MISSING'), 'Unavailable', 'r1'); eq(F.reasonWord('NO_VALUE'), 'No data', 'r2');
eq(F.reasonWord('STALE'), 'Not updated', 'r3'); eq(F.reasonWord('NOT_LISTED'), 'Not listed', 'r4');
eq(F.reasonWord('NO_BAND'), 'No comparison', 'r5'); eq(F.reasonWord('NO_SIZE'), 'No comparison', 'r6');
eq(F.reasonWord('NOT_GRADED'), 'Not graded yet', 'r7'); eq(F.reasonWord('SOMETHING_NEW'), 'Unavailable', 'r unknown'); eq(F.reasonWord(null), 'Unavailable', 'r null');
// cells
var c; c = F.cell('FUND_Z', { value: null, reason: 'NO_VALUE', unit: 'z', minute: null });
eq(c.text, 'No data', 'cell null text'); eq(c.missing, true, 'cell null missing'); eq(c.band, null, 'cell null band');
c = F.cell('FUND_BN', { value: 5.1e-06, unit: 'ratio_per_hour', minute: 1439, band: null, band_word: null, band_reason: 'NO_SIZE' });
eq(c.text, '0.0005%/h', 'cell fund text'); eq(c.band, 'No comparison', 'cell band reason'); eq(c.unusual, false, 'cell band reason not unusual');
c = F.cell('COST', { value: 3.7665, unit: 'bps', minute: 1440, band: 23, band_word: '99 to 99.9%', band_reason: null });
eq(c.text, '3.8 bp', 'cell cost'); eq(c.band, '99 to 99.9%', 'cell cost band'); eq(c.unusual, true, 'cell cost unusual'); eq(c.side, 'high', 'cell side');
c = F.cell('RET', { value: -0.011, unit: 'ratio', minute: null }); eq(c.text, M + '1.1%', 'cell ret'); eq(c.dir, 'down', 'cell ret dir');
c = F.cell('VOL', undefined); eq(c.text, 'Unavailable', 'cell absent'); eq(c.missing, true, 'cell absent missing');
c = F.cell('LIQ_LONG', { value: 0, unit: 'usd', minute: null }); eq(c.text, '$0', 'a real zero stays a zero'); eq(c.missing, false, 'zero not missing');
c = F.cell('OI_CHG', { value: -0.0003, unit: 'ratio', minute: null }); eq(c.text, '0.0%', 'tiny oi prints 0.0%'); eq(c.dir, '', 'no arrow on 0.0%');
// the minute of a value
eq(F.minute(1439), '23:59 UTC', 'minute'); eq(F.minute(1440), '24:00 UTC', 'minute end'); eq(F.minute(0), '00:00 UTC', 'minute start'); eq(F.minute(null), 'whole day', 'minute null');
// the day
eq(F.dayWord(20261025), '25 Oct 2026', 'day'); eq(F.dayWord('20260301'), '1 Mar 2026', 'day str');
// sort keys: missing values last, never as zero
var rows = [{ k: 'A', v: null }, { k: 'B', v: -1 }, { k: 'C', v: 2 }];
eq(F.order(rows, function (r) { return r.v; }, -1).map(function (r) { return r.k; }).join(''), 'CBA', 'order desc nulls last');
eq(F.order(rows, function (r) { return r.v; }, 1).map(function (r) { return r.k; }).join(''), 'BCA', 'order asc nulls last');
// drawing helpers (placement only, never a new number shown)
eq(JSON.stringify(F.scale([1, 2, 3])), '[0,0.5,1]', 'scale'); eq(JSON.stringify(F.scale([1, null, 3])), '[0,null,1]', 'scale null kept');
eq(JSON.stringify(F.scale([2, 2])), '[0.5,0.5]', 'scale flat'); eq(JSON.stringify(F.scale([null])), '[null]', 'scale all null');
eq(F.sparkPath([0, 1], 100, 34), 'M0.0 32.0L100.0 2.0', 'spark two'); eq(F.sparkPath([0, null, 1], 100, 34), 'M0.0 32.0M100.0 2.0', 'spark gap breaks the line');
eq(JSON.stringify(F.barHeights([5, null, -10, 0])), '[0.5,null,1,0]', 'bars'); eq(JSON.stringify(F.barHeights([0, 0])), '[0,0]', 'bars zero');
if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(function (b) { console.log('  ' + b); }); process.exit(1); }
console.log('PASS ' + n + '/' + n);
