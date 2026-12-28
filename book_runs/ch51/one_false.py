#!/usr/bin/env python3
"""Every sentence of a report is right in 98.5 of 100 cases. How often is the whole report right?

needs: nothing
takes: 1 s
with other numbers: python3 book_runs/ch51/one_false.py <how many of 100 sentences are right> <sentences in the report>
came out: a report of 54 sentences has no mistake in 44 of 100 cases, one of 100 sentences in 22
"""

import sys


def main(right=98.5, lengths=(10, 30, 54, 100)):
    for sentences in lengths:
        print(f"{sentences:3} sentences: {100 * (right / 100)**sentences:.0f} of 100 reports without a mistake")


if __name__ == "__main__":
    main(*((float(sys.argv[1]), [int(n) for n in sys.argv[2:]]) if len(sys.argv) > 2 else ()))
