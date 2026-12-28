/* test_dash_floor_v1.js (UI2 V2.73, Scribe, 8 Dec 2026): the market sky's models (static/dashfloor.js) on a planted last hour.
   S1 one balloon per focus coin the hour holds, in focus order; height from the move, capped at +-1.5%; colour word from the sign
   S2 sparks: none under $10k, more for each tenfold, at most 8; embers from longs, rises from shorts; the unusual ring from the reader's mark
   S3 the blimp: newest P1, else newest P2, else BTC's hour   S4 the ticker: biggest movers first, every coin with a move
   USE: node test_dash_floor_v1.js <static/dashfloor.js>     exit 0 = every test PASS */
var fs = require('fs');
var res = [], n = 0;
function t(name, fn) { try { fn(); res.push('PASS ' + name); n++; } catch (e) { res.push('FAIL ' + name + ' ' + (e && e.message)); } }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
function ok(c, m) { if (!c) throw new Error(m || 'not true'); }
global.window = global;
new Function(fs.readFileSync(process.argv[2], 'utf8'))();
var S = window.U2S;
function coin(mv, ll, ls, un) { return { move: { value: mv, unusual: !!un }, liq_long: { usd: ll, unusual: false }, liq_short: { usd: ls, unusual: false } }; }
var L = { as_of_us: 1, focus: ['BTC', 'ETH', 'SOL', 'HYPE', 'ZEC'],
          coins: { BTC: coin(0.5, 2e6, 5e3), ETH: coin(-3, 0, 1.2e5, true), SOL: coin(0, null, null), ZEC: coin(null, 1e9, 0), Q: coin(5.1, 0, 0) },
          news: { rows: [{ level: 'P2', title: 'older p2', known_at_utc: 1 }, { level: 'P2', title: 'newer p2', known_at_utc: 5 }, { level: 'P1', title: 'the p1', known_at_utc: 2 }] } };
t('S1 balloons', function () {
  var b = S.balloons(L);
  eq(b.map(function (x) { return x.coin; }), ['BTC', 'ETH', 'SOL', 'ZEC'], 'HYPE is not in the hour: no balloon');
  eq(b.map(function (x) { return x.dir; }), ['up', 'down', 'flat', 'flat']);
  ok(b[0].y < S.MID && b[1].y === S.MID + S.SPAN && b[2].y === S.MID && b[3].y === S.MID, 'height: up above the middle, -3% capped at the bottom, none in the middle');
  eq(b[1].text, 'ETH −3.00%'); eq(b[3].text, 'ZEC —');
});
t('S2 sparks and ring', function () {
  eq([S.sparks(null), S.sparks(9999), S.sparks(1e4), S.sparks(1e5), S.sparks(1e6), S.sparks(1e12)], [0, 0, 1, 3, 5, 8]);
  var b = S.balloons(L);
  eq([b[0].embers, b[0].rises, b[1].embers, b[1].rises, b[3].embers], [6, 0, 0, 3, 8]); ok(b[1].unusual && !b[0].unusual, 'the ring from the reader');
});
t('S3 blimp', function () {
  eq(S.headline(L), 'the p1');
  eq(S.headline({ news: { rows: L.news.rows.slice(0, 2) } }), 'newer p2');
  eq(S.headline({ coins: L.coins, news: { rows: [] } }), 'BTC +0.50% in the last hour');
});
t('S4 ticker', function () {
  eq(S.tickerText(L), '▲ Q +5.10%     ▼ ETH −3.00%     ▲ BTC +0.50%     ▲ SOL 0.00%');
});
res.forEach(function (r) { console.log(r); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + process.argv[2] + ')');
process.exit(n === res.length ? 0 : 1);
