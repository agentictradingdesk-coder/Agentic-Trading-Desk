#!/usr/bin/env python3
"""A thousand nights, and in every one of them the power goes out. How do you bake so that no broken piece is ever sold?

needs: nothing
takes: 50 s
came out: "there is a file, so it is done" sells a broken piece in 1,000 of 1,000 nights. Starting everything again is safe and bakes 31,096 finished pieces a second time. The cooling rack is safe and bakes none twice
A small night shift really writes files: 60 pieces a night, each of 40 to 200 kilobytes, written block by block. After a random number of blocks the program is stopped dead,
and what has been written stays. In the morning a second program finishes the night. It has one of four habits:
  is there a file?          it writes straight to the final name; what has a file counts as done
  everything again          the same, but in the morning all 60 are baked again
  cooling rack              it writes under another name and gives the piece its real name at the very end; what has its real name is done
  rack and list             the same, and a list with the fingerprint of every piece; the day counts only when the list is complete
"""
import hashlib
import os
import random
import shutil
import tempfile

HABITS = ("is there a file?", "everything again", "cooling rack", "rack and list")
NIGHTS, PIECES = 1000, 60
dice = random.Random(26)
SIZES = [dice.randint(10, 50) for _ in range(PIECES)]          # blocks of 4 kilobytes


class PowerCut(Exception):
    pass


def block(night, piece, i):
    return hashlib.sha256(f"{night}-{piece}-{i}".encode()).digest() * 128


def bake(folder, night, piece, rack, blocks_left=None):
    """Write one piece. blocks_left: [how many blocks until the light goes out]"""
    name = os.path.join(folder, str(piece))
    at = name + ".rack" if rack else name
    with open(at, "wb") as fh:
        for i in range(SIZES[piece]):
            if blocks_left is not None:
                if blocks_left[0] <= 0:
                    raise PowerCut
                blocks_left[0] -= 1
            fh.write(block(night, piece, i))
    if rack:
        os.replace(at, name)


def is_right(folder, night, piece):
    with open(os.path.join(folder, str(piece)), "rb") as fh:
        return fh.read() == b"".join(block(night, piece, i) for i in range(SIZES[piece]))


def one_night(root, night, habit):
    """(broken pieces that were sold, finished pieces that were baked again, was a half piece left on the rack?)"""
    folder = os.path.join(root, f"{HABITS.index(habit)}_{night}")
    os.mkdir(folder)
    rack = "rack" in habit
    left = [dice.randrange(sum(SIZES))]
    try:
        for piece in range(PIECES):
            bake(folder, night, piece, rack, left)
    except PowerCut:
        pass                                   # the rest of the night happens in the dark
    half = any(f.endswith(".rack") for f in os.listdir(folder))
    again = 0
    for piece in range(PIECES):
        there = os.path.exists(os.path.join(folder, str(piece)))
        if habit == "everything again" or not there:
            again += there
            bake(folder, night, piece, rack)
    broken = sum(not is_right(folder, night, piece) for piece in range(PIECES))
    shutil.rmtree(folder)
    return broken, again, half


def main():
    root = tempfile.mkdtemp(dir="/dev/shm" if os.path.isdir("/dev/shm") else None)
    try:
        print(f"{NIGHTS:,} nights      nights with a broken piece sold   finished pieces baked again   nights with a half piece left on the rack")
        for habit in HABITS:
            nights = [one_night(root, n, habit) for n in range(NIGHTS)]
            print(f"{habit:<18}{sum(b > 0 for b, _, _ in nights):>31,}{sum(a for _, a, _ in nights):>30,}{sum(h for _, _, h in nights):>43,}")
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
