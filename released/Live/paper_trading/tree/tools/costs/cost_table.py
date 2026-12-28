"""What a trade costs, read from one table: read_costs(path) -> ({coin: percent of the price}, number of rows read).

why: book chapter 43
The table is tab-separated: coin, hour_utc, cost_bp (a hundredth of a percent). The row with hour_utc = ALL is the one that counts.
A coin without that row has no cost, and then the referee gives no result for it: a cost of nothing would be a gift.
"""


def read_costs(path):
    with open(path, encoding="utf-8") as f:
        rows = [line.rstrip("\n").split("\t") for line in f if line.strip() and not line.startswith("#")]
    head, body = rows[0], rows[1:]
    coin, hour, cost = (head.index(name) for name in ("coin", "hour_utc", "cost_bp"))
    out = {}
    for r in body:
        if r[hour] == "ALL":
            if r[coin] in out:
                raise ValueError(f"{path}: two rows ALL for {r[coin]}")
            out[r[coin]] = float(r[cost]) / 100
    return out, len(body)
