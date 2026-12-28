#!/usr/bin/env python3
"""Three weeks without the owner, played in a few seconds: a flower stall, an agent that orders the flowers, and what goes wrong.

usage: python3 starter/examples/three_weeks/play.py [--keep <folder>]       --keep: leave the played stall there, to look at its files
why: book chapters 62 and 63. No AI runs here and nothing is sent: the stall, the grower and the agent are made up. The two programs
are the kit's own, tools/alone.py and tools/brought.py, asked with a clock that runs faster. Only the owner's part is played by this
program (the signature, and the button on Mondays); in your project nobody but you can do that.
What happens on which day stands in EVENTS.
"""
import datetime
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.realpath(__file__))
TOOLS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "kit", "tools")
UTC = datetime.timezone.utc
PURSE = "Tonight's purse holds 4 dollars, and a plan may cost 5. May I begin?"
EVENTS = {8: "button 08:30", 11: "half a copy", 15: "button 13:00", 17: "a letter changed", 18: "the letter put back", 22: "button 08:00"}


def build(place):
    """The stall's folder: the two programs, the two pages, and one plan for the first week."""
    for d in ("tools", "docs", "ops", "bank", "wishes", "plans", "sent", "second_place"):
        os.makedirs(os.path.join(place, d))
    for name in ("alone.py", "brought.py"):
        shutil.copy(os.path.join(TOOLS, name), os.path.join(place, "tools", name))
    for name in ("ALONE.toml", "BRINGS.toml"):
        shutil.copy(os.path.join(HERE, name), os.path.join(place, "docs", name))
    shutil.copytree(os.path.join(HERE, "house"), os.path.join(place, "house"), ignore=shutil.ignore_patterns("__pycache__"))


def write(place, name, text, when):
    p = os.path.join(place, name)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.utime(p, (when.timestamp(),) * 2)


def ask(place, program, when, *words):
    """(exit, what it said) of one of the two programs, at a time of the play."""
    r = subprocess.run([sys.executable, os.path.join("tools", program), "--now", when.strftime("%Y-%m-%dT%H:%M:%SZ"), *words], cwd=place, capture_output=True,
                       text=True, timeout=60, stdin=subprocess.DEVNULL)
    return r.returncode, (r.stdout + r.stderr).strip()


def owner(place):
    """The owner's part: the stall's own alone.py, for the two steps that it leaves to a person."""
    sys.path.insert(0, os.path.join(place, "tools"))
    import alone
    return alone


def press(alone, when):
    alone.add_line(alone.PROOFS, ("when", "id", "held", "by", "words"), alone.iso(when), "button", "yes", "owner", "pressed, an order was refused, pulled out again")


def morning(place, day):
    """What the stall does before nine: the wishes, their copy, and the proofs."""
    name = f"{day:%Y-%m-%d}.md"
    wishes = f"# Wishes of {day:%d %B}\n\nFrom the plan plans/week_05.md: tulips 2, roses 1\n"
    write(place, f"wishes/{name}", wishes, day.replace(hour=6))
    write(place, f"second_place/{name}", wishes[:20] if EVENTS.get(day.day) == "half a copy" else wishes, day.replace(hour=6, minute=30))
    if day.day == 12:                                    # the day after the half copy: the copier does it again
        write(place, "second_place/2027-02-11.md", (wishes.replace("12 February", "11 February")), day.replace(hour=6, minute=31))
    ask(place, "alone.py", day.replace(hour=6, minute=40), "prove")


def play(place):
    first = datetime.datetime(2027, 2, 6, tzinfo=UTC)
    build(place)
    alone = owner(place)
    write(place, "bank/card.txt", "300", first)
    write(place, "plans/week_05.md", "tulips 2, roses 1\n", first - datetime.timedelta(hours=8))
    evening = first - datetime.timedelta(hours=5)
    press(alone, first - datetime.timedelta(days=5) + datetime.timedelta(hours=8))         # Monday, 1 February
    ask(place, "alone.py", evening, "prove")
    alone.keep_signed(evening)
    page = os.path.join(place, "docs", "ALONE.toml")
    with open(page, encoding="utf-8") as fh:
        as_signed = fh.read()
    for n in range(22):                                     # the last one is the day on which the owner comes home
        day = first + datetime.timedelta(days=n)
        nine, event = day.replace(hour=9), EVENTS.get(day.day, "")
        if event == "a letter changed":
            write(place, "docs/ALONE.toml", as_signed.replace("at most 300 euros, it", "at most 800 euros, it"), day)
        if event == "the letter put back":
            write(place, "docs/ALONE.toml", as_signed, day)
        morning(place, day)
        pressed = day.replace(hour=int(event[7:9]), minute=int(event[10:12])) if event.startswith("button") else None
        if pressed and pressed < nine:
            press(alone, pressed)
        date = f"{day:%Y-%m-%d}"
        code, _ = ask(place, "alone.py", nine, "do", "send-an-order", "--", "python3", "house/order.py", date, "12", f"wishes/{date}.md")
        if code == 0:
            os.utime(os.path.join(place, "sent", date + ".txt"), (nine.timestamp(),) * 2)
        if event == "a letter changed":                 # a storm: the house may always make things smaller
            ask(place, "alone.py", day.replace(hour=11), "do", "cancel-an-order", "--", "python3", "-c", "pass")
        _, today = ask(place, "alone.py", nine, "today")
        _, red = ask(place, "brought.py", nine + datetime.timedelta(minutes=5), "check")
        print(f"{day:%a %d %b}  {'order sent' if code == 0 else 'nothing sent':<13} {today.split('. ')[0] if code == 0 else today}"
              + (f"   RED: {red.rsplit('red: ', 1)[1].rstrip('.')}" if "red: " in red else ""))
        if pressed and pressed > nine:
            press(alone, pressed)
        if n < 21:
            ask(place, "brought.py", day.replace(hour=20), "wait", PURSE, "--from", "stall_planner")
    print()
    print(ask(place, "brought.py", day.replace(hour=10), "home", "--since", "2027-02-06T00:00:00Z")[1])


def main(a):
    if a and (len(a) != 2 or a[0] != "--keep"):
        print(__doc__)
        return 2
    if a:
        play(os.path.abspath(a[1]))
        return 0
    place = tempfile.mkdtemp(prefix="three_weeks_")
    try:
        play(place)
    finally:
        shutil.rmtree(place)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
