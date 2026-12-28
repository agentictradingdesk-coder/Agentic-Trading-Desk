/* test_news_cal_v1.js -- UI, 28 Oct 2026: unit tests for NEWS_CAL in static/news.js. Run: node test_news_cal_v1.js <path to news.js> */
var F = require(require('path').resolve(process.argv[2] || __dirname + '/../static/news.js'));
var n = 0, bad = [];
function eq(got, want, what) { n++; var g = JSON.stringify(got), w = JSON.stringify(want); if (g !== w) bad.push(what + ': got ' + g + ' want ' + w); }
function us(iso) { return Date.parse(iso) * 1000; }
// month grid: Oct 2026 starts on a Thursday; Monday-first weeks; 5 weeks; Nov 2026 starts Sunday -> 6 weeks
var g = F.monthGrid(2026, 9);
eq(g.length, 5, 'Oct 2026 5 weeks'); eq(g[0][0].key, '2026-09-28', 'Oct first cell is Mon 28 Sep'); eq(g[0][3], { key: '2026-10-01', day: 1, inMonth: true }, 'Oct 1 is Thu');
eq(g[4][6].key, '2026-11-01', 'last cell Sun 1 Nov'); eq(g[4][6].inMonth, false, 'Nov 1 not in Oct');
var g2 = F.monthGrid(2026, 10); eq(g2.length, 6, 'Nov 2026 6 weeks'); eq(g2[0][6].key, '2026-11-01', 'Nov 1 Sunday in first row');
eq(F.monthGrid(2027, 1).length, 4, 'Feb 2027 starts Monday: 4 weeks');
eq(F.monthGrid(2026, 11)[0][0].key, '2026-11-30', 'Dec 2026 grid starts Mon 30 Nov');
// day keys are UTC: 23:30 UTC stays on its UTC day
eq(F.dayKey(F.evMs({ time_utc: us('2026-10-28T23:30:00Z') })), '2026-10-28', 'UTC day kept');
eq(F.dayKey(F.evMs({ time_utc: 1793210400000000 })), '2026-10-28', 'FOMC row day');
// merged + filters
var cal = { macro: [{ name: 'FOMC', impact: 'P1', time_utc: us('2026-10-28T18:00:00Z') }, { name: 'PPI', impact: 'P2', time_utc: us('2026-11-13T13:30:00Z') }],
            crypto: [{ name: 'Deribit expiry', impact: 'P2', time_utc: us('2026-10-30T08:00:00Z') }] };
eq(F.merged(cal, 'all').map(function (r) { return r.name; }), ['FOMC', 'Deribit expiry', 'PPI'], 'merged by time');
eq(F.merged(cal, 'macro').map(function (r) { return r.name; }), ['FOMC', 'PPI'], 'macro only');
eq(F.merged(cal, 'crypto').map(function (r) { return r.name; }), ['Deribit expiry'], 'crypto only');
eq(F.merged(cal, 'all', true).map(function (r) { return r.name; }), ['FOMC'], 'P1 only');
eq(F.merged({}, 'all'), [], 'empty file');
var same = { macro: [{ name: 'B', impact: 'P1', time_utc: 5 }, { name: 'A', impact: 'P1', time_utc: 5 }] };
eq(F.merged(same, 'all').map(function (r) { return r.name; }), ['A', 'B'], 'same time: by name');
// by day
var bd = F.byDay(F.merged(cal, 'all')); eq(Object.keys(bd).sort(), ['2026-10-28', '2026-10-30', '2026-11-13'], 'by day keys');
// next up
var now = Date.parse('2026-10-28T19:00:00Z');
var nu = F.nextUp(F.merged(cal, 'all'), now); eq(nu.any.name, 'Deribit expiry', 'next any'); eq(nu.p1, null, 'no P1 left');
nu = F.nextUp(F.merged(cal, 'all'), Date.parse('2026-10-28T07:00:00Z')); eq(nu.p1.name, 'FOMC', 'next P1'); eq(nu.any.name, 'FOMC', 'next any is FOMC');
eq(F.nextUp(F.merged(cal, 'all'), Date.parse('2026-10-28T18:00:00Z')).any.name, 'FOMC', 'an event at this very moment is still next');
// words
eq(F.left(30), 'now', 'now'); eq(F.left(600), 'in 10 min', 'in 10 min'); eq(F.left(-600), '10 min ago', 'ago');
eq(F.left(3 * 3600 + 120), 'in 3 h 2 min', 'hours'); eq(F.left(3 * 86400 + 7200), 'in 3 d 2 h', 'days');
eq(F.hm(Date.parse('2026-10-28T18:05:00Z')), '18:05', 'hm UTC');
eq(F.dayTitle('2026-10-28', now), 'Today', 'today'); eq(F.dayTitle('2026-10-29', now), 'Tomorrow', 'tomorrow');
eq(F.dayTitle('2026-10-27', now), 'Yesterday', 'yesterday'); eq(F.dayTitle('2026-10-30', now), 'Fri 30 Oct', 'weekday');
eq(F.monthTitle(2026, 9), 'October 2026', 'month title');
// rolling weeks: Wed 28 Oct 2026 -> last week's Monday 19 Oct, 6 weeks to Sun 29 Nov; shift 1 = 4 weeks later
var wk = F.weeksFrom(Date.parse('2026-10-28T07:00:00Z'), 1, 6, 0);
eq(wk.length, 6, '6 weeks'); eq(wk[0][0].key, '2026-10-19', 'starts last Monday'); eq(wk[1][2].key, '2026-10-28', 'today in week 2'); eq(wk[5][6].key, '2026-11-29', 'ends Sun 29 Nov');
eq(F.weeksFrom(Date.parse('2026-10-28T07:00:00Z'), 1, 6, 4)[0][0].key, '2026-11-16', 'shift 4 weeks');
eq(F.weeksFrom(Date.parse('2026-11-01T23:59:00Z'), 1, 1, 0)[0][0].key, '2026-10-19', 'a Sunday belongs to its Monday week');
eq(F.weeksFrom(Date.parse('2026-11-02T00:00:00Z'), 1, 1, 0)[0][0].key, '2026-10-26', 'Monday 00:00 starts the new week');
// V2.20 (the calendar in one go): a day box shows its first 2 events by time, the rest as '+N more'
var five = [1, 2, 3, 4, 5].map(function (i) { return { name: 'e' + i }; });
eq(F.dayShow(five, 2), { show: [{ name: 'e1' }, { name: 'e2' }], more: 3 }, 'five events: 2 shown, 3 more');
eq(F.dayShow(five.slice(0, 2)), { show: [{ name: 'e1' }, { name: 'e2' }], more: 0 }, 'two events: both, no more (default 2)');
eq(F.dayShow(five.slice(0, 3)).more, 1, 'three events: 1 more (default 2)');
eq(F.dayShow(undefined), { show: [], more: 0 }, 'an empty day');
eq(F.dayShow(five, 0), { show: [], more: 5 }, 'max 0: all counted');
var src = five.slice(); F.dayShow(src, 2); eq(src.length, 5, 'the day list is not cut');
// V2.21 (CONDUCTOR UI-114625 must-fix 1): the high-impact (P1) events first, then the earliest; shown in time order
var day = [{ name: 'a', impact: 'P2', t: '08:00' }, { name: 'b', impact: 'P2', t: '09:00' }, { name: 'c', impact: 'P1', t: '14:00' }];
eq(F.dayShow(day, 2).show.map(function (r) { return r.name; }), ['a', 'c'], 'a P1 at place 3 is shown, the earliest fills, time order kept');
eq(F.dayShow(day, 2).more, 1, 'and 1 more');
var p1s = [{ name: 'a', impact: 'P2' }, { name: 'b', impact: 'P1' }, { name: 'c', impact: 'P1' }, { name: 'd', impact: 'P1' }];
eq(F.dayShow(p1s, 2), { show: [{ name: 'b', impact: 'P1' }, { name: 'c', impact: 'P1' }], more: 2 }, 'more P1 than room: the first P1s by time');
eq(F.dayShow(day, 1).show.map(function (r) { return r.name; }), ['c'], 'room for 1: the P1');
if (bad.length) { console.log('FAIL ' + bad.length + '/' + n); bad.forEach(function (b) { console.log('  ' + b); }); process.exit(1); }
console.log('PASS ' + n + '/' + n);
