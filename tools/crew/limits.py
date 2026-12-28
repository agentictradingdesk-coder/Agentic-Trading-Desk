#!/usr/bin/env python3
"""The owner's limits, checked before every order of the paper account is written (book chapter 23).

usage: python3 tools/limits.py status --ops <ops> [--at YYYY-MM-DDTHH:00:00]   the account as the limits see it
       python3 tools/limits.py recheck --ops <ops>                            every accepted order rechecked: PASS/FAIL
       python3 tools/limits.py reset --ops <ops> --why <text> [--now T]       the owner: a new peak after a HALT for L8
why: book chapter 23; the owner's
     limits of 3 Dec 2026 (book Part 8) and his calls of 3 Dec
     20:24Z (docs/OWNER_CALLS_P8_20261203.md: the risk ladder, the risk of what the account holds now, no order larger
     than the account, the 50-coin market list); RTS 6 Art 15 (pre-trade
     controls: price collars, maximum order value, message limits, an execution throttle re-enabled only by designated
     staff, every order counted at once); SEC 15c3-5 (c) and (d) (thresholds checked before entry, under the firm's direct
     and exclusive control).
The account is the ops folder that holds the running system (ops/MORNING.toml) and the owner's ops/LIMITS.toml; its
strategies are the paper studies under it (LIMITS.toml [account] ledgers). A research try's paper record under work/ is
not the account: it places no order on it. tools/paper.py sends every order of an account study here before it writes
the order's line: submit() checks the order against every clause, counting every order of every strategy at once, and
writes exactly one line: a decision to take (with its size) when every clause holds, or a refused line naming each
clause broken. Nothing is written first and checked after.
The clauses (ids as in LIMITS.toml):
  L0 the limits file is missing, unreadable or outside what the owner allows (a number not finite or out of its range
     included): every order is refused (fail closed)
  L1 the coin is on the research list               L2 the price is within collar_pct of the coin's last price
  L3 the stop is set, at stop_sigmas of the coin's usual hourly move (measured on the months before), before entry
  L4 the worst known loss at the stop (size x worst_known_pct) is at most the strategy's risk of the account: risk_pct
     for a strategy proven on the ladder (its newest move in <ops>/LIFECYCLE.tsv at or before the order's hour went to
     paper-full or live-candidate: tools/lifecycle.py, book chapter 60), risk_new_pct for any other; a ladder
     record that fails its own check (tools/lifecycle.py check) sizes every strategy as new
  L5 at most max_open positions open at once, across every strategy (a paper position lasts from its hour to the next,
     and until a settle or unsettled line closes it: an exit due but not settled yet still holds the slot)
  L6, L7 at most max_orders_hour / max_orders_day orders sent by one strategy, refused ones included (they are messages)
  L8 the account's fall from its peak is below max_fall_pct: at or past it, ops/HALT is written and nothing new is
     decided until the owner resets the peak (reset) and lifts HALT
  L9 not a duplicate: the same strategy, coin, hour and side already accepted
  L10 the strategy is not throttled: throttle_after refusals for L6 or L7 within 24 hours write ops/THROTTLED/<strategy>,
     which only the owner removes
  L11 the order's value (size_usd) is at most max_order_pct of the account
  HALT ops/HALT is not set, read again just before the order's line (a HALT set after the check refuses the order)
submit() holds the account's lock (<ops>/ACCOUNT.LOCK, exclusive) from its read of the account to the order's line: two
strategies stepped at once are checked one after the other, never both against the account before either line.
"The account" in L4 and L11 is what it holds at the order's hour: paper_usd plus every trade settled by then, never the
starting paper_usd. size_for() sizes an order to the strategy's risk of it and to at most max_order_pct of it.
[coins] market is the list of coins the market readings are made from (book chapter 63); it is never traded (L1
reads [coins] allowed), and every allowed coin must be on it.
Paper only: nothing here can reach an exchange or move money.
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
import datetime as dt
import fcntl
import glob
import hashlib
import math
import os
import sys
import tomllib

sys.path.insert(0, os.path.dirname(_TOOLFILE))

NAMES = {"L0": "limits unreadable", "L1": "coin", "L2": "collar", "L3": "stop", "L4": "risk at the stop",
         "L5": "open positions", "L6": "orders per hour", "L7": "orders per day", "L8": "fall from the peak",
         "L9": "duplicate", "L10": "throttled", "L11": "order value",
         "HALT": "the desk is halted (ops/HALT)"}
ORDER_KEYS = ("strategy", "coin", "when", "side", "price", "last_price", "stop_sigmas", "sigma", "worst_known_pct", "size_usd")


def clause(cid):
    return f"{cid} {NAMES[cid]}"


def limits_path(ops):
    return os.path.join(ops, "LIMITS.toml")


def account_ops(study):
    """The ops folder whose account a study belongs to: the nearest folder above it holding MORNING.toml (the running
    system), or None for a study outside every account (a research try's paper record)."""
    d = os.path.dirname(os.path.realpath(study))
    for _ in range(12):
        if os.path.isfile(os.path.join(d, "MORNING.toml")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up
    return None


def fingerprint(ops):
    try:
        with open(limits_path(ops), "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()[:16]
    except OSError:
        return None


def load(ops):
    """(the limits, '') or (None, why): a file that is missing, unreadable or outside the owner's bounds is no limits."""
    try:
        with open(limits_path(ops), "rb") as fh:
            c = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError) as e:
        return None, f"ops/LIMITS.toml cannot be read ({e.__class__.__name__})"
    try:
        lo, hi = c["position"]["risk_pct_allowed"]
        conf = {"paper_usd": float(c["account"]["paper_usd"]), "ledgers": c["account"]["ledgers"],
                "max_open": int(c["position"]["max_open"]), "risk_pct": float(c["position"]["risk_pct"]),
                "risk_new_pct": float(c["position"]["risk_new_pct"]),
                "stop_sigmas": float(c["position"]["stop_sigmas"]), "max_fall_pct": float(c["peak"]["max_fall_pct"]),
                "coins": list(c["coins"]["allowed"]), "market": c["coins"]["market"], "collar_pct": float(c["orders"]["collar_pct"]),
                "max_order_pct": float(c["orders"]["max_order_pct"]),
                "max_orders_hour": int(c["orders"]["max_orders_hour"]), "max_orders_day": int(c["orders"]["max_orders_day"]),
                "throttle_after": int(c["orders"]["throttle_after"]), "night_budget_usd": c.get("agents", {}).get("night_budget_usd")}
        lo, hi = float(lo), float(hi)
    except (KeyError, TypeError, ValueError, OverflowError) as e:
        return None, f"ops/LIMITS.toml lacks a limit or holds one that is not a number ({e})"
    nums = [lo, hi] + [conf[k] for k in ("paper_usd", "risk_pct", "risk_new_pct", "stop_sigmas", "max_fall_pct", "collar_pct", "max_order_pct")]
    if not all(math.isfinite(x) for x in nums) or not (0 < lo <= conf["risk_new_pct"] <= conf["risk_pct"] <= hi <= 100) \
            or conf["paper_usd"] <= 0 or conf["max_open"] < 0 or conf["stop_sigmas"] <= 0 or not (0 < conf["max_fall_pct"] < 100) \
            or not (0 < conf["collar_pct"] <= 100) or not (0 < conf["max_order_pct"] <= 100) \
            or min(conf["max_orders_hour"], conf["max_orders_day"], conf["throttle_after"]) < 0:
        return None, ("ops/LIMITS.toml holds a value outside what the owner allows (every number finite; risk_new_pct and risk_pct "
                      "within risk_pct_allowed, itself above 0 and at most 100, new at most proven; collar_pct and max_order_pct "
                      "above 0 and at most 100; positive sizes; counts not below 0)")
    mk = conf["market"]
    if not (isinstance(mk, list) and mk and all(isinstance(x, str) and x.strip() == x and x for x in mk) and len(set(mk)) == len(mk)
            and set(conf["coins"]) <= set(mk)):
        return None, "ops/LIMITS.toml [coins] market is not a list of distinct coin names holding every allowed coin"
    return conf, ""


def market(ops):
    """The coins the market readings are made from (LIMITS.toml [coins] market), or None when the limits cannot be read."""
    conf, _ = load(ops)
    return list(conf["market"]) if conf else None


def ledger_paths(ops, conf):
    """{strategy: ledger path} of every strategy of the account."""
    out = {}
    for p in sorted(glob.glob(os.path.join(ops, conf["ledgers"]))):
        out[os.path.basename(os.path.dirname(os.path.dirname(p)))] = p
    return out


def read_lines(path):
    import paper
    return paper.read_ledger(os.path.dirname(os.path.dirname(path)))


def hour_of(t):
    return t[:13] + ":00:00"


def parse_hour(t):
    return dt.datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S")


def resets(ops):
    """[(time, why)] of the owner's peak resets."""
    p = os.path.join(ops, "PEAK_RESETS.tsv")
    out = []
    if os.path.isfile(p):
        with open(p) as fh:
            for ln in fh:
                f = ln.rstrip("\n").split("\t")
                if len(f) >= 2 and not ln.startswith("utc"):
                    out.append((f[0], f[-1]))
    return out


def state(ops, conf, at):
    """The account at hour `at`, every strategy counted at once: open positions, orders sent this hour and day per
    strategy, accepted order keys, message-limit refusals in the last 24 hours, equity, peak and the fall from it."""
    st = {"open": [], "hour": {}, "day": {}, "keys": set(), "msg_refusals": {}, "settles": [], "at": at}
    t = parse_hour(at)
    earlier, closed = [], set()
    for strat, p in ledger_paths(ops, conf).items():
        for l in read_lines(p):
            typ = l.get("type")
            if typ == "settle" and l.get("at", "") <= at:
                st["settles"].append((l["at"], float(l.get("net_usd") or 0.0)))
            if typ in ("settle", "unsettled") and l.get("at", "") <= at:
                closed.add((strat, l.get("subject"), l.get("when")))
            sent = (typ == "decide" and l.get("take") == "yes" and "order" in l) or typ == "refused"
            if not sent:
                continue
            if typ == "decide":
                st["keys"].add((strat, l["subject"], l["when"], l["order"].get("side", "buy")))
                if l["when"] == hour_of(at):
                    st["open"].append((strat, l["subject"], l["when"]))
                elif l["when"] < hour_of(at):
                    earlier.append((strat, l["subject"], l["when"]))
            sent_at = l.get("at", "")
            if hour_of(sent_at) == hour_of(at):
                st["hour"][strat] = st["hour"].get(strat, 0) + 1
            if sent_at[:10] == at[:10] and sent_at <= at:      # the day's messages up to the order's own time
                st["day"][strat] = st["day"].get(strat, 0) + 1
            if typ == "refused" and any(c.startswith(("L6", "L7")) for c in l.get("clauses", [])):
                if t - dt.timedelta(hours=24) <= parse_hour(sent_at) <= t:
                    st["msg_refusals"][strat] = st["msg_refusals"].get(strat, 0) + 1
    # a take of an earlier hour that no settle or unsettled line closes yet is still open: its exit is due but its result
    # is not in the account, so no order is sized on a balance without it or placed ahead of its loss (review C #3)
    st["open"] += [k for k in earlier if k not in closed]
    eq, peak = account_curve(conf, st["settles"], resets(ops), at)
    st["equity"], st["peak"] = eq, peak
    st["fall_pct"] = 0.0 if peak <= 0 else max(0.0, 100 * (peak - eq) / peak)
    return st


def account_curve(conf, settles, reset_list, at):
    """(equity now, peak since the last reset at or before `at`): the paper account plus every settled trade, in order."""
    last = max((r[0] for r in reset_list if r[0] <= at), default="")
    eq = peak = conf["paper_usd"]
    for when, usd in sorted(settles):
        eq += usd
        peak = eq if when <= last else max(peak, eq)     # up to the last reset, the peak is the equity at the reset
    return round(eq, 2), round(peak, 2)


def ladder_stage(ops, strategy, at):
    """(the strategy's stage on the ladder at `at`, why): its newest move in <ops>/LIFECYCLE.tsv stamped at or before `at`
    ('-' when it has none). A record that fails tools/lifecycle.py's own check (a chain broken, a line removed) gives '-'
    for every strategy, with the reason: an edited record never raises a strategy's risk."""
    p = os.path.join(ops, "LIFECYCLE.tsv")
    if not os.path.isfile(p):
        return "-", ""
    try:
        import lifecycle
    except ImportError:
        return "-", "the ladder's record cannot be checked here (no tools/lifecycle.py)"
    lab = os.path.dirname(os.path.abspath(ops))
    if os.path.realpath(lifecycle.ledger_path(lab)) != os.path.realpath(p):
        return "-", "the ladder's record is not where tools/lifecycle.py keeps it"
    fails = lifecycle.check(lab)
    if fails:
        return "-", "the ladder's record fails its check (" + fails[0] + "): every strategy is sized as new"
    got = "-"
    for r in lifecycle.lines(lab):
        if r["strategy"] == strategy and r["utc"].rstrip("Z") <= at[:19]:
            got = r["to"]
    return got, ""


PROVEN = ("paper-full", "live-candidate")      # chapter 4's stages at full risk (tools/lifecycle.py risk_of)


def sizing(ops, conf, strategy, at):
    """What the order of a strategy at hour `at` is sized on: the account's equity then (paper_usd plus every trade settled
    by `at`), the strategy's stage on the ladder then, and its risk: risk_pct when proven, risk_new_pct otherwise."""
    st = state(ops, conf, at)
    stage, why = ladder_stage(ops, strategy, at)
    risk = conf["risk_pct"] if stage in PROVEN else conf["risk_new_pct"]
    return {"equity_usd": st["equity"], "stage": stage, "risk_pct": risk, "max_order_usd": order_cap(conf, st["equity"]),
            **({"ladder_why": why} if why else {})}


def order_cap(conf, equity):
    """L11: the largest order the account allows now, in dollars (max_order_pct of what it holds, rounded down to the cent)."""
    return max(0.0, math.floor(100 * equity * conf["max_order_pct"] / 100 + 1e-6) / 100)


def check(order, conf, st, ops):
    """The clauses the order breaks ([] when it may be written). The order: ORDER_KEYS."""
    if conf is None:
        return [clause("L0")]
    bad = []
    strat = order["strategy"]
    if os.path.exists(os.path.join(ops, "THROTTLED", strat)):
        bad.append(clause("L10"))
    if order.get("coin") not in conf["coins"]:
        bad.append(clause("L1"))
    p, last = order.get("price"), order.get("last_price")
    if not (isinstance(p, (int, float)) and isinstance(last, (int, float)) and last > 0 and math.isfinite(p)
            and abs(p / last - 1) * 100 <= conf["collar_pct"] + 1e-9):
        bad.append(clause("L2"))
    k, sigma, wk = order.get("stop_sigmas"), order.get("sigma"), order.get("worst_known_pct")
    if not (isinstance(k, (int, float)) and abs(k - conf["stop_sigmas"]) < 1e-9 and isinstance(sigma, (int, float))
            and sigma > 0 and math.isfinite(sigma) and isinstance(wk, (int, float)) and wk > 0):
        bad.append(clause("L3"))
    size = order.get("size_usd")
    z = sizing(ops, conf, strat, st["at"])
    risk_cap = z["equity_usd"] * z["risk_pct"] / 100
    if not (isinstance(size, (int, float)) and size > 0 and isinstance(wk, (int, float)) and wk > 0
            and size * wk / 100 <= risk_cap + 0.005):
        bad.append(clause("L4"))
    if len(st["open"]) >= conf["max_open"]:
        bad.append(clause("L5"))
    if st["hour"].get(strat, 0) >= conf["max_orders_hour"]:
        bad.append(clause("L6"))
    if st["day"].get(strat, 0) >= conf["max_orders_day"]:
        bad.append(clause("L7"))
    if st["fall_pct"] >= conf["max_fall_pct"] - 1e-9:
        bad.append(clause("L8"))
    if (strat, order.get("coin"), order.get("when"), order.get("side", "buy")) in st["keys"]:
        bad.append(clause("L9"))
    if not (isinstance(size, (int, float)) and size <= z["equity_usd"] * conf["max_order_pct"] / 100 + 0.005):
        bad.append(clause("L11"))
    return bad


def size_for(conf, worst_known_pct, equity_usd, risk_pct):
    """The position's size: risk_pct of what the account holds (equity_usd) divided by the trade's worst known loss at
    the stop, rounded down to the cent (tools/size.py's line: a stopped trade costs the risk share and no more), and at
    most the largest order the account allows (L11). Use sizing() for the equity and the risk of an order's hour."""
    return min(math.floor(100 * equity_usd * risk_pct / worst_known_pct) / 100, order_cap(conf, equity_usd))


def peak_guard(ops, conf, at, now_line=None):
    """Write ops/HALT when the account's fall from its peak reaches max_fall_pct; returns the reason or ''."""
    if conf is None:
        return ""
    st = state(ops, conf, at)
    if st["fall_pct"] < conf["max_fall_pct"] - 1e-9:
        return ""
    why = (f"L8 fall from the peak: {st['fall_pct']:.2f}% (peak {st['peak']:.2f}, now {st['equity']:.2f}; limit "
           f"{conf['max_fall_pct']:g}%), at {at}. The owner resets: python3 tools/limits.py reset --ops <ops> --why ...; then removes ops/HALT")
    hp = os.path.join(ops, "HALT")
    if not os.path.exists(hp):
        with open(hp, "w") as fh:
            fh.write(why + "\n")
    return why


def account_lock(ops):
    """The account's lock (<ops>/ACCOUNT.LOCK), exclusive: submit holds it from its read of the account through the check to
    the order's one line, so two strategies stepped at once never both take the one slot (review C round 2 #1, W30)."""
    fh = open(os.path.join(ops, "ACCOUNT.LOCK"), "a")
    fcntl.flock(fh, fcntl.LOCK_EX)
    return fh


def submit(ops, study, order, tried, at):
    """Check one order and write its one line in the strategy's ledger: the decision to take, or the refusal. Returns
    (line, clauses). The ledger's append is tools/paper.py's (the chain). The account's lock is held from the read of the
    account to the line, and ops/HALT is read again just before the line: a HALT set after the check refuses the order."""
    with account_lock(ops):
        return _submit(ops, study, order, tried, at)


def _submit(ops, study, order, tried, at):
    import paper
    conf, why = load(ops)
    st = state(ops, conf, at) if conf else None
    bad = check(order, conf, st, ops) if conf else [clause("L0")]
    z = None if bad else sizing(ops, conf, order["strategy"], at)      # the receipt's balance, stage and risk
    if any(os.path.exists(h) for h in (os.path.join(ops, "HALT"), paper.HALT)):    # read again just before the line (round 2 #5)
        bad = bad + [clause("HALT")]
    if bad:
        line = paper.append(study, {"type": "refused", "at": at, "subject": order["coin"], "when": order["when"],
                                    "clauses": bad, "order": {k: order.get(k) for k in ORDER_KEYS},
                                    **({"why": why} if why else {}), **tried})
        if conf and any(c.startswith(("L6", "L7")) for c in bad):
            n = state(ops, conf, at)["msg_refusals"].get(order["strategy"], 0)
            if n >= conf["throttle_after"]:
                throttle(ops, order["strategy"], f"{n} refusals for orders per hour or day within 24 hours (limit "
                                                 f"{conf['throttle_after']}), the last at {at}")
        return line, bad
    risk = round(order["size_usd"] * order["worst_known_pct"] / 100, 2)
    import trade
    decision = order.get("decision") or {           # what the settlement will use: the order's own price, move and costs
        "entry_price": order["price"], "sigma": order["sigma"], "reason": "an order sent without a decision record",
        "costs": {k: v for k, v in dict(trade.settings(), stop_sigmas=order["stop_sigmas"], trade_usd=order["size_usd"]).items()
                  if k in ("fee_pct", "half_spread_pct", "stop_slip_pct", "stop_sigmas", "trade_usd")}}
    line = paper.append(study, {"type": "decide", "at": at, "subject": order["coin"], "when": order["when"], **tried,
                                **decision, "take": "yes",
                                "order": {"side": order.get("side", "buy"), "size_usd": order["size_usd"], "risk_usd": risk,
                                          "stop_sigmas": order["stop_sigmas"], "worst_known_pct": order["worst_known_pct"],
                                          "equity_usd": z["equity_usd"], "stage": z["stage"], "risk_pct": z["risk_pct"],
                                          "limits_sha16": fingerprint(ops)}})
    return line, []


def throttle(ops, strat, why):
    d = os.path.join(ops, "THROTTLED")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, strat)
    if not os.path.exists(p):
        with open(p, "w") as fh:
            fh.write(f"throttled by tools/limits.py: {why}. Only the owner removes this file.\n")


def recheck(ops):
    """Every accepted order of the account rechecked against the limits as they stand, with the account as it was at
    the order's hour (lines before it): [(strategy, line n, clauses)] of the orders that break one."""
    conf, why = load(ops)
    if conf is None:
        return [("-", 0, [clause("L0") + ": " + why])]
    import paper
    bad = []
    for strat, p in ledger_paths(ops, conf).items():
        for l in read_lines(p):
            if l.get("type") != "decide" or l.get("take") != "yes":
                continue
            o = l.get("order")
            if not o:
                bad.append((strat, l["n"], ["no order record: a take without the limits' check"]))
                continue
            wk, size = o.get("worst_known_pct"), o.get("size_usd")
            z = sizing(ops, conf, strat, l["at"])        # the account and the ladder as they stood at the order's hour
            cl = []
            if l["subject"] not in conf["coins"]:
                cl.append(clause("L1"))
            if not (isinstance(wk, (int, float)) and isinstance(size, (int, float)) and size * wk / 100 <= z["equity_usd"] * z["risk_pct"] / 100 + 0.005):
                cl.append(clause("L4"))
            if not (isinstance(size, (int, float)) and size <= z["equity_usd"] * conf["max_order_pct"] / 100 + 0.005):
                cl.append(clause("L11"))
            if abs(float(o.get("stop_sigmas") or 0) - conf["stop_sigmas"]) > 1e-9:
                cl.append(clause("L3"))
            others = sum(1 for s2, p2 in ledger_paths(ops, conf).items() for l2 in read_lines(p2)
                         if l2.get("type") == "decide" and l2.get("take") == "yes" and l2.get("when") == l["when"]
                         and (s2, l2["n"]) != (strat, l["n"]) and "order" in l2 and (l2["at"], s2, l2["n"]) < (l["at"], strat, l["n"]))
            if others >= conf["max_open"]:
                cl.append(clause("L5"))
            if cl:
                bad.append((strat, l["n"], cl))
    return bad


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("status", "recheck", "reset"):
        sys.exit(__doc__)

    def opt(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    ops = opt("--ops")
    if not ops:
        sys.exit("REFUSED: --ops <ops folder> is needed")
    if a[0] == "status":
        conf, why = load(ops)
        if conf is None:
            sys.exit(f"L0 limits unreadable: {why}: every order is refused")
        at = opt("--at") or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:00:00")
        st = state(ops, conf, at)
        print(f"limits {fingerprint(ops)}; account at {at}: equity {st['equity']:.2f}, peak {st['peak']:.2f}, fall "
              f"{st['fall_pct']:.2f}% (limit {conf['max_fall_pct']:g}%); open positions {len(st['open'])} of {conf['max_open']}")
        thr = sorted(os.listdir(os.path.join(ops, "THROTTLED"))) if os.path.isdir(os.path.join(ops, "THROTTLED")) else []
        print("throttled: " + (", ".join(thr) if thr else "none") + "; HALT: " + ("set" if os.path.exists(os.path.join(ops, "HALT")) else "not set"))
        print(f"risk at the stop: {conf['risk_new_pct']:g}% of what the account holds for a new strategy, {conf['risk_pct']:g}% once "
              f"proven on the ladder; the largest order {conf['max_order_pct']:g}% of it ({order_cap(conf, st['equity']):.2f} now)")
        print(f"coins traded: {', '.join(conf['coins'])}; market list: {len(conf['market'])} coins")
        print(f"night budget for the crew: {conf['night_budget_usd']}")
        return
    if a[0] == "recheck":
        bad = recheck(ops)
        for s, n, cl in bad:
            print(f"FAIL  {s} line {n}: {', '.join(cl)}")
        print("PASS  every accepted order is inside the limits" if not bad else f"{len(bad)} order(s) outside the limits")
        sys.exit(1 if bad else 0)
    if a[0] == "reset":
        why = opt("--why")
        if not why:
            sys.exit("REFUSED: --why <the owner's reason> is needed")
        now = opt("--now") or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        p = os.path.join(ops, "PEAK_RESETS.tsv")
        new = not os.path.isfile(p)
        with open(p, "a") as fh:
            if new:
                fh.write("utc\twhy\n")
            fh.write(f"{now.rstrip('Z')}\t{why}\n")
        print(f"RESET  the peak is the account as it stands at {now}; remove ops/HALT yourself when you are ready")


if __name__ == "__main__":
    main()
