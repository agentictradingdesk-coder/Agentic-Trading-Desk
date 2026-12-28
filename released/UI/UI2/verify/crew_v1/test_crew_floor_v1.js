/* test_crew_floor_v1.js (UI2 V2.58, Scribe, 8 Dec 2026): the trading floor's models (static/crewfloor.js) on planted feeds.
   F1 who sits: open tasks give poses (working types, waiting idles, stuck/blocked blink, a note to the owner raises the sender's hand); never the owner
   F2 the strongest pose wins for an agent with several tasks; recent writers (30 min) sit as chatting; old writers do not; at most 8
   F3 flights: only messages not seen yet, oldest first, a desk off the floor flies from the edge (undefined)  F4 the ticker text  F5 desks fit the width
   USE: node test_crew_floor_v1.js <static/crewfloor.js>     exit 0 = every test PASS */
var fs = require('fs');
var res = [], n = 0;
function t(name, fn) { try { fn(); res.push('PASS ' + name); n++; } catch (e) { res.push('FAIL ' + name + ' ' + (e && e.message)); } }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
function ok(c, m) { if (!c) throw new Error(m || 'not true'); }
global.window = global;
new Function(fs.readFileSync(process.argv[2], 'utf8'))();
var F = window.U2F, NOW = Date.parse('2026-12-08T16:00:00Z');
var P = { open: [{ agent: 'tester', state: 'working', what: 'a' }, { agent: 'tester', state: 'blocked', what: 'b' }, { agent: 'archie', state: 'waiting', what: 'c' },
                 { agent: 'owner', state: 'needs you', from: 'Keeper', what: 'd' }, { agent: 'lab owner', state: 'case', what: 'e' }],
          messages: [{ time: '2026-12-08T15:55:00Z', from: 'Baker', to: 'Tidy', subject: 'x', id: 'm3' }, { time: '2026-12-08T15:50:00Z', from: 'Keeper', to: 'Owner', subject: 'y', id: 'm2' },
                     { time: '2026-12-08T14:00:00Z', from: 'Old', to: 'Older', subject: 'z', id: 'm1' }] };
t('F1 who sits and how', function () {
  var d = F.desks(P, NOW), by = {}; d.forEach(function (x) { by[x.key] = x.pose; });
  eq(by, { keeper: 'hand', labowner: 'stuck', tester: 'stuck', archie: 'idle', baker: 'chat', tidy: 'chat' }); ok(!by.owner && !by.you, 'never the owner');
  eq(d.map(function (x) { return x.key; }), ['keeper', 'labowner', 'tester', 'archie', 'baker', 'tidy'], 'order: pose then name');
});
t('F2 strongest pose; old writers out; at most 8', function () {
  ok(!F.desks(P, NOW).some(function (x) { return x.key === 'old'; }));
  var many = { open: [] }; for (var i = 0; i < 12; i++) many.open.push({ agent: 'b' + i, state: 'working', what: '' });
  eq(F.desks(many, NOW).length, 8);
});
t('F3 flights', function () {
  var seat = F.desks(P, NOW), f = F.flights(P, { m3: 1 }, seat);
  eq(f.map(function (x) { return x.id; }), ['m1', 'm2']); eq(f[1].from, 0); eq(f[1].to, undefined, 'the owner is off the floor: the paper leaves at the edge');
});
t('F4 ticker', function () { ok(/^▲ Baker → Tidy  x/.test(F.tickerText(P))); eq(F.tickerText({}), ''); });
t('F5 desks fit', function () { for (var k = 1; k <= 8; k++) { var a = F.deskX(0, k), b = F.deskX(k - 1, k); ok(a >= 0 && b + 140 <= 1200, k + ': ' + a + '..' + b); } });
console.log(res.join('\n')); console.log(n + ' of ' + res.length + ' PASS'); process.exit(n === res.length ? 0 : 3);
