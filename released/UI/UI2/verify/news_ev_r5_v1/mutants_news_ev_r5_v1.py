#!/usr/bin/env python3
"""mutants_news_ev_r5_v1.py (UI seat, 31 Oct 2026; UI2 V2.24, refactor R5): planted bugs in the event drawer's spec
(static/news.js NEWS_CAL.evFields); each must make test_news_ev_r5_v1.js fail. Writes each mutant into <work folder> (a copy of news.js),
never into the page. USE: python3 -B mutants_news_ev_r5_v1.py <node> <test_news_ev_r5_v1.js> <static/u2chart.js> <static/news.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('a field dropped', "             ['status', r.status || none('no status', 'the file gives this event no status')],\n", ""),
 ('two fields swapped', "['kind', r.stream === 'TRADFI' ? 'macro (traditional markets)' : 'crypto'],\n             ['coin', r.coin === 'MARKET' ? 'the whole market' : (r.coin || none('no coin', 'the event names no coin'))],",
  "['coin', r.coin === 'MARKET' ? 'the whole market' : (r.coin || none('no coin', 'the event names no coin'))],\n             ['kind', r.stream === 'TRADFI' ? 'macro (traditional markets)' : 'crypto'],"),
 ('the whole market word lost', "r.coin === 'MARKET' ? 'the whole market' : (r.coin || none(", "r.coin === 'MARKET' ? 'MARKET' : (r.coin || none("),
 ('empty status as a blank', "r.status || none('no status', 'the file gives this event no status')", "r.status || ''"),
 ('field cell not muted', "cell_class: function () { return 'src'; } }", "cell_class: function () { return null; } }"),
 ('source file dropped from the hover', "read_from: readFrom || '', maxH: 0, sortKey: null,", "read_from: '', maxH: 0, sortKey: null,"),
 ('P2 words changed', "r.impact === 'P2' ? 'P2, medium: a mark at the time' : (r.impact || '')", "r.impact === 'P2' ? 'P2' : (r.impact || '')"),
 ('rows sorted by value', "read_from: readFrom || '', maxH: 0, sortKey: null,", "read_from: readFrom || '', maxH: 0, sortKey: 'value',"),
]


def main():
    node, test, kit, news, work = sys.argv[1:6]
    os.makedirs(work, exist_ok=True)
    base = open(news, encoding='utf-8').read()
    alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_news.js' % i)
        open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, kit, p], capture_output=True, text=True).returncode != 0
        alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, kit, news], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real page) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
