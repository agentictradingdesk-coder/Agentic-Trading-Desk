"""What brokers, exchanges and trading systems call their columns. The better names stand first."""
import functools
import re

NAMES = {
    "time_in": "open time, opentime, entry time, entrytime, entry date, entry datetime, date opened, open date, opened, opened at, time opened, opening time, opening date, entry timestamp, open timestamp, "
               "buy date, date in, time in, eröffnungszeit, eröffnet, eröffnet am, fecha apertura, hora apertura, fecha de apertura, fecha entrada, entry",
    "time_out": "close time, closetime, exit time, exittime, exit date, exit datetime, date closed, close date, closed, closed at, time closed, closing time, closing date, exit timestamp, close timestamp, closed time, "
                "sell date, date out, time out, schließzeit, geschlossen, geschlossen am, fecha cierre, hora cierre, fecha de cierre, fecha salida, exit",
    "time": "date time, datetime, date and time, trade date time, time, date, timestamp, trade date, trade time, execution time, exec time, exec date, executed at, execution date, filled at, fill time, filled time, order filled, transaction date, "
            "transaction time, activity date, run date, created at, create time, created time, created, order time, update time, datum uhrzeit, datum, zeit, zeitpunkt, fecha hora, fecha y hora, fecha, day, open time utc, "
            "date opération, date d opération, data, data operazione, data e ora, data hora",
    "clock": "time, clock, uhrzeit, tijd, hora, heure, trade time, exec time",
    "symbol": "symbol, ticker, instrument, trading pair, pair, currency pair, market, coin, asset, underlying, contract, contracts, security, item, product, stock, share name, name, produkt, wertpapier, producto, valor, "
              "instrumento, símbolo, company, company name, security name, stock name, instrument name, asset name, fund, fund name, issuer, issuer name, holding, firm, token, crypto, coin name, bezeichnung, unternehmen, nombre, empresa, "
              "titre, libellé, titolo, ativo, title of security, security description, description, isin",
    "side": "side, buy sell, b s, bs, direction, dir, order side, trade side, action, closing direction, trans code, transaction type, trade type, long short, position side, position type, trans type, type, richtung, "
            "market pos, market position, kauf verkauf, transaktion, aktion, vorgang, compra venta, operación, sentido, tipo, lado, activity type, sens, segno, operação, transactie",
    "qty": "quantity, qty, filled qty, filled quantity, exec qty, executed qty, executed quantity, executed, filled, shares, units, size, position size qty, no of shares, number of shares, quantity transacted, closed size, "
           "trade size, volume, vol, lots, contracts, sz, stück, stk, anzahl, menge, aantal, cantidad, títulos, quantité, quantità, quantidade, amount",
    "price": "price, avg price, average price, avg filled price, filled price, fill price, avg fill price, exec price, execution price, trade price, t price, px, price share, price per share, share price, price per unit, unit price, rate, kurs, "
             "ausführungskurs, koers, precio, cours, prix, prezzo, preço, price at transaction, spot price at transaction, deal price, paid",
    "price_in": "entry price, open price, avg entry price, average entry price, avg entry, price in, opening price, open rate, entry px, buy price, cost price, einstiegskurs, precio entrada, precio de entrada, precio apertura, precio de apertura, entry, open, in, entrada",
    "price_out": "exit price, close price, avg exit price, average exit price, avg exit, avg close price, price out, closing price, close rate, exit px, sell price, ausstiegskurs, precio salida, precio de salida, precio cierre, precio de cierre, exit, close, out, salida",
    "pnl": "net pnl, net profit, net profit loss, realized pnl, realised pnl, realized profit, realized profit loss, realised profit loss, realized gain loss, closed pnl, closedpnl, pnl, total pnl, trade pnl, profit loss, profit, gain loss, gain, "
           "result, gewinn verlust, gewinn, ergebnis, guv, resultado, beneficio, ganancia, ganancia pérdida",
    "pct": "profit %, net pnl %, pnl %, net profit %, return %, returns %, roi %, roi, return, gain %, gain loss %, profit loss %, change %, rendite, rentabilidad",
    "fee": "fee, fees, commission, commissions, comm fee, comm, fees and comm, trading fee, trading fees, trade fee, transaction fee, transaction fees, transaction costs, total fees, fees and or spread, exchange fee, clearing fee, brokerage, "
           "charge, charges, swap, funding, funding fee, financing, taxes, tax, stamp duty, stamp duty reserve tax, currency conversion fee, regulatory fee, sec fee, finra fee, gebühr, gebühren, provision, kosten, transactiekosten en of, "
           "comisión, comisiones, gastos, tasa, frais, commissioni, taxas, cost of trade",
    "fee_coin": "fee coin, fee currency, fee asset, commission asset, fee unit, fee ccy",
    "currency": "currency, ccy, quote asset, quote currency, price currency, currency primary, currency price share, spot price currency, settlement currency, währung, valuta, divisa, moneda, currency code",
    "money": "amount, net amount, proceeds, total, total amount, net cash, value, notional, notional value, trade value, gross amount, net value, quote quantity, quote qty, quote amount, cost, ntl, turnover, consideration, position size value, "
             "betrag, wert, kurswert, importe, efectivo, totaal, waarde, montant, controvalore, subtotal",
    "order": "order id, orderid, order number, order no, ordertxid, order, orden, auftrag, auftragsnummer, order ref",
    "trade": "trade #, trade number, trade no, position id, position",
    "decided": "decision price, decided, decided at price, arrival price, arrival, arrival mid, mid at arrival, price at decision, signal price, benchmark price, benchmark, reference price, expected price, intended price, mid price, mid",
    "wanted": "wanted, ordered, order qty, order quantity, ordered qty, orig qty, original quantity, target qty, target quantity, intended qty, order size",
    "got": "got, filled, filled qty, filled quantity, executed qty, executed, exec qty, done",
    "after": "after, price after, price at the end, end price",
    "share": "share, weight, weight %, percent, % of portfolio, percent of portfolio, portfolio %, allocation, allocation %, % of total, % of net assets, % net assets, percent of net assets, share of portfolio, gewicht, anteil, peso",
    "value": "market value, position value, mkt value, current value, value, base market value, notional, amount, marktwert, wert, valor de mercado, equity",
    "open": "open, open price, opening price, px open, eröffnung, eröffnungskurs, apertura",
    "high": "high, high price, highest, px high, hoch, tageshoch, máximo, max",
    "low": "low, low price, lowest, px low, tief, tagestief, mínimo, min",
    "close": "adj close, adjusted close, adj close price, close, close last, close price, closing price, last, last price, px last, settle, settlement price, price, schluss, schlusskurs, cierre, último",
    "volume": "volume, vol, trading volume, total volume, day volume, daily volume, market volume, average daily volume, adv, px volume, share volume, umsatz, volumen, number traded, volume usdt",
    "text": "text, headline, news, summary, body, content, story, title, description, nachricht, schlagzeile, meldung, noticia, titular",
    "group": "strategy, setup, tag, tags, playbook, system, signal, exit type, exit reason, reason, account, trader, desk, sector, industry, asset category, asset class, estrategia, strategie, konto, cuenta, branche",
}
UNIT = r"usdt|usdc|usd|eur|gbp|chf|jpy|cad|aud|btc|eth|utc|gmt|et|est|edt|cet|local"


@functools.lru_cache(maxsize=None)
def plain(title):
    """'Realized P&L (USDT)' becomes 'realized pnl', 'Date(UTC)' becomes 'date'"""
    t = re.sub(r" \(\d+\)$", "", title.lower().strip())                      # the number that a second column of the same name got
    t = re.sub(r"p\s*[&/]\s*l\b|profit\s*[&/]\s*loss\b", lambda m: "pnl" if m[0].startswith("p") and "rofit" not in m[0] else "profit loss", t)
    t = re.sub(r"([a-z])([A-Z])", r"\1 \2", t).replace("_", " ")
    t = re.sub(rf"[\(\[]\s*(?:{UNIT}|lots|shares|s|[a-z]{{3}})\s*[\)\]]", " ", t)
    t = t.replace("%", " % ").replace("#", " # ")
    t = re.sub(r"[^\w%#]+", " ", t).strip()
    return re.sub(rf"(?<=\w) (?:{UNIT})$|^(?:{UNIT}) (?=\w)", "", t).strip()


WORDS = {role: [w.strip() for w in names.split(",")] for role, names in NAMES.items()}
ALL = {w for names in WORDS.values() for w in names}


def known(title):
    """is this a title that somebody uses for a column?"""
    return bool(title) and plain(title) in ALL


# where the exact name is not in the list above, a word in it still says what it is: (one of these words, none of those)
HINTS = {
    "time_in": (r"\b(open|opened|opening|entry|entered|buy)\b.*\b(time|date|at)\b|\b(time|date)\b.*\b(opened|entry|in)\b", r"price"),
    "time_out": (r"\b(close|closed|closing|exit|exited|sell)\b.*\b(time|date|at)\b|\b(time|date)\b.*\b(closed|exit|out)\b", r"price"),
    "time": (r"\b(time|date|datum|zeit|fecha|hora|timestamp|datetime)\b", r"\b(settle|settlement|process|expiry|expiration|value|duration|in force)\b"),
    "symbol": (r"\b(symbol|ticker|pair|instrument|coin|market|underlying|asset|stock)\b", r"\b(price|class|category|type|value|amount|fee|quote|currency|pos|position)\b"),
    "side": (r"\b(side|direction|action|market pos|market position)\b", r"\b(price|time|date|amount|quantity|qty|fee)\b"),
    "qty": (r"\b(qty|quantity|size|shares|units|contracts|lots|menge|anzahl|cantidad|filled|executed)\b", r"\b(price|value|time|date|fee|cum|cumulative|remaining|total)\b"),
    "price": (r"\b(price|px|kurs|precio|rate)\b", r"\b(exchange|fx|conversion|stop|limit|trigger|order|liquidation|mark|index|time)\b"),
    "price_in": (r"\b(entry|open|opening|buy|cost)\b.*\b(price|px|rate|kurs)\b", r"\btime\b"),
    "price_out": (r"\b(exit|close|closing|sell)\b.*\b(price|px|rate|kurs)\b", r"\btime\b"),
    "pnl": (r"\b(pnl|profit|gain|result|gewinn|resultado|beneficio)\b", r"%|\b(ratio|factor|target|cumulative|cum|unrealized|unrealised|running|mtm|total balance|take|max|maximum|currency|time)\b"),
    "pct": (r"\b(pnl|profit|gain|return|roi|rendite)\b.*%", r"\b(cumulative|cum|unrealized|unrealised|running|max)\b"),
    "fee": (r"\b(fees?|commissions?|swap|tax|taxes|funding|charges?|brokerage|comisi\w*)\b|gebühr|kosten\b|provision", r"\b(coin|currency|asset|rate|type|ccy|unit|total|subtotal|inclusive|exclusive|time|before|after|net)\b"),
    "decided": (r"\b(arrival|decision|decided|benchmark|expected|intended|signal|reference)\b.*\b(price|px|mid|at)\b", r"\btime\b"),
    "wanted": (r"\b(order|ordered|target|intended|wanted|original)\b.*\b(qty|quantity|size|shares)\b", r"price"),
    "got": (r"\b(filled|executed|exec|done|got)\b.*\b(qty|quantity|size|shares)\b", r"price"),
    "share": (r"\b(weight|allocation|portfolio|assets)\b.*%|%.*\b(portfolio|total|assets|fund|nav)\b|\bweight\b", r"\b(gain|loss|return|change)\b"),
    "value": (r"\b(market|position|current)\b.*\bvalue\b", r"%"),
    "text": (r"\b(headline|news|text|title|summary|story)\b", r"\b(url|link|id)\b"),
    "group": (r"\b(strategy|setup|tag|tags|playbook|system|sector|industry|trader|desk|reason)\b", r"\b(id|time)\b"),
}
HINTS = {k: (re.compile(yes), re.compile(no)) for k, (yes, no) in HINTS.items()}


def fits(role, title):
    """how well a title fits a role: 0 not at all, and the more the better"""
    t, names = plain(title), WORDS[role]
    if t in names:
        return 1000 - names.index(t)
    return 10 if role in HINTS and HINTS[role][0].search(t) and not HINTS[role][1].search(t) else 0
