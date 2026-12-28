#!/usr/bin/env python3
"""mutants_news_cal_v1.py -- UI 28 Oct 2026 (V2.20/V2.21: + 6 of dayShow): each mutant of NEWS_CAL (static/news.js) must make test_news_cal_v1.js FAIL. Run: python3 -B mutants_news_cal_v1.py <news.js>"""
import os, shutil, subprocess, sys, tempfile
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
M = [("var first = Date.UTC(year, month, 1), wd = (new Date(first).getUTCDay() + 6) % 7,", "var first = Date.UTC(year, month, 1), wd = new Date(first).getUTCDay(),"),
     ("if (w >= 4 && !row.some(function (c) { return c.inMonth; })) break;", ""),
     ("if (p1only) out = out.filter(function (r) { return r.impact === 'P1'; });", ""),
     ("return Number(a.time_utc) - Number(b.time_utc) || String(a.name).localeCompare(String(b.name));", "return Number(a.time_utc) - Number(b.time_utc);"),
     ("var fut = rows.filter(function (r) { return evMs(r) >= nowMs; });", "var fut = rows.filter(function (r) { return evMs(r) > nowMs; });"),
     ("function evMs(r) { return Number(r.time_utc) / 1000; }", "function evMs(r) { return Number(r.time_utc) / 1000 + 3600000; }"),
     ("if (key === dayKey(nowMs + DAY)) return 'Tomorrow';", ""),
     ("var start = midnight - (wd + 7 * (back - (shift || 0))) * DAY, weeks = [];", "var start = midnight - (wd + 7 * back) * DAY, weeks = [];"),
     ("if (which !== 'macro') (cal.crypto || []).forEach(function (r) { out.push(r); });", "(cal.crypto || []).forEach(function (r) { out.push(r); });"),
     ("var m = max == null ? 2 : max, l = list || [];", "var m = max == null ? 3 : max, l = list || [];"),
     ("if (l.length <= m) return { show: l.slice(), more: 0 };", "if (l.length <= m + 1) return { show: l.slice(), more: 0 };"),
     ("return { show: pick.map(function (i) { return l[i]; }), more: l.length - pick.length };", "return { show: pick.map(function (i) { return l[i]; }), more: l.length };"),
     ("l.forEach(function (r, i) { if (r.impact === 'P1' && pick.length < m) pick.push(i); });", ""),
     ("pick.sort(function (a, b) { return a - b; });", ""),
     ("l.forEach(function (r, i) { if (r.impact === 'P1' && pick.length < m) pick.push(i); });", "l.forEach(function (r, i) { if (r.impact === 'P1') pick.push(i); });")]
k = 0
for o, n in M:
    s = open(SRC).read(); assert s.count(o) == 1, o[:50]
    d = tempfile.mkdtemp(); f = os.path.join(d, 'news.js'); open(f, 'w').write(s.replace(o, n))
    r = subprocess.run(['node', os.path.join(HERE, 'test_news_cal_v1.js'), f], capture_output=True, text=True); shutil.rmtree(d)
    ok = r.returncode != 0; k += ok; print('KILLED' if ok else 'SURVIVED', o[:70])
print('MUTANTS %d/%d killed' % (k, len(M))); sys.exit(0 if k == len(M) else 1)
