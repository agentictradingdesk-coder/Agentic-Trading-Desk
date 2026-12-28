#!/usr/bin/env python3
"""The night's work with the light going out again and again.

usage: python3 starter/examples/egg_farm/power_cuts.py [<how many cuts>]
       python3 starter/examples/egg_farm/power_cuts.py [<how many cuts>] straight     the same without the rack: written straight onto the shelf

A small project in a folder of its own, removed at the end: 4 days, 6 pieces a day, each written slowly, block by block. The program
tools/night.py is stopped dead at a random moment, together with whatever it has started, as in a power cut. After every cut this
program goes along the shelf and compares each piece with the one that should be there. At the end the work is finished in peace.
why: book chapter 33, "A thousand power cuts". exit 1 when a raw piece was ever on the shelf or got a stamp, or the work was not finished at the end.
"""
import contextlib
import hashlib
import os
import random
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.realpath(__file__))
NIGHT = os.path.join(HERE, "..", "..", "kit", "tools", "night.py")
NOW = "2027-03-05T01:00:00Z"
PIECES, BLOCKS = 6, 20
BAKE = '''import hashlib, sys, time
day, name, out = sys.argv[1:4]
with open(out, "wb") as fh:
    for n in range(%d):
        fh.write(hashlib.sha256(f"{day} {name} {n}".encode()).digest() * 128)
        fh.flush()
        time.sleep(0.001)
''' % BLOCKS


def right(day, name):
    return b"".join(hashlib.sha256(f"{day} {name} {n}".encode()).digest() * 128 for n in range(BLOCKS))


def straight_onto_the_shelf(text):
    """The way everybody writes it at first: the program writes to the place where the file is read, and what is there counts as done."""
    for old, new in (('"out": out, "file"', '"out": place(p, day), "file"'),
                     ('    how, why = run([fill(str(x), values) for x in p["command"]], log, p["minutes"])\n',
                      '    os.makedirs(os.path.dirname(place(p, day)), exist_ok=True)\n    if os.path.exists(place(p, day)):\n        how, why = "made", ""\n    else:\n        how, why = run([fill(str(x), values) for x in p["command"]], log, p["minutes"])\n    shutil.copy2(place(p, day), out)\n')):
        if text.count(old) != 1:
            sys.exit("tools/night.py has changed, so this run cannot take the rack out of it")
        text = text.replace(old, new)
    return text


def project(straight):
    d = tempfile.mkdtemp(prefix="power_cuts_")
    for sub in ("tools", "docs"):
        os.makedirs(os.path.join(d, sub))
    with open(os.path.realpath(NIGHT), encoding="utf-8") as fh:
        program = fh.read()
    page = 'from = "2027-03-01"\ntry_again_after = 0\n'
    for n in range(PIECES):
        page += f'\n[[piece]]\nname = "loaf_{n}"\ncommand = ["{{python}}", "bake.py", "{{day}}", "loaf_{n}", "{{out}}"]\ngives = "shelf/{{day}}/loaf_{n}"\n'
        page += f'needs = ["loaf_{n - 1}"]\n' if n % 3 else ""
    for name, text in (("docs/NIGHT.toml", page), ("bake.py", BAKE), ("tools/night.py", straight_onto_the_shelf(program) if straight else program)):
        with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
            fh.write(text)
    return d


def shelf(d):
    """{(day, piece): is it whole and right?}, hidden names left out: nobody reads them."""
    out = {}
    for r, _, fs in os.walk(os.path.join(d, "shelf")):
        for f in fs:
            if not f.startswith("."):
                with open(os.path.join(r, f), "rb") as fh:
                    out[(os.path.basename(r), f)] = fh.read() == right(os.path.basename(r), f)
    return out


def stamps(d):
    folder = os.path.join(d, "ops", "night", "stamps")
    return os.listdir(folder) if os.path.isdir(folder) else []


def started_by(pid):
    """Every program that this one has started and that still runs. Asked of the system: a program that began a moment ago has left no note yet."""
    r = subprocess.run(["ps", "-A", "-o", "pid=", "-o", "ppid="], capture_output=True, text=True, check=True)
    return [int(child) for child, parent in (x.split() for x in r.stdout.splitlines()) if int(parent) == pid]


def kill(tick):
    """The light goes out: the program first stands still, then it and what it has started are gone."""
    os.kill(tick.pid, signal.SIGSTOP)
    for child in started_by(tick.pid):
        for stop in (os.killpg, os.kill):          # its whole group; and the program alone, when it began so lately that it has no group yet
            with contextlib.suppress(OSError):     # it has ended by itself
                stop(child, signal.SIGKILL)
    tick.kill()
    tick.wait()


def go_on(d):
    """A piece that was cut off five times pulls the cord: is it what stops the computer? Here it was the light, so the line goes on."""
    tries = os.path.join(d, "ops", "night", "tries")
    for day in sorted(os.listdir(tries)) if os.path.isdir(tries) else []:
        if any(x.endswith(".cord") for x in os.listdir(os.path.join(tries, day))):
            subprocess.run([sys.executable, "tools/night.py", "go", day, "it was the light", "--by", "test", "--now", NOW], cwd=d, check=True, stdout=subprocess.DEVNULL)


def main(cuts, straight):
    luck, d = random.Random(32), project(straight)
    raw_on_the_rack = raw_on_the_shelf = stamped = raw_and_stamped = 0
    command = [sys.executable, "tools/night.py", "tick", "--now", NOW]
    try:
        for _ in range(cuts):
            tick = subprocess.Popen(command, cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(luck.uniform(0.08, 0.5))
            if tick.poll() is None:
                kill(tick)
            rack = os.path.join(d, "ops", "night", "rack")
            raw_on_the_rack += bool(os.path.isdir(rack) and os.listdir(rack))
            now = shelf(d)
            raw_on_the_shelf += not all(now.values())
            if len(now) == 4 * PIECES and len(stamps(d)) == 4:      # everything is made: the next cuts need new work
                stamped, raw_and_stamped = stamped + len(now), raw_and_stamped + list(now.values()).count(False)
                shutil.rmtree(os.path.join(d, "shelf"))
                shutil.rmtree(os.path.join(d, "ops"))
            go_on(d)
        subprocess.run(command, cwd=d, check=True, stdout=subprocess.DEVNULL)
        end = shelf(d)
        page = subprocess.run([sys.executable, "tools/night.py", "--now", NOW], cwd=d, capture_output=True, text=True).stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)
    done = len(end) == 4 * PIECES and "Every day is finished" in page
    stamped, raw_and_stamped = stamped + len(end), raw_and_stamped + list(end.values()).count(False)
    print(f"{cuts} power cuts. After {raw_on_the_rack} of them a raw piece lay on the rack, and after {raw_on_the_shelf} of them one on the shelf")
    print(f"{stamped} pieces were finished and stamped, and {raw_and_stamped} of them are raw" if done else f"The work was not finished at the end. {page}")
    return 0 if done and not raw_on_the_shelf and not raw_and_stamped else 1


if __name__ == "__main__":
    words = [a for a in sys.argv[1:] if a != "straight"]
    if len(words) > 1 or not all(w.isdigit() for w in words):
        sys.exit(__doc__)
    sys.exit(main(int(words[0]) if words else 40, "straight" in sys.argv))
