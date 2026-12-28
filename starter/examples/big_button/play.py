#!/usr/bin/env python3
"""A flower stall with six small programs, and somebody presses the big button. It is pressed for real: the programs run, and they are stopped.

usage: python3 starter/examples/big_button/play.py        about 20 seconds, in a new folder that is thrown away afterwards
The first time not everything stands still. The owner repairs the page, and presses again. What stops them is tools/big_button.py of the kit.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BUTTON = os.path.realpath(os.path.join(HERE, "..", "..", "kit", "tools", "big_button.py"))
FORGOTTEN = ('words = "stall.py newsletter"', 'words = ["stall.py newsletter", "stall.py waker"]')
RADIO = '\n[[still]]\nwhat = "the radio"\nwords = "stall.py radio"\nseconds = 4\nby_hand = "the plug"\n'


def button(lab, *words):
    print(f"\n$ python3 tools/big_button.py {' '.join(w if ' ' not in w else chr(34) + w + chr(34) for w in words)}", flush=True)
    return subprocess.run([sys.executable, os.path.join(lab, "tools", "big_button.py"), *words], cwd=lab, check=False).returncode


def main():
    lab = os.path.join(os.path.realpath(tempfile.mkdtemp(prefix="flower_stall_")), "stall")
    shutil.copytree(os.path.join(HERE, "house"), os.path.join(lab, "house"))
    for d in ("ops", "tools", "docs"):
        os.makedirs(os.path.join(lab, d))
    shutil.copy(BUTTON, os.path.join(lab, "tools", "big_button.py"))
    page = os.path.join(lab, "docs", "BUTTON.toml")
    shutil.copy(os.path.join(HERE, "BUTTON.toml"), page)
    running = [subprocess.Popen([sys.executable, "house/stall.py", who], cwd=lab) for who in ("orders", "haggler", "waker", "thermometer", "radio")]
    try:
        time.sleep(1)
        button(lab, "press", "the grower's prices look wrong")
        with open(os.path.join(lab, "ops", "haggler.txt"), encoding="utf-8") as fh:
            said = [line.split(" ", 1)[1] for line in fh.read().splitlines()]
        after = len(said) - said.index("Stopped.") - 1
        print(f'\nWhat the agent wrote down when it was told to stop: "Stopped." After that it wrote {after} more lines. Then it was ended by force.')
        print("\nThe owner repairs the page: the one that wakes the newsletter belongs on it, and so does the radio. Then once more:")
        with open(page, encoding="utf-8") as fh:
            text = fh.read()
        with open(page, "w", encoding="utf-8") as fh:
            fh.write(text.replace(*FORGOTTEN) + RADIO)
        return button(lab, "press", "the same button, and a better page")
    finally:
        for p in running:
            p.kill()
            p.wait()
        shutil.rmtree(os.path.dirname(lab))


if __name__ == "__main__":
    sys.exit(main())
