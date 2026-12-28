#!/usr/bin/env python3
"""The one way a model talks to the walk: fit once on the training file, then forecast one hour at a time.

usage, in a model program:
    import sys; sys.path.insert(0, "tools"); import model_io
    def fit(train_rows): ...                 # train_rows: a list of dicts (the columns of train.csv, strings)
        return state
    def forecast(state, row): ...            # row: one case's dict (no outcome); returns a number
        return 0.5
    model_io.serve(fit, forecast)
why: book chapter 37 (review round 3, finding 1)
The walk (tools/walk_forward.py) starts the model with --train <file> --serve. The model reads the training file once,
then the walk sends the month's cases one hour at a time (one JSON list of rows per line on standard input) and waits for
the answer (one JSON list of numbers, in the same order, on one line) before it sends the next hour. A forecast can
therefore use its own hour's cases and the training file, never a later hour: the future is not there to read.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import argparse
import csv
import json
import sys


def plain(v):
    """A number from numpy or similar as a plain Python value; anything else unchanged (the walk refuses what is not a number)."""
    return v.item() if hasattr(v, "item") and not isinstance(v, (bool, int, float)) else v


def serve(fit, forecast):
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--serve", action="store_true", required=True)
    a = ap.parse_args()
    with open(a.train, newline="") as fh:
        state = fit(list(csv.DictReader(fh)))
    for line in sys.stdin:
        rows = json.loads(line)
        out = [plain(forecast(state, r)) for r in rows]      # sent as it is: the walk, not this helper, judges it
        sys.stdout.write(json.dumps(out) + "\n")
        sys.stdout.flush()
