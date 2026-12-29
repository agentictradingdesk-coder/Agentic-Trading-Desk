"""What is this table, and which column is what? It is found out from the titles and from what stands in the cells. Where it is not clear, it says so and asks."""
import re
from collections import Counter

from .cells import form_of, moments, number
from .names import WORDS, fits, plain

DOLLAR = {"USD", "USDT", "USDC", "BUSD", "FDUSD", "TUSD", "DAI", "$", "US$", "USDE", "USD1"}
CODES = DOLLAR | {"EUR", "GBP", "CHF", "JPY", "CAD", "AUD", "SEK", "NOK", "DKK", "PLN", "HKD", "SGD", "INR", "BRL", "TRY", "MXN", "ZAR", "NZD", "KRW", "CNY", "GBX", "BTC", "ETH"}
QUOTES = ("USDT", "USDC", "FDUSD", "BUSD", "TUSD", "USD1", "USDE", "USD", "EUR", "GBP", "TRY", "BRL", "JPY", "AUD", "BTC", "XBT", "ETH", "BNB")
BUY = re.compile(r"\b(buy|bought|bot|b|kauf|gekauft|compra|comprado|koop|achat|acquisto|bto|btc|cover|reinvest\w*|long)\b", re.I)
SELL = re.compile(r"\b(sell|sold|sld|s|verkauf|verkauft|venta|vendido|verkoop|vente|vendita|venda|sto|stc|short)\b", re.I)
OPENING, CLOSING = re.compile(r"\b(open\w*|entry|enter|bto|sto)\b", re.I), re.compile(r"\b(close\w*|closing|exit|btc|stc|cover)\b", re.I)
LONG, SHORT = re.compile(r"\blong\b", re.I), re.compile(r"\bshort\b", re.I)
OTHER = re.compile(r"\b(dividend\w*|interest|deposit\w*|withdraw\w*|transfer\w*|tax|cdiv|div|journal|fee|fees|reward\w*|staking|receive\w*|send|convert\w*|adjustment|balance|credit|debit|airdrop|gift|lending|bonus)\b", re.I)


class Ask(Exception):
    """what the program cannot know by itself"""


class Found:
    def __init__(self, kind, table, use, data, notes=(), doubts=(), left=None, form=None):
        self.kind, self.table, self.use, self.data = kind, table, use, data
        self.notes, self.doubts, self.left = list(notes), list(doubts), Counter(left or {})
        self.form = form


def side(text):
    """+1 buys, -1 sells, 0 is something else, None says nothing. 'Close short' buys, 'open short' sells"""
    t = re.sub(r"[_/>\-]", " ", text)
    if OTHER.search(t) and not re.search(r"reinvest shares", t, re.I):
        return 0
    long, short, out = LONG.search(t), SHORT.search(t), CLOSING.search(t)
    b, s = re.search(r"\b(buy|bought|kauf|compra|bto|btc|koop|achat|acquisto)\b", t, re.I), re.search(r"\b(sell|sold|sld|verkauf|venta|sto|stc|verkoop|vente|vendita|venda)\b", t, re.I)
    if bool(b) != bool(s):
        return 1 if b else -1
    if bool(long) != bool(short):
        return (1 if long else -1) * (-1 if out else 1)
    b, s = BUY.search(t), SELL.search(t)
    if bool(b) != bool(s):
        return 1 if b else -1
    return {"1": 1, "+1": 1, "-1": -1, "+": 1, "-": -1}.get(text.strip(), None)


def money_name(c):
    c = c.strip().upper()
    return "$" if c in DOLLAR else {"EUR": "€", "GBP": "£"}.get(c, c)


def pair_of(name):
    """BTCUSDT is BTC, paid in USDT"""
    n = re.sub(r"[-_/:. ]?(PERP|PERPETUAL|SWAP|\d{6})$", "", name.upper().strip())
    m = re.fullmatch(r"([A-Z0-9]+)[-_/: ]([A-Z0-9]{2,6})", n)
    if m and m[2] in QUOTES:
        return m[1], m[2]
    for q in QUOTES:
        if n.endswith(q) and len(n) - len(q) >= 2 and not re.search(r"[-_/: ]", n):
            base = n[:-len(q)]
            return (base[1:-1] if re.fullmatch(r"X\w{3}Z", base) else base), q
    return n, ""


def name_from(path):
    n = re.sub(r"\.(csv|tsv|txt|xlsx|html?|gz)\b", "", path.split(":")[0].split(", sheet")[0], flags=re.I)
    return re.split(r"[-_ ](?=\d|daily|hourly|history|historical|prices?|data|candles|klines|ohlcv?)", n, maxsplit=1, flags=re.I)[0] or n


class Columns:
    """the columns of a table, each read only when somebody asks"""

    def __init__(self, table, say=None):
        self.t, self.say = table, {k: v for k, v in (say or {}).items() if k != "kind"}
        self.cells = {t: table.column(t) for t in table.titles}
        words = {w.strip().lower(): new for role, new in (("buy", "Buy"), ("sell", "Sell")) for w in self.say.pop(role, "").split(",") if w.strip()}
        for t in [t for t in table.titles if words and t.lower() == self.say.get("side", "").lower()]:
            self.cells[t] = [words.get(c.strip().lower(), c) for c in self.cells[t]]
        some = [c for cells in self.cells.values() for c in cells[:3000]]
        self.form, doubt = form_of(some, table.sep)
        if self.say.get("numbers"):
            self.form, doubt = self.say["numbers"], None
        self.doubts = [f"{doubt} is read as {number(doubt, self.form):,.10g}"] if doubt else []
        self._n, self._m, self.taken = {}, {}, set()
        signs = Counter(m[0] for m in (re.search(r"[$€£]", c) for c in some[:4000]) if m)
        self.sign = signs.most_common(1)[0][0] if signs else ""              # "$3.06" in the cells says what money it is

    def full(self, t):
        return [c for c in self.cells[t] if c]

    def numbers(self, t):
        if t not in self._n:
            self._n[t] = [number(c, self.form) if c else None for c in self.cells[t]]
        return self._n[t]

    def is_number(self, t):
        full = self.full(t)
        return bool(full) and sum(x is not None for x in self.numbers(t)) >= 0.9 * len([c for c in full if c not in ("-", "--", "n/a", "N/A", "nan", "null", "None")] or [1])

    def moments(self, t):
        if t not in self._m:
            got, doubt = moments(self.cells[t])
            self._m[t] = got if got and sum(g is not None for g in got) > 0.5 * len(got) else None
            if doubt and self._m[t]:
                self.doubts.append(doubt)
        return self._m[t]

    def ok(self, role, t):
        full = self.full(t)
        if not full:
            return False
        if role in ("time", "time_in", "time_out"):
            return not all(re.fullmatch(r"\d{1,2}:\d{2}(:\d{2})?(\.\d+)?", c) for c in full[:50]) and self.moments(t) is not None
        if role == "clock":
            return sum(bool(re.fullmatch(r"\d{1,2}:\d{2}(:\d{2})?(\.\d+)?\s*([AaPp][Mm])?", c)) for c in full) > 0.9 * len(full)
        if role == "side":
            known = [side(c) for c in dict.fromkeys(full)]
            return len(known) <= max(60, 0.6 * len(full)) and any(known) or (len(known) > 60 and sum(bool(k) for k in known) > 0.3 * len(known))
        if role in ("symbol", "currency", "fee_coin", "group"):
            return not self.is_number(t) and (role != "group" or 1 < len(set(full)) <= max(12, 0.2 * len(full)))
        if role == "text":
            return sum(map(len, full)) > 22 * len(full)
        if role in ("order", "trade"):
            return True
        return self.is_number(t)

    def find(self, role, take=True, least=1):
        """the title of the column that has this role, or None"""
        said = self.say.get(role)
        if said:
            hit = [t for t in self.t.titles if t.lower() == said.lower()]
            if not hit:
                raise Ask(f"{self.t.name} has no column {said!r}. It has: {', '.join(self.t.titles)}")
            self.taken |= {hit[0]} if take else set()
            return hit[0]
        got = sorted(((fits(role, t), -i, t) for i, t in enumerate(self.t.titles) if t not in self.taken), reverse=True)
        for f, _, t in got:
            if f >= least and self.ok(role, t):
                if take:
                    self.taken.add(t)
                return t
        if role == "side":                                                   # no title says it, but every cell says buy or sell
            for t in self.t.titles:
                words = {} if t in self.taken or self.is_number(t) else {x: side(x) for x in set(self.full(t))}
                if 0 < len(words) <= 12 and None not in words.values() and any(words.values()):
                    if take:
                        self.taken.add(t)
                    return t
        if role == "currency":                                               # some have it in a column without a title
            for t in self.t.titles:
                full = self.full(t)
                if t not in self.taken and full and all(c.upper() in CODES for c in full):
                    return t
        return None

    def all(self, role):
        got = [t for t in self.t.titles if t not in self.taken and fits(role, t) and self.ok(role, t)]
        self.taken |= set(got)
        return got

    def time(self, t, clock=None):
        """the moments of a column. Is the time of day in a column beside it, it is put together"""
        days = self.moments(t)
        if clock and not any(d and (d.hour or d.minute) for d in days):
            both, _ = moments([f"{d:%Y-%m-%d} {c}" if d and c else "" for d, c in zip(days, self.cells[clock])])
            days = [b or d for b, d in zip(both or days, days)]
        return days


# ---------------------------------------------------------------- one line of a broker, and one whole trade
class Fill:
    __slots__ = ("t", "name", "sign", "qty", "price", "fee", "pnl", "money", "group", "order", "what", "key", "cur", "mult", "long")

    def __init__(self, **k):
        self.fee, self.pnl, self.money, self.group, self.order, self.what, self.cur, self.mult, self.long = 0.0, None, None, "", "", "", "", 1.0, None
        for a, b in k.items():
            setattr(self, a, b)


class Trade:
    __slots__ = ("name", "side", "t_in", "t_out", "qty", "p_in", "p_out", "gross", "fee", "net", "size", "group", "cur", "n_in", "n_out", "added", "first", "clock", "worst", "best", "file")

    def __init__(self, **k):
        for a in self.__slots__:
            setattr(self, a, None)
        self.fee, self.n_in, self.n_out, self.group, self.cur = 0.0, 1, 1, "", ""
        for a, b in k.items():
            setattr(self, a, b)

    @property
    def pct(self):
        return 100 * self.net / self.size if self.size else None


def entry_rows(c, title):
    """every trade stands in two rows, one for the way in and one for the way out"""
    full = c.full(title)
    ins, outs = sum(bool(OPENING.search(x)) for x in full), sum(bool(CLOSING.search(x)) for x in full)
    return ins and outs and ins + outs > 0.9 * len(full) and abs(ins - outs) <= 0.1 * len(full) + 2


def understand(table, say=None):
    say = say or {}
    c, kind = Columns(table, say), say.get("kind")
    if kind == "skip":
        return Found("skip", table, {}, None)
    twin = [t for t in table.titles if f"{t} (2)" in table.titles]           # MetaTrader has two columns "Time" and two columns "Price": the way in and the way out
    for t in twin:
        r = "time" if fits("time", t) else "price" if fits("price", t) else None
        if r and not say.get(f"{r}_in") and c.ok(r, t) and c.ok(r, f"{t} (2)"):
            c.say.update({f"{r}_in": t, f"{r}_out": f"{t} (2)"})
    titles = {r: c.find(r, take=False) for r in ("time_in", "time_out", "time", "symbol", "side", "price_in", "price_out", "price", "qty", "pnl", "pct", "decided", "text", "high", "low", "close", "share", "value", "trade")}
    has = {k for k, v in titles.items() if v}
    if titles["time_in"] == titles["time_out"]:
        has -= {"time_in", "time_out"}
    when = has & {"time", "time_in", "time_out"}
    if not kind:
        if "decided" in has and has & {"price", "price_in"} and "side" in has:
            kind = "orders"
        elif {"high", "low", "close"} <= has and when and "side" not in has:
            kind = "prices"
        elif when and (({"price_in", "price_out"} <= has and titles["price_in"] != titles["price_out"]) or (has & {"pnl", "pct"} and not fills_with_profit(c, titles))) and has & {"pnl", "pct", "qty", "side"}:
            kind = "trades"
        elif when and "qty" in has and "price" in has and ("side" in has or signed(c, titles["qty"]) or paid_or_got(c, titles["qty"])):
            kind = "fills"
        elif when and "text" in has and "qty" not in has:
            kind = "news"
        elif when and wide(c, titles):
            kind = "wide prices"
        elif when and "close" in has and "side" not in has and ("qty" not in has or plain(titles["qty"]) in WORDS["volume"]):
            kind = "prices"
        elif "symbol" in has and has & {"share", "value", "qty"} and "side" not in has:
            kind = "positions"
        elif not when and len(table.titles) >= 5 and table.titles[0].startswith("(column"):
            kind = bare_prices(c)
        else:
            raise Ask(missing(table, has))
    make = {"trades": trades, "fills": fills, "prices": prices, "wide prices": wide_prices, "news": news, "positions": positions, "orders": orders}.get(kind)
    if not make:
        raise Ask(f"{table.name}: there is no kind {kind!r}. There are: trades, fills, orders, positions, prices, news, skip")
    found = make(c, table, True) if kind == "positions" and say.get("kind") else make(c, table)
    found.doubts += [d for d in c.doubts if d not in found.doubts]
    found.form = c.form
    return found


def missing(table, has):
    want = []
    if not has & {"time", "time_in", "time_out"}:
        want.append("the day")
    if not has & {"pnl", "price", "price_in", "close"}:
        want.append("the price or the result")
    if not has & {"qty", "side", "pnl", "close"}:
        want.append("how many, and whether it was a buy or a sell")
    return f"{table.name}: I do not see {' and '.join(want) or 'what this is'}.\n{table.show()}"


def signed(c, qty):
    n = [x for x in c.numbers(qty) if x]
    return bool(n) and 0.02 < sum(x < 0 for x in n) / len(n) < 0.98


def paid_or_got(c, qty):
    """the title of a column with money that is minus for a buy and plus for a sale, when nothing else says what it was"""
    t = c.find("money", take=False)
    return t if t and t != qty and not signed(c, qty) and signed(c, t) else None


def fills_with_profit(c, titles):
    """a list of single buys and sells that also says the profit: then the buys that open something have none"""
    if not titles["pnl"] or not titles["price"] or not titles["qty"] or not (titles["side"] or signed(c, titles["qty"])):
        return False
    if titles["time_in"] and titles["time_out"] and titles["time_in"] != titles["time_out"] or titles["side"] and titles["trade"] and entry_rows(c, titles["side"]):
        return False
    n = c.numbers(titles["pnl"])
    return sum(not x for x in n) >= 0.15 * len(n)


def wide(c, titles):
    """one column for each name, and the day in front"""
    rest = [t for t in c.t.titles if t not in (titles["time"], titles["time_in"], titles["time_out"])]
    return len(rest) >= 2 and all(c.is_number(t) for t in rest) and sum(bool(fits(r, t)) for t in rest for r in ("open", "high", "low", "close", "volume", "pnl", "qty", "price", "fee", "money")) <= 0.2 * len(rest)


# ---------------------------------------------------------------- whole trades
def fees_of(c):
    cols = c.all("fee")
    if not cols:
        return None, []
    n = len(c.t.rows)
    out = [0.0] * n
    for t in cols:
        got = c.numbers(t)
        below = sum((x or 0) < 0 for x in got) > sum((x or 0) > 0 for x in got)
        for i, x in enumerate(got):
            out[i] += (-(x or 0) if below else (x or 0))
    return out, cols


def money_of(c, i, cur, name):
    if cur and c.cells[cur][i]:
        return money_name(c.cells[cur][i])
    return money_name(pair_of(name)[1]) or c.sign


def trades(c, table):
    use = {r: c.find(r) for r in ("time_in", "time_out")}
    if use["time_in"] and use["time_in"] == use["time_out"]:
        use["time_out"] = None
    if not (use["time_in"] or use["time_out"]):
        use["time_out"] = c.find("time")
    use["clock"] = c.find("clock")
    for r in ("trade", "symbol", "side", "price_in", "price_out", "pct", "pnl", "qty", "currency", "group"):
        use[r] = c.find(r)
    if not use["price_in"] or not use["price_out"]:
        for r in ("price_in", "price_out"):
            c.taken.discard(use[r])
            use[r] = None
    price = None if use["price_in"] else c.find("price")
    fee, fee_cols = fees_of(c)
    worst, best = [next((t for t in table.titles if re.search(rx, plain(t)) and "%" not in t and c.is_number(t)), None) for rx in (r"\b(mae|adverse excursion|drawdown)\b", r"\b(mfe|favorable excursion|run up)\b")]
    t_in = c.time(use["time_in"], use["clock"] if not use["time_out"] else None) if use["time_in"] else None
    t_out = c.time(use["time_out"], use["clock"] if not use["time_in"] else None) if use["time_out"] else None
    n, left, notes, out = len(table.rows), Counter(), [], []

    def num(r, i):
        return c.numbers(use[r])[i] if use[r] else None
    rows = range(n)
    pairs = None
    if use["side"] and entry_rows(c, use["side"]) and use["trade"]:          # two rows for one trade
        pairs = {}
        for i in rows:
            pairs.setdefault(c.cells[use["trade"]][i], {})["in" if OPENING.search(c.cells[use["side"]][i]) else "out"] = i
        rows = []
        for k, p in pairs.items():
            signal = c.cells[use["group"]][p["out"]] if use["group"] and "out" in p else ""
            if len(p) == 2 and signal.lower() not in ("open", ""):
                rows.append((p["in"], p["out"]))
            elif len(p) == 2 and not use["group"]:
                rows.append((p["in"], p["out"]))
            else:
                left["still open"] += 1
        when, at = c.time(use["time_out"] or use["time_in"], use["clock"]), price and c.numbers(price)
    name0 = name_from(table.name)
    for i in rows:
        i, j = i if pairs else (i, i)
        tr = Trade(t_in=when[i] if pairs else t_in and t_in[i], t_out=when[j] if pairs else t_out and t_out[j], name=c.cells[use["symbol"]][i] if use["symbol"] else name0)
        if not (tr.t_in or tr.t_out) or not tr.name:
            left["no day in it, like the sum at the end"] += 1
            continue
        tr.p_in, tr.p_out = (at[i], at[j]) if pairs and price else (num("price_in", i), num("price_out", i))
        q, sd = num("qty", i), side(c.cells[use["side"]][i]) if use["side"] else None
        tr.side = (1 if LONG.search(c.cells[use["side"]][i]) else -1) if pairs else sd if sd else (-1 if (q or 0) < 0 else None)
        if sd == 0:
            left["not a trade (" + c.cells[use["side"]][i].lower() + ")"] += 1
            continue
        tr.qty, tr.fee, tr.gross = abs(q) if q else None, fee[j] if fee else 0.0, num("pnl", j)
        if tr.gross is None and use["pnl"] and not (tr.p_in and tr.p_out):
            left["no result in it"] += 1
            continue
        tr.net, tr.file = num("pct", j), j                                   # for now: put right below
        tr.group = c.cells[use["group"]][i] if use["group"] else ""
        tr.cur = money_of(c, i, use["currency"], tr.name)
        tr.worst, tr.best = (abs(c.numbers(x)[j]) if x and c.numbers(x)[j] is not None else None for x in (worst, best))
        out.append(tr)
    if not out:
        raise Ask(missing(table, set()))
    settle(out, use, fee, notes)
    if not fee_cols and "fees from prices" not in notes:
        notes.append("no fees")
    return Found("trades", table, dict(use, fee=" + ".join(fee_cols) or None), out, notes, (), left)


def middle(x):
    x = sorted(x)
    return (x[len(x) // 2] + x[(len(x) - 1) // 2]) / 2 if x else 0.0


def round_worth(ratios):
    """what one point of a name is worth: 1 for a share, 100 for an option. The fees blur it, so a value close to a round one is the round one"""
    x = sorted(ratios)
    m = middle(x)
    if m <= 0 or len(x) > 3 and x[3 * len(x) // 4] - x[len(x) // 4] < 0.004 * m and abs(m - 1) > 0.004:
        return max(m, 0)
    near = min((a * 10.0 ** k for a in (1, 2, 2.5, 5) for k in range(-6, 7)), key=lambda r: abs(m / r - 1))
    return near if abs(m / near - 1) < 0.12 else m


def settle(out, use, fee, notes):
    """is the profit in the file before or after the costs, how much is one point of each name worth, and is 'buy' the way in or the way out? The prices in the file answer it"""
    pct = [t.net for t in out]
    full = [t for t in out if t.p_in and t.p_out and t.qty]
    raw = {id(t): (t.p_out - t.p_in) * t.qty * (t.side or 1) for t in full}
    if use["pnl"]:
        turned = [t for t in full if raw[id(t)] and t.gross]
        wrong = sum((raw[id(t)] > 0) != (t.gross > 0) for t in turned)
        if turned and wrong > 0.8 * len(turned):                             # 'closing direction: buy' was a bet on falling prices
            for t in out:
                t.side = -t.side if t.side else t.side
                raw[id(t)] = -raw.get(id(t), 0)
        by = {}
        for t in turned:
            by.setdefault(t.name, []).append((abs(raw[id(t)]) / (t.p_in * t.qty), t.gross / raw[id(t)] if raw[id(t)] else 1))
        mult = {k: round_worth([r for _, r in sorted(v)[-max(3, len(v) // 4):]]) for k, v in by.items()}      # a big move shows it best: there the fees are small
        mult = {k: m for k, m in mult.items() if m > 0}
        off_before = middle([abs(t.gross - mult.get(t.name, 1) * raw[id(t)]) for t in full])
        off_after = middle([abs(t.gross - mult.get(t.name, 1) * raw[id(t)] + t.fee) for t in full])
        usual = middle([abs(t.gross) for t in full]) if full else 0
        title = plain(use["pnl"])
        if fee and full and min(off_before, off_after) < 0.05 * usual and off_before != off_after:
            after = off_after < off_before
        else:
            after = bool(re.search(r"\bnet|netto|after\b", title)) or not fee
            if fee and any(t.fee for t in out):
                notes.append(f"'{use['pnl']}' is taken as the result {'after' if after else 'before'} the fees")
        if not fee and full:                                                 # no column with fees, but the result is always a little less than the prices say: those are the fees
            less = {id(t): mult.get(t.name, 1) * raw[id(t)] - t.gross for t in full if t.gross is not None}
            if sum(x > 0 for x in less.values()) > 0.9 * len(less) == 0.9 * len(out) and middle([less[id(t)] / (mult.get(t.name, 1) * t.p_in * t.qty) for t in full]) < 0.02:
                for t in full:
                    t.fee = less[id(t)]
                after = True
                notes.append("fees from prices")
        for t in out:
            m = mult.get(t.name, 1.0)
            t.size = m * t.p_in * t.qty if t.p_in and t.qty else None
            if t.gross is None:
                t.gross, after_ = m * raw[id(t)], False
            else:
                after_ = after
            t.net, t.gross = (t.gross, t.gross + t.fee) if after_ else (t.gross - t.fee, t.gross)
    elif full:
        for t in out:
            t.gross = raw.get(id(t))
            t.size = t.p_in * t.qty if t.p_in and t.qty else None
            t.net = t.gross - t.fee if t.gross is not None else None
        out[:] = [t for t in out if t.net is not None]
    else:                                                                    # only percent: then every trade counts the same
        notes.append("only percent")
        for t, p in zip(out, pct):
            if p is None and t.p_in and t.p_out:
                p = 100 * (t.p_out / t.p_in - 1) * (t.side or 1)
            t.gross = t.net = p
            t.cur, t.fee, t.size = "%", 0.0, 100.0
        out[:] = [t for t in out if t.net is not None]
    if use["pct"] and any(t.size is None for t in out):                      # the size of a trade, from its result in money and in percent
        for t, p in zip(out, pct):
            if t.size is None and p and t.net:
                t.size = abs(100 * t.net / p)


# ---------------------------------------------------------------- single buys and sells
def fills(c, table):
    use = {"time": c.find("time") or c.find("time_in") or c.find("time_out"), "clock": c.find("clock")}
    for r in ("symbol", "side", "order", "currency", "fee_coin", "price", "qty", "pnl", "money", "group"):
        use[r] = c.find(r)
    flow = c.numbers(use["money"]) if not use["side"] and use["money"] and not signed(c, use["qty"]) and signed(c, use["money"]) else None
    use["position"] = next((t for t in table.titles if plain(t) in ("position side", "positionside", "pos side") and t != use["side"]), None)
    kinds = next((t for t in table.titles if plain(t) == "datadiscriminator"), None)
    only = None if not kinds else "Order" if "Order" in c.cells[kinds] else "Trade"
    status = next((t for t in table.titles if plain(t) in ("status", "order status", "state")), None)
    fee, fee_cols = fees_of(c)
    when, left, notes, out = c.time(use["time"], use["clock"]), Counter(), [], []
    qty, price = c.numbers(use["qty"]), c.numbers(use["price"]) if use["price"] else [None] * len(table.rows)
    money, pnl = c.numbers(use["money"]) if use["money"] else None, c.numbers(use["pnl"]) if use["pnl"] else None
    name0, extra = name_from(table.name), Counter()
    votes = Counter()                                                        # some write a sale as 100 and some as -100. The few that do it the other way round take a trade back
    if use["side"]:
        for w, q in zip(c.cells[use["side"]], qty):
            if q and side(w):
                votes[side(w)] += 1 if q > 0 else -1
    for i in range(len(table.rows)):
        if only and c.cells[kinds][i] != only:
            continue
        words = c.cells[use["side"]][i] if use["side"] else ""
        t, name, q, p = when[i], c.cells[use["symbol"]][i] if use["symbol"] else name0, qty[i], price[i]
        s = side(words) if use["side"] else (-1 if flow[i] > 0 else 1) if flow and flow[i] else None
        if s and q and votes[s] and (q > 0) != (votes[s] > 0):
            s = -s
        if t is None:
            left["no day in it"] += 1
            continue
        end = re.search(r"\b(expir\w*|assign\w*|exercise\w*|oexp|oasgn)\b", words, re.I)
        split = re.search(r"\b(split|spl|sps|spr)\b", words, re.I)
        if end or split:
            out.append(Fill(t=t, name=name, sign=0, qty=q or 0.0, price=0.0, what="end" if end else "split", key=(name, None)))
            continue
        if s == 0 or (s is None and use["side"] and not signed(c, use["qty"])):
            kind = " ".join(words.lower().split()[:3]) or "empty"
            left[f"no buy and no sell: {kind}"] += 1
            if money and money[i]:
                extra[kind] += money[i]
            continue
        if not q:
            left["nothing was filled"] += 1
            continue
        if status and re.search(r"\b(cancel\w*|reject\w*|expired|new|open|pending)\b", c.cells[status][i], re.I) and not re.search("fill|partial", c.cells[status][i], re.I) and not (money and money[i]):
            left["not filled"] += 1
            continue
        if not p and money and money[i]:
            p = abs(money[i] / q)
        if not p:
            left["no price in it"] += 1
            continue
        f = Fill(t=t, name=name, sign=s or (1 if q > 0 else -1), qty=abs(q), price=abs(p), key=(name, None))
        if fee:
            f.fee = fee[i]
        f.pnl, f.money = pnl[i] if pnl else None, abs(money[i]) if money and money[i] else None
        f.order, f.group = c.cells[use["order"]][i] if use["order"] else "", c.cells[use["group"]][i] if use["group"] else ""
        f.cur = money_of(c, i, use["currency"], name)
        ps = c.cells[use["position"]][i] if use["position"] else words
        if LONG.search(ps) and not SHORT.search(ps) and (use["position"] or OPENING.search(ps) or CLOSING.search(ps)):
            f.long = True
        elif SHORT.search(ps) and not LONG.search(ps) and (use["position"] or OPENING.search(ps) or CLOSING.search(ps)):
            f.long = False
        if f.long is not None:
            f.key = (name, f.long)
        out.append(f)
    if not any(f.what == "" for f in out):
        raise Ask(missing(table, {"time", "qty"}))
    by = {}                                                                  # one option is a hundred shares: the money in the file says so
    for f in out:
        if f.money and f.price and f.qty:
            by.setdefault(f.name, []).append(f.money / (f.price * f.qty))
    times = {}
    for name, v in by.items():
        m = middle(v)
        near = min((1, 5, 10, 20, 50, 100, 1000, 10000, 100000), key=lambda x: abs(m / x - 1))
        times[name] = float(near) if abs(m / near - 1) < 0.02 and (near == 1 or sum(abs(x / near - 1) < 0.02 for x in v) > 0.7 * len(v)) else 1.0
    for f in out:
        f.mult = times.get(f.name, 1.0)
    if fee:
        coin_fees(out, c, use, table, notes)
    elif use["money"]:                                                       # no column with fees, but every buy costs a little more than its price and every sale brings a little less
        less = [(f, f.sign * (f.money - f.qty * f.price * f.mult)) for f in out if f.money and not f.what]
        if less and sum(x > 0 for _, x in less) > 0.9 * len(less) and middle([x / f.money for f, x in less]) < 0.03:
            for f, x in less:
                f.fee = max(x, 0.0)
            notes.append("fees from prices")
    down = sum(a.t > b.t for a, b in zip(out, out[1:])) > sum(a.t < b.t for a, b in zip(out, out[1:]))
    if down:
        out.reverse()
    if not fee_cols and "fees from prices" not in notes:
        notes.append("no fees")
    found = Found("fills", table, dict(use, fee=" + ".join(fee_cols) or None), out, notes, (), left)
    found.extra = extra
    return found


def coin_fees(out, c, use, table, notes):
    """a fee that was paid in the coin itself, or in a third coin, in the money of the trade"""
    kinds = use["fee_coin"] and c.cells[use["fee_coin"]]
    fee_col = next((t for t in table.titles if plain(t) in ("fee", "trading fee", "fees", "commission")), None)
    coins = kinds or (fee_col and [(re.search(r"[A-Za-z]{2,10}$", x) or [""])[0] for x in c.cells[fee_col]])
    if not coins or not any(coins):
        return
    # the rows of `out` are fewer than the rows of the table: walk both
    lost = Counter()
    price = {}
    for f in out:
        b, q = pair_of(f.name)
        if q and money_name(q) == "$" and f.price:
            price.setdefault(b, []).append((f.t, f.price))
    rows = iter(range(len(table.rows)))
    qty = c.numbers(use["qty"])
    for f in out:
        for i in rows:
            if qty[i] is not None and abs(abs(qty[i]) - f.qty) < 1e-12 and (not use["symbol"] or c.cells[use["symbol"]][i] == f.name):
                break
        else:
            return
        coin = coins[i].upper()
        b, q = pair_of(f.name)
        if not f.fee or not coin or money_name(coin) == money_name(q or f.cur):
            continue
        if coin == b:
            f.fee *= f.price
        elif coin in price and f.cur == "$":
            f.fee *= min(price[coin], key=lambda x: abs((x[0] - f.t).total_seconds()))[1]
        else:
            lost[coin] += 1
            f.fee = 0.0
    for coin, k in lost.items():
        notes.append(f"{k} fees were paid in {coin}. The file has no price of {coin}, so they are not counted")


# ---------------------------------------------------------------- the rest
def prices(c, table):
    use = {"time": c.find("time") or c.find("time_in"), "clock": c.find("clock"), "symbol": c.find("symbol")}
    for r in ("close", "open", "high", "low", "volume"):
        use[r] = c.find(r)
    if not use["close"]:
        raise Ask(missing(table, {"time"}))
    when, out, left, name0 = c.time(use["time"], use["clock"]), {}, Counter(), name_from(table.name)
    get = {r: c.numbers(use[r]) if use[r] else None for r in ("open", "high", "low", "close", "volume")}
    for i, t in enumerate(when):
        if t is None or not get["close"][i]:
            left["no day or no price in it"] += 1
            continue
        name = c.cells[use["symbol"]][i] if use["symbol"] else name0
        out.setdefault(name, []).append((t,) + tuple(get[r][i] if get[r] else None for r in ("open", "high", "low", "close", "volume")))
    for rows in out.values():
        rows.sort(key=lambda r: r[0])
    return Found("prices", table, use, out, (), (), left)


def wide_prices(c, table):
    when = c.find("time") or c.find("time_in")
    days, out = c.time(when), {}
    for t in table.titles:
        if t != when:
            out[t] = sorted((d, None, None, None, x, None) for d, x in zip(days, c.numbers(t)) if d and x)
    return Found("prices", table, {"time": when, "close": "one column for each name"}, {k: v for k, v in out.items() if v})


def bare_prices(c):
    """no titles at all: a moment, and then open, high, low, close, volume, as the price files of exchanges are"""
    first = c.t.titles[0]
    if not c.moments(first) or not all(c.is_number(t) for t in c.t.titles[1:6]):
        raise Ask(missing(c.t, set()))
    o, h, lo, cl = (c.numbers(t) for t in c.t.titles[1:5])
    if all(a is None or (b >= a >= x and b >= y >= x) for a, b, x, y in list(zip(o, h, lo, cl))[:2000] if None not in (b, x, y)):
        c.say.update(dict(zip(("time", "open", "high", "low", "close", "volume"), c.t.titles)))
        return "prices"
    raise Ask(missing(c.t, set()))


def news(c, table):
    use = {"time": c.find("time") or c.find("time_in"), "clock": c.find("clock"), "text": c.find("text"), "symbol": c.find("symbol")}
    when = c.time(use["time"], use["clock"])
    data = [(t, c.cells[use["symbol"]][i] if use["symbol"] else "", c.cells[use["text"]][i], i) for i, t in enumerate(when) if t and c.cells[use["text"]][i]]
    return Found("news", table, use, data)


def positions(c, table, sure=False):
    use = {r: c.find(r) for r in ("time", "symbol", "share", "value", "qty", "price", "side", "group")}
    when = c.moments(use["time"]) if use["time"] else None
    data, left = [], Counter()
    for i in range(len(table.rows)):
        name = c.cells[use["symbol"]][i]
        get = {r: c.numbers(use[r])[i] if use[r] else None for r in ("share", "value", "qty", "price")}
        value = get["value"] if get["value"] is not None else get["share"] if get["share"] is not None else get["qty"] * get["price"] if get["qty"] and get["price"] else None
        if not name or re.search(r"\b(total|sum|cash)\b", name, re.I) or not (value or get["qty"]):
            left["no name or no size in it, like the sum at the end"] += 1
            continue
        short = use["side"] and side(c.cells[use["side"]][i]) == -1
        data.append({"name": name, "value": -abs(value) if short and value else value, "qty": get["qty"], "share": get["share"], "group": c.cells[use["group"]][i] if use["group"] else "", "t": when[i] if when else None})
    if not data:
        raise Ask(missing(table, {"time"}))
    days, doubts = sorted({x["t"].date() for x in data if x["t"]}), []
    if len(days) > 1 and len(data) > 1.5 * len({x["name"] for x in data}):
        by = Counter(x["t"].date() for x in data if x["t"])
        if len(data) > len({(x["t"], x["name"]) for x in data}) or len(data) < 2 * len(days) or by[days[-1]] < 0.5 * max(by.values()):
            if not c.say and not sure and not re.search(r"\b(acquired|purchased?|bought|since|opened)\b", plain(use["time"])):
                raise Ask(f"{table.name}: the same names stand there again and again. Is it a list of buys and sells? I do not see which column says what was bought and what was sold.\n{table.show()}")
        else:                                                                # what somebody held on every day: today is the last one
            data = [x for x in data if x["t"] and x["t"].date() == days[-1]]
            doubts.append(f"it has the positions of {len(days):,} days, and I took the last one, {days[-1].day} {days[-1]:%B %Y}")
    return Found("positions", table, use, data, (), doubts, left)


def orders(c, table):
    use = {"time": c.find("time") or c.find("time_in"), "clock": c.find("clock")}
    for r in ("symbol", "side", "decided", "wanted", "got", "price", "after", "volume"):
        use[r] = c.find(r)
    use["price"] = use["price"] or c.find("price_in")
    if not use["got"]:
        use["got"] = c.find("qty")
    if not use["got"] and use["volume"]:                                     # then it is not the volume of the day, it is how many were traded
        use["got"], use["volume"] = use["volume"], None
    if not use["wanted"]:
        use["wanted"] = use["got"]
    if not (use["got"] and use["price"]):
        raise Ask(missing(table, {"time"}))
    bare = {t: plain(t).replace("%", "").replace("percent", "").strip() for t in table.titles}
    move = next((t for t in table.titles if bare[t] in ("move", "volatility", "daily volatility", "usual move", "daily move", "vol", "sigma") and t not in c.taken and c.is_number(t)), None)
    market = next((t for t in table.titles if bare[t] in ("market", "market move", "index move", "benchmark move", "index", "market return", "index return") and t not in c.taken and c.is_number(t)), None)
    note = next((t for t in table.titles if plain(t) in ("note", "notes", "comment", "comments")), None)
    fee, fee_cols = fees_of(c)
    when, data, left = c.time(use["time"], use["clock"]) if use["time"] else [None] * len(table.rows), [], Counter()
    for i in range(len(table.rows)):
        get = {r: c.numbers(use[r])[i] if use[r] else None for r in ("decided", "wanted", "got", "price", "after", "volume")}
        s = side(c.cells[use["side"]][i])
        if not s or not get["decided"] or not get["wanted"] or (get["got"] and not get["price"]):
            left["side, price or size is missing"] += 1
            continue
        data.append(dict(get, t=when[i], name=c.cells[use["symbol"]][i] if use["symbol"] else name_from(table.name), side=s, fee=fee[i] if fee else None, move=c.numbers(move)[i] if move else None,
                         market=c.numbers(market)[i] if market else None, note=c.cells[note][i] if note else "", row=i))
    if not data:
        raise Ask(missing(table, {"time"}))
    return Found("orders", table, dict(use, fee=" + ".join(fee_cols) or None), data, (), (), left)
