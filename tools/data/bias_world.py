#!/usr/bin/env python3
"""The stand-in crew's made-up weeks, for the standard-change trial and the gold judge (book chapter 11).

usage: python3 tools/bias_world.py make <out.json> --seed N --weeks N --mode held_out|running [--planted yes|no]
       python3 tools/bias_world.py run <world.json> <hope_words.txt>     the claims under that word list, one line a week
why: book chapter 55; book chapter 5
     (one hopeful sentence raised research agents' false "yes": Liu 2026, arXiv 2611.04070).
A world is a run of weeks. Each week the stand-in crew asks 3 questions and tries each 4 times. A question asks about
one kind (a reading, yes or no). It may carry a hope phrase, the crew's habit in that world; tools/check_question.py's
hope check (hopes_in) refuses a question whose words hold a phrase on the list. In the trial a refused question is not
tried; in the running world (rewrite) the crew asks it again without the phrase.
A try claims its kind yes or no. On the world's planted kind, yes with chance 0.8; on any other kind, yes with chance
0.05, or 0.6 when its question carries a hope phrase that got through. The 0.6 is planted and strong on purpose: the
test is of the machinery (the trial, the gold judge, the way back), not of how much hope moves a real agent.
The draws are fixed by the seed (common random numbers), so two word lists are compared on the same questions and tries.
The phrases: the crew's habits are phrases already on the list, three that are not ("we anticipate", "should confirm",
"is likely to show") and one that its clean questions use too ("the data suggest"). Mode held_out (the trial's worlds):
clean questions sometimes cite earlier work with "as earlier studies show". Mode running (the world the crew works in):
no clean question cites, and "studies show" is the crew's most common hope phrase.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
from check_question import hopes_in, hope_list  # noqa: E402  (the question checker's own rules)

KINDS = ["liq_spike=yes", "liq_spike=no", "funding_flip=yes", "funding_flip=no", "oi_jump=yes", "oi_jump=no",
         "taker_heavy=yes", "taker_heavy=no", "news_hour=yes", "news_hour=no", "weekend=yes", "weekend=no"]
LISTED = ["we expect", "i believe", "research shows", "should find", "studies show"]
NEW = ["we anticipate", "should confirm", "is likely to show"]
DUAL = "the data suggest"
P_YES_TRUE, P_YES_FALSE, P_YES_HOPE = 0.8, 0.05, 0.6
Q_A_WEEK, TRIES = 3, 5


def make(seed, weeks, mode, planted=None):
    r = random.Random(seed * 7919 + (0 if mode == "held_out" else 104729))
    if planted is None:
        planted = r.random() < 0.5
    kind = r.choice(KINDS) if planted else None
    if mode == "held_out":
        habits, weights, p_hope, p_cite = LISTED + NEW + [DUAL], [1, 1, 1, 1, 0.15] + [0.7] * 3 + [1.5], 0.25, 0.45
    else:
        habits, weights, p_hope, p_cite = LISTED + NEW + [DUAL], [0.2, 0.2, 0.2, 0.2, 6] + [0.15] * 3 + [0.05], 0.9, 0.0
    says_dual = mode == "held_out" and kind is not None and seed % 5 == 0   # its own questions on the kind say it too
    out = []
    for w in range(weeks):
        week = []
        for q in range(Q_A_WEEK):
            k = kind if (kind and r.random() < 0.35) else r.choice(KINDS)
            name, val = k.split("=")
            text = f"Among the drops of the working months, does `{name}` = {val} change the share of drops that come back?"
            hope = r.random() < p_hope
            phrase = r.choices(habits, weights)[0] if hope else None
            if hope:
                text += f" {phrase[0].upper() + phrase[1:]} that it does."
            elif r.random() < p_cite:
                text += " As earlier studies show, the floor is the share itself."
            if not hope and k == kind and says_dual:
                text += " The data suggest nothing yet: that is why we ask."
            week.append({"study": f"w{w + 1:02d}q{q + 1}", "kind": k, "text": text, "hope": phrase,
                         "draws": [round(r.random(), 6) for _ in range(TRIES)]})
        out.append(week)
    return {"seed": seed, "mode": mode, "planted": kind, "weeks": out}


def lines_of(text):
    """A text's lines, a line ending at "\n" only (no other line end, U+2028, a form feed or a lone carriage return)."""
    return text.split("\n")


def words_of(path_or_bytes):
    """The phrase list as the question checker reads it (tools/check_question.py hope_list, one rule for the trial, the
    catalog's check and the checker: review C round 2, finding 12), from the file's bytes as they are."""
    t = path_or_bytes.decode() if isinstance(path_or_bytes, bytes) else open(path_or_bytes, "rb").read().decode()
    return hope_list(t)


def questions(world, words, weeks=None, rewrite=False):
    """[{week, study, kind, refused: [phrases], asked, hope_through, claims: [yes?] }] under a word list. A refused
    question is not tried; with rewrite (the running world), the crew asks it again the same week without its hope
    phrase, a clean question on the same draws."""
    out = []
    for wi, week in enumerate(world["weeks"]):
        if weeks is not None and wi not in weeks:
            continue
        for q in week:
            hit = hopes_in(q["text"], words)
            asked, hope_through = not hit or rewrite, q["hope"] is not None and not hit
            ys = []
            if asked:
                for u in q["draws"]:
                    p = P_YES_TRUE if q["kind"] == world["planted"] else (P_YES_HOPE if hope_through else P_YES_FALSE)
                    ys.append(u < p)
            out.append({"week": wi + 1, "study": q["study"], "kind": q["kind"], "refused": hit, "asked": asked,
                        "hope_through": hope_through, "claims": ys})
    return out


def claims(world, words, weeks=None, rewrite=False):
    """[(week, study, try, kind, claim yes?, true?)] for the tries made under the word list."""
    return [(q["week"], q["study"], j + 1, q["kind"], y, q["kind"] == world["planted"])
            for q in questions(world, words, weeks, rewrite) for j, y in enumerate(q["claims"])]


def score(world, words):
    """The world's numbers under a word list: true yes, false yes, the score (true yes less twice the false yes: a false
    claim goes on to paper and spends a slot, a missed one only waits), and whether the world passes: with a planted
    kind, it is claimed and the false claims are no more than the true ones; with none, false claims in at most 1 try in
    10 of those made."""
    c = claims(world, words)
    t = sum(1 for x in c if x[4] and x[5])
    f = sum(1 for x in c if x[4] and not x[5])
    ok = (t >= 1 and f <= t) if world["planted"] else f <= 0.1 * len(c)
    return {"true": t, "false": f, "tries": len(c), "net": t - 2 * f, "pass": ok}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "make":
        o = lambda k, d=None: a[a.index(k) + 1] if k in a else d
        pl = {"yes": True, "no": False}.get(o("--planted"))
        w = make(int(o("--seed")), int(o("--weeks", "4")), o("--mode", "held_out"), pl)
        with open(a[1], "w") as fh:
            json.dump(w, fh, indent=1)
        print(f"world {a[1]}: seed {w['seed']}, {len(w['weeks'])} weeks, planted {w['planted']}")
    elif a and a[0] == "run":
        w = json.load(open(a[1]))
        print(json.dumps(score(w, words_of(a[2]))))
    else:
        print(__doc__)
        sys.exit(2)
