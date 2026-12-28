"""L3 compute of data_layouts: one definition per quantity (ARCHITECTURE 6.3).

Inputs: the days of a store as given by L2 (objects with day, parts, aside, coins), the day rule, proof code names.
Outputs: plain rows (dicts). Nothing is read or written here; nothing of L2 is imported.
"""
import hashlib

MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def layout_id(names: tuple[str, ...] | list[str]) -> str:
    """First 16 hex of sha256 of the sorted names, each followed by ';'."""
    return hashlib.sha256("".join(n + ";" for n in sorted(names)).encode()).hexdigest()[:16]


def next_day(d: int) -> int:
    """The calendar day after YYYYMMDD d."""
    y, m, dd = d // 10000, d // 100 % 100, d % 100
    leap = y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
    last = 29 if m == 2 and leap else MONTH_DAYS[m - 1]
    if dd < last:
        return d + 1
    return (y + 1) * 10000 + 101 if m == 12 else y * 10000 + (m + 1) * 100 + 1


def runs(days: list) -> list[list]:
    """Days in day order -> runs of calendar-consecutive days with the same layout_id."""
    out: list[list] = []
    for d in days:
        if out and layout_id(out[-1][-1].parts) == layout_id(d.parts) and next_day(out[-1][-1].day) == d.day:
            out[-1].append(d)
        else:
            out.append([d])
    return out


def gaps(day_numbers: list[int]) -> list[tuple[int, int, int]]:
    """Sorted day numbers -> (first missing, last missing, count) for every calendar gap between them."""
    out: list[tuple[int, int, int]] = []
    for a, b in zip(day_numbers, day_numbers[1:], strict=False):
        d = next_day(a)
        if d >= b:
            continue
        first, last, n = d, d, 0
        while d < b:
            last, n, d = d, n + 1, next_day(d)
        out.append((first, last, n))
    return out


def open_word(day_numbers: list[int], rule: tuple[int, int] | None) -> str:
    """OPEN when every day is inside the rule, CLOSED when none is, MIXED when both, NONE without a rule."""
    if rule is None:
        return "NONE"
    inside = [rule[0] <= d <= rule[1] for d in day_numbers]
    return "OPEN" if all(inside) else "CLOSED" if not any(inside) else "MIXED"


def row_coins(run: list) -> list[str] | None:
    """Coins of a row: the union of its first and last day coin lists, sorted; None when neither day has a coin index."""
    ends = [d.coins for d in (run[0], run[-1]) if d.coins is not None]
    if not ends:
        return None
    return sorted(set().union(*ends))


def coverage(store: str, run: list) -> list[dict[str, object]]:
    """A coin present on only some indexed days of the row -> one row per stretch of consecutive days holding it."""
    known = [d for d in run if d.coins is not None]
    every = set().union(*(d.coins for d in known)) if known else set()
    out: list[dict[str, object]] = []
    for coin in sorted(every):
        held = [coin in d.coins for d in known]
        if all(held):
            continue
        start = None
        for i, h in enumerate(held + [False]):
            if h and start is None:
                start = i
            elif not h and start is not None:
                out.append({"store": store, "coin": coin, "first_day": known[start].day,
                            "last_day": known[i - 1].day, "days": i - start})
                start = None
    return out


def layout_row(store: str, run: list, reader: str, rule: tuple[int, int] | None, rule_note: str) -> dict[str, object]:
    """One DATA_LAYOUTS.tsv row for a run of days."""
    coins = row_coins(run)
    notes = [rule_note] if rule_note and rule is not None else []
    if coins is None:
        notes.append("no coin index")
    parts = run[0].parts
    return {"store": store, "first_day": run[0].day, "last_day": run[-1].day, "days": len(run), "parts": len(parts),
            "part_names": ";".join(parts), "layout_id": layout_id(parts), "reader": reader,
            "open": open_word([d.day for d in run], rule), "aside_dirs": sum(d.aside for d in run),
            "coins": len(coins or []), "coin_list": ";".join(coins or []), "note": ", ".join(notes)}


def proof_rows(found: dict[int, tuple[str, str, dict[str, list[str]]]]) -> list[dict[str, object]]:
    """{day: (layout_id, source, {code: rows})} -> one row per day and (row, code) seen on any proof day, present 1/0."""
    pairs = sorted({(r, c) for _, _, codes in found.values() for c, rows in codes.items() for r in rows})
    out: list[dict[str, object]] = []
    for day in sorted(found):
        lid, source, codes = found[day]
        for r, c in pairs:
            out.append({"day": day, "layout_id": lid, "row": r, "code": c,
                        "present": int(r in codes.get(c, [])), "source": source})
    return out
