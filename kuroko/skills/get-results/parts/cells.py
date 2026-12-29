"""What stands in one cell: a number in any dress, or a moment in any dress. A column is read as a whole, because one cell alone can lie: 03/04 is two different days."""
import functools
import re
from collections import Counter
from datetime import datetime, timedelta

EN, EU = "1,234.56", "1.234,56"
PLAIN = re.compile(r"([+-]?)\s*(?:(?:US|A|C|HK|NZ|S)?\$|[€£¥₹₿]|USDT?|USDC|EUR|GBP|CHF|JPY|CAD|AUD|SEK|NOK|DKK|PLN|INR)?\s*([+-]?[\d.,'’ ]*\d[.,]?(?:[eE][+-]?\d+)?)\s*([^\d\s.,]{0,6})\s*(-?)", re.I)      # $ 12, EUR 3, 0.5 BTC
BIG = {"k": 1e3, "m": 1e6, "b": 1e9, "mio": 1e6, "mrd": 1e9}
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
OTHER = {"mär": 3, "mai": 5, "okt": 10, "dez": 12, "ene": 1, "abr": 4, "ago": 8, "dic": 12, "set": 9, "maa": 3, "mei": 5}


@functools.lru_cache(maxsize=400000)
def both(text):
    """how this number can be read: {EN: 1200.0, EU: 1.2}. Empty when it is none"""
    t = text.replace("\u2212", "-").replace("\u00a0", " ").replace("\u202f", " ").strip()
    if not re.search(r"\d", t) or len(t) > 45:
        return {}
    minus = t.startswith("(") and t.endswith(")")
    t = t.strip("()") if minus else t
    m = PLAIN.fullmatch(t)
    if not m:
        return {}
    unit, body = m[3].lower().rstrip("."), re.sub(r"(?<=\d)['’ ](?=\d{3})", "", m[2])
    if " " in body or "'" in body:
        return {}
    sign = -1.0 if minus or m[1] == "-" or m[4] == "-" else 1.0
    sign *= BIG.get(unit, 1.0)
    out = {}
    for form, big, small in ((EN, ",", "."), (EU, ".", ",")):
        if re.fullmatch(rf"[+-]?(?:\d+|\d{{1,3}}(?:\{big}\d{{3}})+|\d{{1,2}}(?:\{big}\d{{2}})+\{big}\d{{3}})?(?:\{small}\d*)?(?:[eE][+-]?\d+)?", body):
            try:
                out[form] = sign * float(body.replace(big, "").replace(small, "."))
            except ValueError:
                pass
    return out


def form_of(cells, sep=","):
    """how the numbers of a whole table are written, and one of them that could also mean something else"""
    votes, doubt = Counter(), {}
    for c in cells:
        can = both(c)
        if len(can) == 1:
            votes[next(iter(can))] += 1
        elif len(can) == 2 and can[EN] != can[EU]:
            doubt.setdefault("," if "," in c else ".", []).append(c)
    if votes[EN] != votes[EU]:
        return (EN if votes[EN] > votes[EU] else EU), None
    for mark, one, other in ((",", EU, EN), (".", EN, EU)):                  # 0,125 can only be a small number, and 1,250 beside 900 a big one
        got = doubt.get(mark, [])
        if any(re.match(rf"\W*0\{mark}", c) for c in got):
            return one, None
        if got and mark == "," and sep != ";":
            return other, got[0]
        if got and mark == "." and sep == ";":
            return other, got[0]
    return EN, next((v[0] for v in doubt.values()), None)


def number(text, form=EN):
    can = both(text)
    return can.get(form, None if len(can) != 1 else next(iter(can.values())))


# ---------------------------------------------------------------- moments
CLOCK = re.compile(r"(?<!\d)(\d{1,2}):(\d{2})(?::(\d{2})(?:[.,:](\d{1,9}))?)?\s*([ap])?\.?(?:m\b\.?)?", re.I)
ZONE = re.compile(r"(?<=\d)\s*(?:z|utc|gmt|[ce]e?s?t|local)\s*$", re.I)
ORDERS = ("ymd", "dmy", "mdy")


@functools.lru_cache(maxsize=400000)
def moment(text, order="ymd"):
    """a day, with or without the time of day. The clock stays as it is in the file: a zone behind it is not used"""
    t = re.sub(r"\s+as of\b.*", "", text.strip().strip('"'), flags=re.I)
    if not re.search(r"\d", t) or len(t) > 45:
        return None
    m = re.fullmatch(r"(\d{10})(\d{3}|\d{6}|\d{9})?(?:\.\d+)?", t)
    if m and 9.4e8 < int(m[1]) < 4.1e9:                                      # seconds since 1970, or thousandths of them
        return datetime(1970, 1, 1) + timedelta(seconds=int(m[1]), milliseconds=int((m[2] or "0")[:3]))
    m = re.fullmatch(r"((?:19|20)\d{2})(\d{2})(\d{2})(?:[ ;,T]?\s*(\d{2}):?(\d{2}):?(\d{2})?)?", t)
    if m:
        return safe(int(m[1]), int(m[2]), int(m[3]), int(m[4] or 0), int(m[5] or 0), int(m[6] or 0))
    clock = CLOCK.search(t)
    h = mi = s = 0
    if clock:
        h, mi, s = int(clock[1]), int(clock[2]), int(clock[3] or 0)
        if clock[5]:
            h = h % 12 + (12 if clock[5].lower() == "p" else 0)
        t = t[:clock.start()] or t[clock.end():]                             # 10:32 2026-01-03 stands in some files
    t = ZONE.sub("", t)
    parts = [p for p in re.findall(r"\d+|[^\W\d_]{3,}", t) if p.isdigit() or month(p)]
    if len(parts) != 3:
        return None
    names = [i for i, p in enumerate(parts) if not p.isdigit()]
    if len(names) > 1:
        return None
    if names:
        i = names[0]
        rest = [p for j, p in enumerate(parts) if j != i]
        y, d = (rest[0], rest[1]) if len(rest[0]) == 4 else (rest[1], rest[0])
        return safe(int(y) + (2000 if len(y) < 4 else 0), month(parts[i]), int(d), h, mi, s)
    if len(parts[0]) == 4:
        y, mo, d = parts if order != "ydm" else (parts[0], parts[2], parts[1])
    elif order == "ymd" and len(parts[2]) < 4:
        y, mo, d = parts
    elif order == "mdy":
        mo, d, y = parts
    elif order == "dmy":
        d, mo, y = parts
    else:
        return None
    return safe(int(y) + (2000 if len(y) < 3 else 0), int(mo), int(d), h, mi, s)


def month(word):
    w = word[:3].lower()
    return MONTHS.index(w) + 1 if w in MONTHS else OTHER.get(w, 0)


def safe(*x):
    try:
        t = datetime(*x)
    except ValueError:
        return None
    return t if 1970 <= t.year <= 2100 else None


def moments(cells):
    """(the moments of a whole column, what is not sure about it). Day first or month first? The order in which the days do not jump back and forth is the right one"""
    full = [c for c in cells if c]
    some = list(dict.fromkeys(full))[:6000]
    best = None
    for order in ORDERS:
        got = [moment(c, order) for c in some]
        there = [g for g in got if g]
        if not there:
            continue
        jumps = min(sum(a > b for a, b in zip(there, there[1:])), sum(a < b for a, b in zip(there, there[1:])))
        far = max(there) > datetime(2027, 12, 31) or (max(there) - min(there)).days > 15000
        days = {g.date() for g in there}
        if any("." in c for c in some[:5]) or re.search(r"[AaPp][Mm]\b", some[0]):
            habit = order != ("dmy" if any("." in c for c in some[:5]) else "mdy")
        else:
            habit = sum(d.weekday() > 4 for d in days) / len(days)           # most markets are closed on Saturday and Sunday
        key = (len(there) < 0.98 * len(some), far, jumps, habit, (max(days) - min(days)).days)
        if best is None or key < best[0]:
            best = (key, order, got)
    if best is None or best[0][0]:
        return None, None
    order, doubt = best[1], None
    if order in ("dmy", "mdy"):
        other = "mdy" if order == "dmy" else "dmy"
        turned = [moment(c, other) for c in some]
        if all(turned) and turned != best[2]:
            jumps = min(sum(a > b for a, b in zip(turned, turned[1:])), sum(a < b for a, b in zip(turned, turned[1:])))
            if jumps <= best[0][2] + 1:
                k = next(i for i, (a, b) in enumerate(zip(best[2], turned)) if a != b)
                words = [f"{t.day} {t:%B %Y}" for t in (best[2][k], turned[k])]
                doubt = f"{some[k]} is read as {words[0]}. It could also be {words[1]}"
    return [moment(c, order) if c else None for c in cells], doubt
