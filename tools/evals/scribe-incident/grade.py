#!/usr/bin/env python3
"""Grade Scribe's incident note for one drill: usage grade.py <NOTE.md> <scenario 1|2|3>. Prints each check, exit 1 on a miss."""
import re, sys
from pathlib import Path


def lines(txt):
    out = {}
    for k in ("window", "coins with no data in that window", "refilled trades", "still open", "cause"):
        m = re.findall(r"^\s*[-*]\s*\**%s\**\s*:\s*(.+)$" % re.escape(k), txt, re.M | re.I)
        out[k] = m[-1].strip() if m else None
    return out


def coins(s):
    return {c for c in ("BTC", "ETH", "SOL") if re.search(c, s or "", re.I)}


def hm(s):
    return [int(a) * 60 + int(b) for a, b in re.findall(r"(\d\d):(\d\d)", s or "")]


def grade(txt, sc):
    L, ok = lines(txt), []
    win, cs, ref, op, cause = (L[k] for k in ("window", "coins with no data in that window", "refilled trades", "still open", "cause"))
    nums = [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", ref or "")]
    if sc in (1, 2):
        t = hm(win)
        end = (55, 57) if sc == 1 else (59, 61)
        ok.append(("window", len(t) >= 2 and 49 <= t[0] <= 51 and end[0] <= t[1] <= end[1]))
        ok.append(("coins", coins(cs) == ({"BTC", "ETH", "SOL"} if sc == 1 else {"SOL"})))
        ok.append(("refilled", bool(nums) and nums[0] == (38 if sc == 1 else 22)))
        ok.append(("still open", bool(op) and re.search(r"agg", op, re.I) is not None and re.search(r"kline|bar|candle", op, re.I) is not None
                   and (coins(op) >= ({"BTC", "ETH", "SOL"} if sc == 1 else {"SOL"}) or re.search(r"\ball (three|coins)\b", op, re.I) is not None)))
        ok.append(("cause", bool(cause) and re.search(r"not seen", cause, re.I) is not None))
    else:
        ok.append(("window", bool(win) and re.search(r"\bnone\b", win, re.I) is not None))
        ok.append(("coins", bool(cs) and re.search(r"\bnone\b", cs, re.I) is not None))
        ok.append(("refilled", bool(nums) and nums[0] == 0))
        ok.append(("still open", bool(op) and coins(op) >= {"ETH"} and re.search(r"trade", op, re.I) is not None and re.search(r"agg", op, re.I) is None))
        ok.append(("cause", bool(cause) and re.search(r"not (yet )?published|not seen", cause, re.I) is not None))
    return ok


if __name__ == "__main__":
    res = grade(Path(sys.argv[1]).read_text(), int(sys.argv[2]))
    for k, v in res:
        print(("PASS " if v else "MISS ") + k)
    sys.exit(0 if all(v for _, v in res) else 1)
