"""The farm's last five days, made up: what the henhouse, the till and the weather station have sent.

usage: python3 farm/last_days.py              writes outside/, and the first of the five days into docs/NIGHT.toml
       python3 farm/last_days.py day 3        the date of the third day
       python3 farm/last_days.py repair       the till of the third day, whole
       python3 farm/last_days.py recount      the henhouse of the second day, counted again: one basket had been counted twice
"""
import datetime
import os
import random
import re
import sys

FIRST = datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=5)
DAYS = [str(FIRST + datetime.timedelta(days=n)) for n in range(5)]


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def till(n):
    luck = random.Random(f"till {n}")
    rows = [f"{8 + hour}:{luck.randrange(60):02d},{who},{luck.choice((6, 10, 12, 20, 30))}" for hour, who in enumerate(("shop", "shop", "school", "shop", "hotel", "shop", "shop", "shop"))]
    return "time,to,eggs\n" + "\n".join(rows) + "\nend of the day,,\n"


def henhouse(n):
    luck = random.Random(f"hens {n}")
    return "house,eggs\n" + "".join(f"{house},{luck.randrange(30, 60)}\n" for house in ("old barn", "new barn", "orchard"))


def main(a):
    if a[:1] == ["day"] and len(a) == 2:
        print(DAYS[int(a[1]) - 1])
        return
    if a == ["repair"]:
        write(f"outside/till/{DAYS[2]}.csv", till(3))
        return
    if a == ["recount"]:
        write(f"outside/henhouse/{DAYS[1]}.csv", henhouse(2))
        return
    if a:
        sys.exit(__doc__)
    for n, day in enumerate(DAYS, 1):
        write(f"outside/henhouse/{day}.csv", henhouse(n) + ("orchard,24\n" if n == 2 else ""))      # one basket was counted twice, and nobody knows it yet
        write(f"outside/till/{day}.csv", till(n)[:88] if n == 3 else till(n))                          # on the third day somebody pulled the plug
        if n != 4:                                                                                    # on the fourth day the station was silent
            write(f"outside/weather/{day}.txt", "rain" if n == 5 else "dry")
    with open("docs/NIGHT.toml", encoding="utf-8") as fh:
        page = fh.read()
    write("docs/NIGHT.toml", re.sub(r'(?m)^from = "[^"]*"', f'from = "{DAYS[0]}"', page))


if __name__ == "__main__":
    main(sys.argv[1:])
