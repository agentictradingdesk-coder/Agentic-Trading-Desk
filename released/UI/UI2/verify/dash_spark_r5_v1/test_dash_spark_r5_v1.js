/* test_dash_spark_r5_v1.js (UI seat, 31 Oct 2026; UI2 V2.27, refactor R5, the charts): the
   Dashboard's tile spark line is the kit's (U2C.spark). USE: node test_dash_spark_r5_v1.js <static/dashboard.js>   exit 0 = all PASS
   D1 spark(vals, hot) hands the kit the stored days as given, hot as given, and the days' source on the hover
   D2 no hand drawing left in dashboard.js: no svg, no chart library call, no hand table (its G14 row 0 0 0); no restyling of a spark
      from outside (the coin drawer's querySelector('path') would throw on the kit's polyline) */
var fs = require('fs');
var src = fs.readFileSync(process.argv[2], 'utf8');
var res = [], n = 0;
function t(name, fn) { try { fn(); res.push('PASS ' + name); n++; } catch (e) { res.push('FAIL ' + name + ' ' + (e && e.message)); } }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
var i = src.indexOf('  function spark(vals, hot) {'), j = src.indexOf('  function series(H, key, coin)');
if (i < 0 || j < i) { console.log('FAIL no spark() before series() in ' + process.argv[2]); process.exit(1); }
var CALLS = [], U2C = { spark: function (v, o) { CALLS.push([v, o]); return { svg: true }; } };
var spark = new Function('U2C', src.slice(i, j) + '\nreturn spark;')(U2C);
t('D1 the kit draws it: the days as given, hot as given, the source on the hover', function () {
  var vals = [1, null, 3, { word: 'ABSENT' }], r = spark(vals, true);
  eq(r, { svg: true }); eq(CALLS.length, 1); if (CALLS[0][0] !== vals) throw new Error('the values were changed on the way');
  eq(CALLS[0][1], { hot: true, why: '4 days, oldest first, as the intel files store them' });
  spark([2], undefined); eq(CALLS[1][1].hot, undefined);
});
t('D2 no hand drawing left in dashboard.js, and nothing restyles the kit\'s spark from outside', function () {
  if (/querySelector\(\s*['"]path['"]\s*\)/.test(src)) throw new Error('a spark is still restyled through its path (the kit draws a polyline: this throws)');
  eq([(src.match(/createElementNS\(|<svg\b|<path\b|<polyline\b|<rect\b/g) || []).length, (src.match(/LightweightCharts\.|createChart\(/g) || []).length,
      (src.match(/el\(\s*['"]table['"]|createElement\(\s*['"]table['"]|<table\b/gi) || []).length], [0, 0, 0]);
});
res.forEach(function (l) { console.log(l); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + process.argv[2] + ')');
process.exit(n === res.length ? 0 : 1);
