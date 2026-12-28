"""Makes the export of an order system that does not exist: python3 make_export.py <folder> [seed]

It is as unfriendly as real ones are: two lines above the titles, semicolons, 1.234,56, days like 05.01.2026, the exchange behind each name, the fee in euros,
two prices that look alike (the limit, and the price when somebody wanted it), and a total at the end.
"""
import datetime
import os
import random
import sys

NAMES = {"NORV": 86.0, "HARB": 23.5, "KEST": 141.0, "LUMA": 9.8, "ORSA": 57.0, "TILD": 310.0, "VELA": 34.2}


def make(folder, seed=5):
    luck, comma = random.Random(seed), lambda x, n: f"{x:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    os.makedirs(folder, exist_ok=True)
    lines, day, fees, asked, done = [], datetime.date(2026, 1, 5), 0, 0, 0
    for k in range(60):
        name = luck.choice(sorted(NAMES))
        buy, wanted = luck.random() < 0.5, luck.choice((150, 300, 450, 800, 1200, 2500, 4000))
        price = round(NAMES[name] * luck.uniform(0.93, 1.07), 2)
        got = 0 if luck.random() < 0.07 else wanted
        paid = price * (1 + (1 if buy else -1) * luck.uniform(-0.1, 0.4) / 100)
        fee = round(max(4.9, got * paid * 0.0001), 2) if got else 0
        limit = round(price * (1.01 if buy else 0.99), 2)
        fees, asked, done = fees + fee, asked + wanted, done + got
        lines.append(";".join((f"A-{7001 + k}", f"{day:%d.%m.%Y}", f"{name} {luck.choice(('GY', 'LN', 'FP'))} Equity", "B" if buy else "S", comma(wanted, 0), comma(got, 0), comma(limit, 2), comma(price, 2),
                               comma(paid, 4) if got else "", comma(fee, 2), luck.choice(("", "", "", "thin book", "client in a hurry", "worked over the day")))))
        if k % 2:
            day += datetime.timedelta(days=3 if day.weekday() == 4 else 1)
    with open(os.path.join(folder, "export.csv"), "w", encoding="cp1252", newline="") as fh:
        fh.write("Order blotter, all desks;;;;;;;;;;\r\nPrinted on 16.02.2026, amounts in €;;;;;;;;;;\r\n\r\nOrder No;Trade Date;Instrument;B/S;Ordered;Executed;Limit;Arrival;Avg Px;Commission EUR;Remark\r\n"
                 + "\r\n".join(lines) + f"\r\nTotal;;;;{comma(asked, 0)};{comma(done, 0)};;;;{comma(fees, 2)};\r\n")


if __name__ == "__main__":
    make(sys.argv[1], *map(int, sys.argv[2:3]))
