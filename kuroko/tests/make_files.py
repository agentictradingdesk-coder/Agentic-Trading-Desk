"""Made-up trades of a made-up trader, written the way different brokers and exchanges write them. The answer is known, so every way of writing has to give the same answer.

  python3 make_files.py <folder>
"""
import csv
import os
import random
import sys
import zipfile
from datetime import datetime, timedelta

COINS = {"BTC": 64000, "ETH": 3100, "SOL": 150, "XRP": 0.62, "DOGE": 0.14, "AVAX": 31}
SHARES = {"AAPL": 228, "MSFT": 415, "NVDA": 131, "KO": 63, "XOM": 117, "JPM": 221}


def fmt(x, n=8):
    return f"{x:.{n}f}".rstrip("0").rstrip(".")


def trades(rng, names, n, start=datetime(2026, 2, 2, 7, 0), long_only=False, fee=0.0005, clock=True, money=2000):
    """n whole trades, one after the other in each name: (name, side, in, out, qty, price in, price out, fee in, fee out)"""
    out, free = [], {k: start for k in names}
    t = start
    price = dict(names)
    while len(out) < n:
        t += timedelta(minutes=rng.expovariate(1 / 95))
        name = rng.choice([k for k in names])
        if free[name] > t:
            continue
        price[name] *= 1 + rng.gauss(0, 0.004)
        p, side = price[name], 1 if long_only or rng.random() < 0.6 else -1
        digits = 2 if p > 5 else 5
        qty = max(1, round(money * rng.uniform(0.5, 2) / p)) if long_only else float(f"{money * rng.uniform(0.5, 2) / p:.3g}")
        p, hold = round(p, digits), timedelta(minutes=rng.uniform(3, 240))
        q = round(p * (1 + rng.gauss(0.0002, 0.008)), digits)
        a, b = t.replace(microsecond=0), (t + hold).replace(microsecond=0)
        out.append((name, side, a, b, qty, p, q, qty * p * fee, qty * q * fee))
        free[name] = b + timedelta(minutes=1)
    return out


def answer(rows, mult=1):
    gross = sum(s * (q - p) * n * mult for _, s, _, _, n, p, q, _, _ in rows)
    return {"trades": len(rows), "gross": gross, "fees": sum(r[7] + r[8] for r in rows), "net": gross - sum(r[7] + r[8] for r in rows)}


def singles(rows):
    """the buys and sells of the trades, in the order of time: (time, name, +1 or -1, qty, price, fee, result, is it the way in)"""
    out = []
    for n, s, a, b, q, p, x, f, g in rows:
        out += [(a, n, s, q, p, f, 0.0, True, s), (b, n, -s, q, x, g, s * (x - p) * q, False, s)]
    return sorted(out, key=lambda r: r[0])


def write(path, head, rows, sep=",", above=(), quote=csv.QUOTE_MINIMAL, code="utf-8", below=()):
    with open(path, "w", encoding=code, newline="") as fh:
        for line in above:
            fh.write(line + "\r\n")
        w = csv.writer(fh, delimiter=sep, quoting=quote)
        if head:
            w.writerow(head)
        w.writerows(rows)
        for line in below:
            fh.write(line + "\r\n")


def excel(path, sheets):
    """an Excel file with nothing but the standard library: strings in the shared table, days as numbers with a style"""
    strings, ids, body = [], {}, []

    def text(s):
        if s not in ids:
            ids[s] = len(strings)
            strings.append(s)
        return ids[s]

    def letters(i):
        s = ""
        while i >= 0:
            s, i = chr(65 + i % 26) + s, i // 26 - 1
        return s
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    for _, rows in sheets:
        out = []
        for r, row in enumerate(rows, 1):
            cells = ""
            for i, v in enumerate(row):
                at = f"{letters(i)}{r}"
                if v is None or v == "":
                    continue
                if isinstance(v, datetime):
                    cells += f'<c r="{at}" s="1"><v>{(v - datetime(1899, 12, 30)).total_seconds() / 86400!r}</v></c>'
                elif isinstance(v, (int, float)):
                    cells += f'<c r="{at}"><v>{v!r}</v></c>'
                else:
                    cells += f'<c r="{at}" t="s"><v>{text(v)}</v></c>'
            out.append(f'<row r="{r}">{cells}</row>')
        body.append(f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{"".join(out)}</sheetData></worksheet>')
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        z.writestr("xl/workbook.xml", f'<workbook {ns}><sheets>{"".join(f"""<sheet name="{esc(n)}" sheetId="{k}" r:id="rId{k}"/>""" for k, (n, _) in enumerate(sheets, 1))}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(f"""<Relationship Id="rId{k}" Target="worksheets/sheet{k}.xml"/>""" for k in range(1, len(sheets) + 1))}</Relationships>')
        z.writestr("xl/styles.xml", f'<styleSheet {ns}><cellXfs><xf numFmtId="0"/><xf numFmtId="22"/></cellXfs></styleSheet>')
        z.writestr("xl/sharedStrings.xml", f'<sst {ns}>{"".join(f"<si><t>{esc(s)}</t></si>" for s in strings)}</sst>')
        for k, b in enumerate(body, 1):
            z.writestr(f"xl/worksheets/sheet{k}.xml", b)


def german(x, n=2):
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def make(folder, seed=1):
    """writes all of them. {file: the right answer}"""
    os.makedirs(folder, exist_ok=True)
    rng, right = random.Random(seed), {}
    at = lambda f: os.path.join(folder, f)
    coins = trades(rng, COINS, 260)
    stocks = trades(rng, SHARES, 180, long_only=True, fee=0.0003)

    # a crypto exchange, spot: numbers and coins in one cell, newest first, a part of the fees in a third coin whose price is in the file
    spot = trades(rng, COINS, 200, long_only=True, money=90000)
    spot = [(n, s, a, b, q, p, x, 0.0, 0.0) for n, s, a, b, q, p, x, _, _ in spot]
    rows, fees = [], 0.0
    for t, n, s, q, p, _, _, _, _ in reversed(singles(spot)):
        fee_coin = "USDT" if s < 0 else n
        f = q * 0.001 if s > 0 else q * p * 0.001
        fees += f * p if s > 0 else f
        rows.append([f"{t:%Y-%m-%d %H:%M:%S}", n + "USDT", "BUY" if s > 0 else "SELL", fmt(p), fmt(q) + n, fmt(q * p) + "USDT", fmt(f, 12) + fee_coin])
    write(at("exchange_spot.csv"), ["Date(UTC)", "Pair", "Side", "Price", "Executed", "Amount", "Fee"], rows)
    a = answer(spot)
    right["exchange_spot.csv"] = dict(a, fees=fees, net=a["gross"] - fees)

    # the same exchange, futures: with the result of each sale and the fee coin beside it
    write(at("exchange_futures.csv"), ["Date(UTC)", "Symbol", "Side", "Price", "Quantity", "Amount", "Fee", "Fee Coin", "Realized Profit", "Quote Asset"],
          [[f"{t:%Y-%m-%d %H:%M:%S}", n + "USDT", "BUY" if s > 0 else "SELL", fmt(p), fmt(q), fmt(q * p), fmt(-f), "USDT", fmt(r), "USDT"] for t, n, s, q, p, f, r, _, _ in reversed(singles(coins))])
    right["exchange_futures.csv"] = answer(coins)

    # closed positions: 'closing direction' is the other way round, and the result is after the fees, which stand in no column
    write(at("closed_positions.csv"), ["Contracts", "Closing Direction", "Qty", "Entry Price", "Exit Price", "Closed P&L", "Exit Type", "Trade Time(UTC+0)"],
          [[n + "USDT", "Sell" if s > 0 else "Buy", fmt(q), fmt(p), fmt(x), fmt(s * (x - p) * q - f - g), "Trade", f"{b:%H:%M %Y-%m-%d}"] for n, s, a, b, q, p, x, f, g in reversed(coins)])
    right["closed_positions.csv"] = answer(coins)

    # MetaTrader 5 as Excel: lines above, titles twice, and below the positions the same once more as orders and deals
    lots = [(n, s, a, b, round(max(q, 0.01), 2), p, x, 0, 0) for n, s, a, b, q, p, x, _, _ in trades(rng, COINS, 150, money=90000)]
    pos = [["Trade History Report"], ["Name:", "", "", "A Trader"], ["Account:", "", "", "1234567 (USD, Demo, Hedge)"], ["Positions"],
           ["Time", "Position", "Symbol", "Type", "Volume", "Price", "S / L", "T / P", "Time", "Price", "Commission", "Swap", "Profit"]]
    fees = 0.0
    for k, (n, s, a, b, q, p, x, _, _) in enumerate(lots):
        c, w = round(-0.0006 * q * p, 2), round(-0.0001 * q * p, 2) if a.date() != b.date() else 0
        fees -= c + w
        pos.append([f"{a:%Y.%m.%d %H:%M:%S}", 5000 + k, n + "USD", "buy" if s > 0 else "sell", q, p, "", "", f"{b:%Y.%m.%d %H:%M:%S}", x, c, w, round(s * (x - p) * q, 2)])
    pos += [["Orders"], ["Open Time", "Order", "Symbol", "Type", "Volume", "Price", "S / L", "T / P", "Time", "State", "", "Comment"]]
    for k, (t, n, s, q, p, *_) in enumerate(singles(lots)):
        pos.append([f"{t:%Y.%m.%d %H:%M:%S}", 7000 + k, n + "USD", "buy" if s > 0 else "sell", f"{q} / {q}", "market", "", "", f"{t:%Y.%m.%d %H:%M:%S}", "filled", "", ""])
    pos += [["Deals"], ["Time", "Deal", "Symbol", "Type", "Direction", "Volume", "Price", "Order", "Commission", "Fee", "Swap", "Profit", "Balance", "Comment"]]
    pos.append([f"{lots[0][2]:%Y.%m.%d %H:%M:%S}", 1, "", "balance", "", "", "", "", 0, 0, 0, 10000, 10000, "deposit"])
    for k, (t, n, s, q, p, _, r, first, _) in enumerate(singles(lots)):
        pos.append([f"{t:%Y.%m.%d %H:%M:%S}", 9000 + k, n + "USD", "buy" if s > 0 else "sell", "in" if first else "out", q, p, 7000 + k, round(-0.0003 * q * p, 2), 0, 0, round(r, 2), "", ""])
    excel(at("metatrader5.xlsx"), [("Sheet1", pos)])
    a = {"trades": len(lots), "gross": sum(round(s * (x - p) * q, 2) for _, s, _, _, q, p, x, _, _ in lots), "fees": fees}
    right["metatrader5.xlsx"] = dict(a, net=a["gross"] - fees)

    # MetaTrader 4: a web page
    cells = lambda r, tag="td": "<tr align=right>" + "".join(f"<{tag}>{x}</{tag}>" for x in r) + "</tr>\n"
    html = "<html><head><title>Statement: 123</title></head><body><table cellspacing=1><tr align=left><td colspan=2><b>Account: 123</b></td><td colspan=5><b>Name: A Trader</b></td></tr>\n<tr><td colspan=13><b>Closed Transactions:</b></td></tr>\n"
    html += cells(["Ticket", "Open Time", "Type", "Size", "Item", "Price", "S / L", "T / P", "Close Time", "Price", "Commission", "Taxes", "Swap", "Profit"])
    for k, (n, s, a, b, q, p, x, _, _) in enumerate(lots):
        html += cells([5000 + k, f"{a:%Y.%m.%d %H:%M:%S}", "buy" if s > 0 else "sell", q, n.lower() + "usd", p, "0.00", "0.00", f"{b:%Y.%m.%d %H:%M:%S}", x, round(-0.0006 * q * p, 2), "0.00", round(-0.0001 * q * p, 2) if a.date() != b.date() else 0, f"{round(s * (x - p) * q, 2):,.2f}".replace(",", " ")])
    html += "<tr><td colspan=10>&nbsp;</td><td>-1.00</td><td>0.00</td><td>-2.00</td><td>12.00</td></tr><tr><td colspan=13><b>Closed P/L: 12.00</b></td></tr></table></body></html>"
    open(at("metatrader4.htm"), "w", encoding="utf-8").write(html)
    right["metatrader4.htm"] = dict(right["metatrader5.xlsx"])

    # a chart program: two rows for each trade, and the result in both
    rows, cum = [], 0
    for k, (n, s, a, b, q, p, x, f, g) in enumerate([r for r in coins if r[0] == "SOL"], 1):
        net = s * (x - p) * q - f - g
        cum += net
        word = "long" if s > 0 else "short"
        same = [fmt(q), fmt(q * p), fmt(net, 2), fmt(100 * net / (q * p), 2), fmt(q * 0.4, 2), "0.3", fmt(-q * 0.5, 2), "-0.4", fmt(cum, 2), "0.1"]
        rows += [[k, f"Exit {word}", f"{b:%Y-%m-%d %H:%M}", "TP" if net > 0 else "SL", fmt(x)] + same, [k, f"Entry {word}", f"{a:%Y-%m-%d %H:%M}", "Breakout", fmt(p)] + same]
    write(at("chart_strategy.csv"), ["Trade #", "Type", "Date and time", "Signal", "Price USDT", "Position size (qty)", "Position size (value)", "Net P&L USDT", "Net P&L %", "Favorable excursion USDT", "Favorable excursion %",
                                     "Adverse excursion USDT", "Adverse excursion %", "Cumulative P&L USDT", "Cumulative P&L %"], rows)
    right["chart_strategy.csv"] = answer([r for r in coins if r[0] == "SOL"])

    # a big broker: a statement in chapters
    rows = [["Statement", "Header", "Field Name", "Field Value"], ["Statement", "Data", "Title", "Activity Statement"], ["Account Information", "Header", "Field Name", "Field Value"], ["Account Information", "Data", "Base Currency", "USD"],
            ["Trades", "Header", "DataDiscriminator", "Asset Category", "Currency", "Symbol", "Date/Time", "Quantity", "T. Price", "C. Price", "Proceeds", "Comm/Fee", "Basis", "Realized P/L", "MTM P/L", "Code"]]
    for t, n, s, q, p, f, r, first, _ in sorted(singles(stocks), key=lambda r: (r[1], r[0])):
        rows.append(["Trades", "Data", "Order", "Stocks", "USD", n, f"{t:%Y-%m-%d, %H:%M:%S}", f"{int(s * q):,}", fmt(p, 4), fmt(p, 4), fmt(-s * q * p, 4), fmt(-f, 6), "", "0" if first else fmt(r, 6), "0", "O" if first else "C"])
    rows += [["Trades", "SubTotal", "", "Stocks", "USD", "AAPL", "", "0", "", "", "12.3", "-1", "", "5", "0", ""], ["Trades", "Total", "", "Stocks", "USD", "", "", "", "", "", "12.3", "-1", "", "5", "0", ""],
             ["Dividends", "Header", "Currency", "Date", "Description", "Amount"], ["Dividends", "Data", "USD", "2026-03-02", "KO(US1912161007) Cash Dividend USD 0.51 per Share (Ordinary Dividend)", "51"], ["Dividends", "Data", "Total", "", "", "51"]]
    write(at("broker_statement.csv"), None, rows)
    right["broker_statement.csv"] = answer(stocks)

    # a phone broker: dollar signs, minus as brackets, dividends in between, and only days
    days = [(n, s, a.replace(hour=0, minute=0, second=0), max(b, a + timedelta(days=1)).replace(hour=0, minute=0, second=0), q, p, x, 0.0, 0.0) for n, s, a, b, q, p, x, _, _ in stocks[:90]]
    seen, keep = {}, []
    for r in days:
        if seen.get(r[0], datetime(2000, 1, 1)) < r[2]:
            keep.append(r)
            seen[r[0]] = r[3]
    usd = lambda x: f"(${-x:,.2f})" if x < 0 else f"${x:,.2f}"
    rows = [[f"{t.month}/{t.day}/{t.year}"] * 2 + [f"{(t + timedelta(days=1)):%-m/%-d/%Y}", n, n + " Inc", "Buy" if s > 0 else "Sell", f"{int(q)}", usd(p), usd(-s * q * p)] for t, n, s, q, p, *_ in reversed(singles(keep))]
    rows.insert(5, ["3/2/2026", "3/2/2026", "3/2/2026", "KO", "Cash Div: R/D 2026-02-20 P/D 2026-03-02", "CDIV", "", "", "$7.24"])
    rows.insert(9, ["2/20/2026", "2/20/2026", "2/20/2026", "", "ACH Deposit", "ACH", "", "", "$5,000.00"])
    write(at("phone_broker.csv"), ["Activity Date", "Process Date", "Settle Date", "Instrument", "Description", "Trans Code", "Quantity", "Price", "Amount"], rows, quote=csv.QUOTE_ALL,
          below=['"","","","","","","","",""', '"The data provided is for informational purposes only."'])
    right["phone_broker.csv"] = answer(keep)

    # an app from Europe: the action in words, dividends and deposits in between, taxes in a column of their own
    rows = [["Deposit", "2026-02-01 09:00:00.000", "", "", "", "", "D1", "", "", "", "", "", "", "5000.00", "EUR", "", "", ""]]
    fees = 0.0
    for k, (t, n, s, q, p, *_ ) in enumerate(singles(stocks)):
        f = round(q * p * 0.0015, 2)
        fees += f
        rows.append(["Market buy" if s > 0 else "Limit sell", f"{t:%Y-%m-%d %H:%M:%S}.123", "US0378331005", n, n + " Inc", "", f"EOF{k}", f"{q:.10f}", f"{p:.10f}", "USD", "1.00", "", "", f"{q * p + s * f:.2f}", "USD", "", "", f"{f:.2f}"])
    rows.insert(20, ["Dividend (Dividend)", "2026-03-02 11:00:00", "US1912161007", "KO", "Coca-Cola", "", "", "3.0", "0.51", "USD", "1.00", "", "", "1.53", "USD", "0.23", "USD", ""])
    write(at("app_history.csv"), ["Action", "Time", "ISIN", "Ticker", "Name", "Notes", "ID", "No. of shares", "Price / share", "Currency (Price / share)", "Exchange rate", "Result", "Currency (Result)", "Total", "Currency (Total)",
                                  "Withholding tax", "Currency (Withholding tax)", "Currency conversion fee"], rows)
    a = answer(stocks)
    right["app_history.csv"] = dict(a, fees=fees, net=a["gross"] - fees)

    # a broker with German numbers: day and time in two columns, columns without a title, buys and sells only by the sign
    rows, fees = [], 0.0
    for t, n, s, q, p, *_ in reversed(singles(stocks)):
        f = round(2 + q * p * 0.0004, 2)
        fees += f
        rows.append([f"{t:%d-%m-%Y}", f"{t:%H:%M}", n + " INC", "US0378331005", "NDQ", "XNAS", str(int(s * q)), german(p, 4), "EUR", german(-s * q * p), "EUR", german(-s * q * p), "EUR", "", german(-f), "EUR", german(-s * q * p - f), "EUR", "9f1c"])
    write(at("german_broker.csv"), ["Datum", "Uhrzeit", "Produkt", "ISIN", "Referenzbörse", "Ausführungsort", "Anzahl", "Kurs", "", "Wert in Lokalwährung", "", "Wert", "", "Wechselkurs", "Transaktionsgebühren", "", "Gesamt", "", "Order-ID"], rows)
    right["german_broker.csv"] = dict(a, fees=fees, net=a["gross"] - fees)

    # a coin shop: lines above the titles, the zone behind the time
    rows, fees = [], 0.0
    for t, n, s, q, p, *_ in singles([r for r in spot[:120]]):
        f = round(q * p * 0.006, 2)
        fees += f
        rows.append([f"{t:%Y-%m-%d %H:%M:%S} UTC", "Buy" if s > 0 else "Sell", n, fmt(s * q), "USD", f"${p:,.5f}", f"${q * p:,.2f}", f"${q * p + s * f:,.2f}", f"${f:,.2f}", f"{'Bought' if s > 0 else 'Sold'} {fmt(q)} {n} for {q * p:,.2f} USD"])
    rows.insert(3, ["2026-02-03 10:00:00 UTC", "Receive", "BTC", "0.01", "USD", "$64,000.00", "$640.00", "$640.00", "$0.00", "Received 0.01 BTC"])
    write(at("coin_shop.csv"), ["Timestamp", "Transaction Type", "Asset", "Quantity Transacted", "Price Currency", "Price at Transaction", "Subtotal", "Total (inclusive of fees and/or spread)", "Fees and/or Spread", "Notes"], rows,
          above=["", "Transactions", "User,A Trader,1234"])
    a = answer(spot[:120])
    right["coin_shop.csv"] = dict(a, fees=fees, net=a["gross"] - fees)

    # an exchange with letters around its coins and an order number: one order in three pieces
    rows = []
    for k, (t, n, s, q, p, f, *_) in enumerate(singles([r for r in coins if r[0] in ("ETH", "SOL")])):
        for j, part in enumerate((0.5, 0.3, 0.2)):
            rows.append([f"T{k}-{j}", f"O{k}", {"ETH": "XETHZUSD", "SOL": "SOL/USD"}[n], f"{t:%Y-%m-%d %H:%M:%S}.{j}123", "buy" if s > 0 else "sell", "limit", fmt(p), fmt(q * p * part), fmt(f * part), fmt(q * part, 10), "0.00000", "", "L1,L2"])
    write(at("exchange_pieces.csv"), ["txid", "ordertxid", "pair", "time", "type", "ordertype", "price", "cost", "fee", "vol", "margin", "misc", "ledgers"], rows, quote=csv.QUOTE_ALL)
    right["exchange_pieces.csv"] = answer([r for r in coins if r[0] in ("ETH", "SOL")])

    # an exchange without a middleman: 'Open Long', 'Close Short', the American day with a dash
    write(at("onchain_exchange.csv"), ["time", "coin", "dir", "px", "sz", "ntl", "fee", "closedPnl"],
          [[f"{t:%m/%d/%Y} - {t:%H:%M:%S}", n, ("Open " if first else "Close ") + ("Long" if side > 0 else "Short"), fmt(p), fmt(q), fmt(q * p), fmt(f), fmt(r)] for t, n, s, q, p, f, r, first, side in reversed(singles(coins))])
    right["onchain_exchange.csv"] = answer(coins)

    # options: one is a hundred shares, and some run out and are worth nothing
    opts = []
    for k, (n, s, a, b, q, p, x, _, _) in enumerate(stocks[:60]):
        label = f"{n} 0{3 + k % 6}/{10 + k % 18}/2026 {round(p / 5) * 5}.00 C"
        opts.append((f"{label} #{k}", 1, a, b, 1 + k % 4, round(p * 0.02, 2), 0.0 if k % 7 == 0 else round(max(0.05, p * 0.02 * (1 + 40 * (x / p - 1))), 2)))
    rows, gross, fees = [], 0.0, 0.0
    for name, _, a, b, q, p, x in opts:
        f = round(0.65 * q, 2)
        rows.append((a, [f"{a:%m/%d/%Y}", "Buy to Open", name, "CALL", str(q), f"${p:.2f}", f"${f:.2f}", f"-${100 * q * p + f:,.2f}"]))
        fees += f
        if x == 0:
            rows.append((b, [f"{b:%m/%d/%Y} as of {b:%m/%d/%Y}", "Expired", name, "CALL", str(-q), "", "", ""]))
        else:
            fees += f
            rows.append((b, [f"{b:%m/%d/%Y}", "Sell to Close", name, "CALL", str(q), f"${x:.2f}", f"${f:.2f}", f"${100 * q * x - f:,.2f}"]))
        gross += 100 * q * (x - p)
    rows.sort(key=lambda r: r[0])
    write(at("options.csv"), ["Date", "Action", "Symbol", "Description", "Quantity", "Price", "Fees & Comm", "Amount"], [r for _, r in reversed(rows)], quote=csv.QUOTE_ALL)
    right["options.csv"] = {"trades": len(opts), "gross": gross, "fees": fees, "net": gross - fees}

    # a trader's own list in Excel, with real Excel days and a sum below
    sheet = [["My trades 2026"], [], ["Date", "Coin", "Long/Short", "Entry", "Exit", "Size", "Fees", "P/L", "Setup"]]
    for k, (n, s, a, b, q, p, x, f, g) in enumerate(coins):
        sheet.append([a, n, "Long" if s > 0 else "Short", p, x, q, round(f + g, 4), round(s * (x - p) * q - f - g, 4), ["breakout", "dip", "news"][k % 3]])
    sheet.append(["", "", "", "", "", "", sum(r[6] for r in sheet[3:]), sum(r[7] for r in sheet[3:]), ""])
    excel(at("my_own_list.xlsx"), [("Trades", sheet), ("Notes", [["some words"], ["more words"]])])
    right["my_own_list.xlsx"] = answer(coins)

    # nothing but the day, the name and the result
    write(at("only_results.csv"), ["Date", "Ticker", "P&L"], [[f"{b:%Y-%m-%d}", n, f"{s * (x - p) * q - f - g:.2f}"] for n, s, a, b, q, p, x, f, g in coins])
    a = answer(coins)
    right["only_results.csv"] = {"trades": a["trades"], "net": a["net"]}
    return right


if __name__ == "__main__":
    for name, a in make(sys.argv[1]).items():
        print(f"{name:24} " + "  ".join(f"{k} {v:,.2f}" for k, v in a.items()))
