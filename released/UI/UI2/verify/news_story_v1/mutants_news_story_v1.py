#!/usr/bin/env python3
"""mutants_news_story_v1.py (UI seat, 31 Oct 2026; UI2 V2.17, refactor R5): planted bugs in the News story table's spec
(static/news.js NEWS_CAL.storySpec); each must make test_news_story_v1.js fail. Writes each mutant into <work folder> (a copy of news.js),
never into the page. USE: python3 -B mutants_news_story_v1.py <node> <test_news_story_v1.js> <static/u2chart.js> <static/news.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('NEW marker dropped', "seen: (isNew ? '\\u2691 NEW ' : '') + hmsUs(r.known_at_utc)", "seen: hmsUs(r.known_at_utc)"),
 ('P1 colour lost', "P1: ['\\u2691 P1 alert', 'crit', 1]", "P1: ['\\u2691 P1 alert', null, 1]"),
 ('no coin shown as a blank', "coin: r.coin ? r.coin : { word: 'HAVE', show: 'no coin', why: 'the story names no coin' }", "coin: r.coin || ''"),
 ('row hover dropped', "row_title: function (r) { return r._title; }", "row_title: function (r) { return ''; }"),
 ('NEW row not highlighted', "row_class: function (r) { return r._new ? 'new' : null; }", "row_class: function (r) { return null; }"),
 ('sort by the printed time', "{ key: 'seen', name: 'seen', unit: 'UTC', kind: 'time', order: 'known_at_utc' }", "{ key: 'seen', name: 'seen', unit: 'UTC', kind: 'time' }"),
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
