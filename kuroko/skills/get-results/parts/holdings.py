"""What you hold: how much hangs on a few names, and how many bets it really is. Names that fall on the same bad days are one bet."""
from math import comb

from .what import middle, pair_of

BAD, LUCK = 0.05, 0.05


def shares(data):
    """{name: percent of the money}. The same name in two accounts is one bet"""
    out, group = {}, {}
    for r in data:
        out[r["name"]] = out.get(r["name"], 0.0) + (r["value"] or 0.0)
        group[r["name"]] = r["group"] or group.get(r["name"], "")
    whole = sum(abs(v) for v in out.values())
    return ({k: 100 * v / whole for k, v in sorted(out.items(), key=lambda x: -abs(x[1])) if v}, group, whole) if whole else ({}, group, 0.0)


def bets_in(parts):
    """as if there were so many bets of the same size"""
    whole = sum(abs(p) for p in parts)
    return whole * whole / sum(p * p for p in parts) if parts else 0.0


def draws(values, k, least):
    """k days are drawn by luck: how often is the sum of their values `least` or more?"""
    n, kinds = len(values), {}
    for v in values:
        kinds[v] = kinds.get(v, 0) + 1
    now = {0: 1.0}                                                           # what is `least` or more is put together
    for _ in range(k):
        new = {}
        for total, p in now.items():
            for v, c in kinds.items():
                x = min(least, total + v)
                new[x] = new.get(x, 0.0) + p * c / n
        now = new
    return now.get(least, 0.0)


def together(share, prices):
    """which names fall on the same bad days? What everybody did that day is taken off first. None when the prices do not say it"""
    by = {pair_of(n)[0].upper(): {r[0].date(): r[4] for r in rows} for n, rows in prices.items()}
    names = [n for n in share if pair_of(n)[0].upper() in by]
    if len(names) < 5:
        return None
    get = {n: by[pair_of(n)[0].upper()] for n in names}
    count = {}
    for n in names:
        for d in get[n]:
            count[d] = count.get(d, 0) + 1
    days = sorted(d for d, k in count.items() if k == len(names))
    if len(days) < 120:
        return None
    move = {n: [(get[n][b] / get[n][a] - 1) * 100 for a, b in zip(days, days[1:])] for n in names}
    n_days, k = len(days) - 1, round((len(days) - 1) * BAD)
    usual = [middle([move[a][t] for a in names]) for t in range(n_days)]
    bad = {a: set(sorted(range(n_days), key=lambda t: move[a][t] - usual[t])[:k]) for a in names}
    both = {(a, b): len(bad[a] & bad[b]) for a in names for b in names if a != b}
    pairs, need = len(names) * (len(names) - 1) // 2, 1
    while pairs * sum(comb(k, x) * comb(n_days - k, k - x) for x in range(need, k + 1)) / comb(n_days, k) > LUCK:
        need += 1
    left, groups = set(names), []
    while len(left) > 1:                                                     # two that share so many days that it cannot be luck, and then every other one that falls with them
        top, a, b = max((both[a, b], a, b) for a in left for b in left if a < b)
        if top < need:
            break
        g, often = [a, b], [(t in bad[a]) + (t in bad[b]) for t in range(n_days)]
        left -= {a, b}
        while left:
            m = sum(often) / n_days
            c = max(left, key=lambda c: (sum(often[t] for t in bad[c]), c))
            if draws(often, k, sum(often[t] for t in bad[c])) * len(left) > LUCK or sum(often[t] for t in bad[c]) <= k * m:
                break
            g.append(c)
            left.discard(c)
            for t in bad[c]:
                often[t] += 1
        groups.append(g)
    groups += [[a] for a in left]
    tied = lambda a, b: 1.0 if a == b else max(0.0, (both[a, b] - k * k / n_days) / (k - k * k / n_days))
    whole_ = sum(abs(share[a]) for a in names)
    bets = whole_ ** 2 / sum(share[a] * share[b] * tied(a, b) for g in groups for a in g for b in g)      # names that share half of their bad days count as half a bet each
    groups.sort(key=lambda g: -sum(abs(share[a]) for a in g))
    whole = [sum(share[a] * move[a][t] for a in names) / 100 for t in range(n_days)]
    worst = sorted(range(n_days), key=lambda t: whole[t])[:10]
    lost = sum(whole[t] for t in worst)
    pairs_in = [both[a, b] for g in groups[:1] for a in g for b in g if a < b]
    return {"bets": bets, "shared": sum(pairs_in) / len(pairs_in) if pairs_in else 0.0, "groups": [sorted(g, key=lambda a: -abs(share[a])) for g in groups], "days": n_days, "need": need, "luck": k * k / n_days, "bad": k,
            "part": [sum(share[a] * move[a][t] for a in g for t in worst) / 100 / lost if lost else 0.0 for g in groups], "worst": [(days[t + 1], whole[t]) for t in worst], "missing": [n for n in share if n not in names]}
