#!/usr/bin/env python3
"""The program of count-the-bets. Forty names can be three bets: this finds what falls together on bad days, and proves what is behind it.

  python3 bets.py together book.csv prices.csv                      which names fall on the same days? Writes groups.csv and days.csv
  python3 bets.py reasons  groups.csv about.csv reasons.csv         does the reason stand in every text of the group, and not everywhere else too?
  python3 bets.py ask      reasons.csv                              writes questions.csv: only the words, for somebody who has not seen the groups
  python3 bets.py complete questions.csv about.csv who.csv          was every name looked at whose text has the word?
  python3 bets.py table    book.csv groups.csv days.csv reasons.csv who.csv      writes bets.csv and facts.csv

book.csv: name, share (percent of the money). prices.csv: date, name, close. about.csv: name, text.
"""
import csv
import re
import sys
from collections import defaultdict
from math import comb

BAD = 0.05                                                                   # the worst 5 of 100 days are bad days
LUCK = 0.05                                                                  # a pair counts when, by luck, no pair at all would do it in 19 of 20 books


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh, delimiter=max(",;\t|", key=head.count))]


def write(path, head, lines):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(lines)


def middle(xs):
    s, n = sorted(xs), len(xs)
    return (s[n // 2] + s[(n - 1) // 2]) / 2


def share_of(book):
    out = defaultdict(float)
    for r in rows(book):                                                     # the same name in two accounts is one bet
        out[r["name"]] += float(r["share"].replace("%", ""))
    if len(out) < 5:
        sys.exit("With fewer than five names there is nothing to count.")
    return out


def moves(prices, names):
    """{name: [its move on each day, in percent]}, only the days on which every name has a price"""
    close = defaultdict(dict)
    for r in rows(prices):
        if r["name"] in names:
            close[r["date"]][r["name"]] = float(r["close"])
    miss = [n for n in names if not any(n in d for d in close.values())]
    if miss:
        sys.exit(f"There are no prices for {', '.join(miss)}")
    days = [d for d in sorted(close) if len(close[d]) == len(names)]
    if len(days) < 250:
        late = min(names, key=lambda n: sum(n in d for d in close.values()))
        sys.exit(f"Only {len(days)} days have a price for every name, and it needs a year. {late} has the fewest")
    return days[1:], {n: [(close[b][n] / close[a][n] - 1) * 100 for a, b in zip(days, days[1:])] for n in names}


def together(book, prices):
    share = share_of(book)
    days, move = moves(prices, share)
    names, n = list(share), len(days)
    usual = [middle([move[a][t] for a in names]) for t in range(n)]          # what everybody did that day. That one bet, on the market, you know already
    k = round(n * BAD)
    bad = {a: set(sorted(range(n), key=lambda t: move[a][t] - usual[t])[:k]) for a in names}
    both = {(a, b): len(bad[a] & bad[b]) for a in names for b in names if a != b}
    pairs, need = len(names) * (len(names) - 1) // 2, 1
    while pairs * sum(comb(k, x) * comb(n - k, k - x) for x in range(need, k + 1)) / comb(n, k) > LUCK:
        need += 1
    groups = [[a] for a in names]
    while len(groups) > 1:                                                   # puts the two together that fall together most, as long as it cannot be luck
        far, i, j = max((sum(both[a, b] for a in g for b in h) / len(g) / len(h), -i, -j) for i, g in enumerate(groups) for j, h in enumerate(groups) if i < j)
        if far < need:
            break
        groups[-i] += groups.pop(-j)
    groups = sorted((g for g in groups if len(g) > 1), key=lambda g: -sum(share[a] for a in g))
    letter = {a: "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i] for i, g in enumerate(groups) for a in g}
    out = []
    for g in groups:
        for a in sorted(g, key=lambda a: -share[a]):
            out.append((letter[a], a, f"{share[a]:g}", round(sum(both[a, b] for b in g if b != a) / (len(g) - 1)), k, f"{k * k / n:.1f}"))
    write("groups.csv", ("group", "name", "share", "bad days together", "of its bad days", "by luck"), out)
    whole = [sum(share[a] * move[a][t] for a in names) / 100 for t in range(n)]
    worst = sorted(range(n), key=lambda t: whole[t])[:10]
    write("days.csv", ("name", *(days[t] for t in worst)), [(a, *(f"{share[a] * move[a][t] / 100:.4f}" for t in worst)) for a in names])
    print(f"{len(names)} names, {n} days, {len(groups)} groups with {len(letter)} names in them. A pair counts from {need} common bad days on, by luck it would be {k * k / n:.1f}.")


def flat(text):
    return re.sub(r"\s+", " ", text.replace("“", '"').replace("”", '"').replace("’", "'")).strip().lower()


def has(word, text):
    return re.search(rf"(?<!\w){re.escape(flat(word))}(?!\w)", flat(text)) is not None


def reasons(groups, about, said):
    text, group = {r["name"]: r["text"] for r in rows(about)}, defaultdict(list)
    for r in rows(groups):
        group[r["group"]].append(r["name"])
    got, bad = defaultdict(dict), []
    for r in rows(said):
        got[r["group"]][r["name"]] = r
    for g, names in group.items():
        for a in sorted(set(names) - set(got[g])):
            bad.append(f"group {g}: {a} is missing")
        words = {flat(r["word"]) for r in got[g].values()}
        if len(words) != 1 or not min(words, default=""):
            bad.append(f"group {g} needs one word that all of its rows have, and it has: {', '.join(sorted(words)) or 'none'}")
            continue
        word, none = words.pop(), []
        for a, r in got[g].items():
            if a not in names:
                bad.append(f"group {g}: {a} is not in it")
            elif r["quote"].lower() == "not found":
                none.append(a)
            elif flat(r["quote"]) not in flat(text.get(a, "")):
                bad.append(f"group {g}: the text of {a} does not say {r['quote'][:120]!r}")
            elif not has(word, r["quote"]):
                bad.append(f"group {g}: {word!r} does not stand in the quote of {a}")
        if len(none) > len(names) / 5:
            bad.append(f"group {g}: {word!r} was not found for {len(none)} of {len(names)}. Then it is not what they have in common")
        out = [a for a in text if a not in names]
        inside, outside = sum(has(word, text.get(a, "")) for a in names) / len(names), sum(has(word, text[a]) for a in out) / max(1, len(out))
        if outside > inside / 3:
            bad.append(f"group {g}: {word!r} explains nothing. It stands in the texts of {inside:.0%} of the group, and of {outside:.0%} of all the others too")
    if bad:
        sys.exit("\n".join(bad))


def ask(said):
    words = list(dict.fromkeys(r["word"] for r in rows(said)))
    write("questions.csv", ("nr", "word"), enumerate(words, 1))


def complete(questions, about, who):
    text, got, bad = {r["name"]: r["text"] for r in rows(about)}, {(flat(r["word"]), r["name"]): r for r in rows(who)}, []
    for q in rows(questions):
        for a, t in text.items():
            if has(q["word"], t) and (flat(q["word"]), a) not in got:
                bad.append(f"the text of {a} speaks of {q['word']}, and {a} is missing")
    for (w, a), r in got.items():
        if flat(r["quote"]) not in flat(text.get(a, "")) or not has(w, r["quote"]):
            bad.append(f"{a}, {r['word']}: its text does not say {r['quote'][:120]!r}, or the word does not stand in it")
        if r["how much"].lower() not in ("much", "little"):
            bad.append(f"{a}, {r['word']}: how much is {r['how much']!r}. It can be: much, little")
    if bad:
        sys.exit("\n".join(bad))


def bets_in(parts):
    """so many bets of the same size would be spread as much as these are"""
    parts = [max(0.0, p) for p in parts]
    return sum(parts) ** 2 / sum(p * p for p in parts) if any(parts) else 0.0


def table(book, groups, days, said, who):
    share, falls = share_of(book), {r["name"]: r["group"] for r in rows(groups)}
    word = {r["group"]: r["word"] for r in rows(said)}
    lost = {r["name"]: -sum(float(v) for k, v in r.items() if k != "name") for r in rows(days)}
    says, bet, out = defaultdict(dict), dict(falls), []
    for r in rows(who):
        says[r["name"]][flat(r["word"])] = r
    for a in share:                                                          # the text says that much hangs on it, and the prices do not know it yet
        for g, w in word.items():
            if a not in bet and says[a].get(flat(w), {}).get("how much", "").lower() == "much":
                bet[a] = g
    for a in sorted(share, key=lambda a: (bet.get(a, "~"), -share[a])):
        g = bet.get(a)
        r = says[a].get(flat(word[g])) if g else None
        r = r or next(iter(says[a].values()), None)
        how = ("both" if r and r["how much"].lower() == "much" else "only the prices") if a in falls else "only the text" if g else "alone"
        out.append((g or "", word.get(g, ""), a, f"{share[a]:g}", how, r["quote"] if r else ""))
    write("bets.csv", ("bet", "hangs on", "name", "share", "who says so", "quote"), out)
    part = defaultdict(float)
    for a, x in share.items():
        part[bet.get(a, a)] += x
    loss = defaultdict(float)
    for a, x in lost.items():
        loss[bet.get(a, a)] += x
    facts = [("names", len(share)), ("bets, if every name were one of its own", round(bets_in(share.values()), 1)), ("bets, with what hangs together", round(bets_in(part.values()), 1)),
             ("lost on the ten worst days, percent", round(sum(lost.values()), 2))]
    for g, w in word.items():
        mine = [a for a in share if bet.get(a) == g]
        facts += [(f"{w}: names", len(mine)), (f"{w}: percent of the money", round(part[g], 1)), (f"{w}: percent of the loss on the ten worst days", round(100 * loss[g] / sum(lost.values()), 1)),
                  (f"{w}: names that only the text knows", sum(a not in falls for a in mine))]
    write("facts.csv", ("what", "value"), facts)


RUN = {"together": (together, 2), "reasons": (reasons, 3), "ask": (ask, 1), "complete": (complete, 3), "table": (table, 5)}
if len(sys.argv) < 2 or sys.argv[1] not in RUN or len(sys.argv) != RUN[sys.argv[1]][1] + 2:
    sys.exit(__doc__)
try:
    RUN[sys.argv[1]][0](*sys.argv[2:])
except (KeyError, ValueError) as e:
    sys.exit(f"{type(e).__name__}: {e}. Do the files have the columns that they should have? See: python3 bets.py")
