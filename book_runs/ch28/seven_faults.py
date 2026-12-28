#!/usr/bin/env python3
"""Seven things can happen to a message on its way. Which of them does a recorder notice?

needs: nothing
takes: 16 s
came out: a recorder that only writes everything down notices none of the 8 kinds of trouble. With the numbers it finds 4, with two clocks and a heartbeat 6, with the sender and a check sum all 8
The list of faults is the one of the railway standard EN 50159; the first of them is played twice, for one message and for all that follow. Each fault is put 300 times at a
random place into an hour of made-up messages about ten names. A recorder notices when it writes at least one mark. It is not told what was done.
"""
import random
import zlib

NAMES = ["Bitcoin", "Ether", "Solana", "Hyperliquid", "Zcash", "Thistlewick", "Marrowby", "Copperfen", "Lanternhill", "Quillstone"]
RECORDERS = ["writes all down", "+ numbers", "+ clocks, heartbeat", "+ sender, check sum"]
FAULTS = {"lost": "One is lost", "all": "From now on all are lost", "twice": "It comes twice", "order": "Two change places", "late": "The line falls behind",
          "changed": "It is changed on the way", "foreign": "It belongs to somebody else", "test": "It only pretends to be real"}
TIMES = 300
BEATS = [{"beat": 1, "arrives": s + 0.05} for s in range(1, 3601)]          # once a second the exchange says: I am here
dice = random.Random(21)


def check_sum(m):
    return zlib.crc32(repr([m[k] for k in ("sender", "name", "number", "sent", "price", "size")]).encode())


def by_arrival(messages):
    return sorted(messages, key=lambda m: m["arrives"])


def quiet_hour(n=3000):
    """An hour without a fault: each name counts its own messages, and the line keeps its order."""
    number = {name: dice.randrange(10**6, 10**9) for name in NAMES}
    sent = arrives = 0.0
    out = []
    for _ in range(n):
        sent += dice.expovariate(n / 3600)
        name = dice.choice(NAMES)
        number[name] += 1
        m = {"sender": "exchange", "name": name, "number": number[name], "sent": round(sent, 3), "price": round(dice.uniform(8, 60000), 2), "size": dice.randrange(1, 500)}
        m["sum"] = check_sum(m)
        arrives = max(arrives + 1e-6, sent + dice.uniform(0.01, 0.2))
        m["arrives"] = arrives
        out.append(m)
    return [m for m in out if m["arrives"] < 3599]


def with_fault(kind, hour):
    """(the messages with one fault in them, the heartbeats that still come)"""
    hour, beats = [dict(m) for m in hour], BEATS
    i = dice.randrange(300, len(hour) - 300)
    m, at = hour[i], hour[i]["arrives"]
    if kind == "lost":
        del hour[i]
    elif kind == "all":
        hour, beats = hour[:i], [b for b in BEATS if b["arrives"] < at]
    elif kind == "twice":
        hour.insert(i + 1, dict(m, arrives=at + 1e-7))
    elif kind == "order":
        after = next(x for x in hour[i + 1:] if x["name"] == m["name"])
        m["arrives"] = after["arrives"] + 1e-7
    elif kind == "changed":
        m["price"] = round(m["price"] * dice.choice([0.1, 0.5, 0.99, 1.01, 10]), 2)
    elif kind == "late":                       # nothing is lost and the order is right, but it all comes later than it should
        behind = dice.uniform(6, 60)
        hour = [x if x["arrives"] < at else dict(x, arrives=x["arrives"] + behind) for x in hour]
    elif kind == "foreign":                    # a perfectly good message about a name that is not ours
        x = dict(m, name="Marrowby Road", number=77001, arrives=at + 1e-7)
        hour.insert(i + 1, dict(x, sum=check_sum(x)))
    elif kind == "test":                       # from the exchange's test system, with the next number in line
        x = dict(m, number=m["number"] + 1, arrives=at + 1e-7, sender="test")
        hour.insert(i + 1, dict(x, sum=check_sum(x)))
    return by_arrival(hour), beats


def notices(hour, beats, level):
    """Does a recorder that looks at so much (0 to 3) write a mark?"""
    last, before = {}, 0.0
    for m in by_arrival(hour + beats) + [{"beat": 1, "arrives": 3600.9}] if level >= 2 else hour:
        if level >= 2:
            if m["arrives"] - before > 3:
                return True
            before = m["arrives"]
        if "beat" in m:
            continue
        if level >= 1:
            if m["name"] in last and m["number"] != last[m["name"]] + 1:
                return True
            last[m["name"]] = m["number"]
        if level >= 2 and m["arrives"] - m["sent"] > 2:
            return True
        if level >= 3 and (m["sender"] != "exchange" or m["name"] not in NAMES or check_sum(m) != m["sum"]):
            return True
    return False


def main():
    hours = [quiet_hour() for _ in range(6)]
    print("hours without a fault, and a mark all the same:", *[sum(notices(h, BEATS, level) for h in hours) for level in range(4)], "of 6")
    print(f"{'noticed, of ' + str(TIMES):<30}" + "".join(f"{r:>21}" for r in RECORDERS))
    always = [0] * 4
    for kind, name in FAULTS.items():
        found = []
        for level in range(4):
            times = TIMES if level else 6                 # the first one never looks: six times are enough to see it
            found.append(sum(notices(*with_fault(kind, hours[j % 6]), level) for j in range(times)) * (TIMES // times))
        always = [a + (n == TIMES) for a, n in zip(always, found)]
        print(f"{name:<30}" + "".join(f"{n:>21}" for n in found))
    print(f"{'kinds it always notices, of 8':<30}" + "".join(f"{n:>21}" for n in always))


if __name__ == "__main__":
    main()
