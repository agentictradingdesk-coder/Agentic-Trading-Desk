"""One batch of beer, made up: brews it in a second and says how many weeks it stays clear.

usage: python3 brew/batch.py brew/settings.toml --colder 2 --write batches/march.txt
why: the example of book chapter 6. The beer and its numbers are made up: 5 weeks, and 2 more for each degree that it is really colder.
"""
import argparse
import os
import tomllib


def main():
    p = argparse.ArgumentParser()
    p.add_argument("settings")
    p.add_argument("--colder", type=float, default=0.0)
    p.add_argument("--write", required=True)
    a = p.parse_args()
    with open(a.settings, "rb") as fh:
        wrong_by = tomllib.load(fh)["thermometer_shows_too_few"]
    really = max(a.colder - wrong_by, 0)
    said = f"The thermometer says {a.colder:g} degrees colder. The beer stays clear for {5 + 2 * really:g} weeks"
    os.makedirs(os.path.dirname(a.write), exist_ok=True)
    with open(a.write, "w", encoding="utf-8") as fh:
        fh.write(said + "\n")
    print(said)


if __name__ == "__main__":
    main()
