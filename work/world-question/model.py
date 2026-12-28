#!/usr/bin/env python3
"""The forecast of world-question: each sharp drop's chance of coming back.

usage: python3 work/world-question/model.py --kind plain|main|pairs [--penalty P] --train <csv> --predict <csv> --out <csv>
The files come from tools/walk_forward.py: train.csv (subject, when, month, readings..., outcome) and predict.csv (the
same without outcome). Writes subject, when, forecast for every row of predict.csv.
  plain  the share of train drops that came back (idea I1 of PLAN.md)
  main   logistic on the six readings and the coin, L2 penalty on every weight but the intercept (idea I2)
  pairs  main plus every pair of readings (idea I3)
  cell   logistic on one cell given by --cell name:value (repeat for each reading), L2 penalty (idea I4)
Fitted by Newton steps on the penalised log-likelihood; pure Python, no package needed.
Added after the study (24 Dec 2026): --serve, so that today's walk can call this same model. The walk of 2 December gave a
model a whole month in one file; today's sends one hour and waits for the answer (tools/model_io.py), so a model cannot
look ahead. Nothing that decides a forecast changed. Seven of the eight months come out the same, digit for digit; in March
2026 today's walk no longer learns from one drop whose outcome was only known on 1 March, so the skill of run_004 is 1.7460
percent and not 1.7476 (docs/TRY_IT.md).
"""
import argparse
import csv
import itertools
import math
import os
import sys

READINGS = ["volume_high", "funding_positive", "weekend", "us_session", "after_news", "book_thin"]


def read(path, want_outcome):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    cols = ["subject", "when"] + READINGS + (["outcome"] if want_outcome else [])
    if rows:
        missing = [c for c in cols if c not in rows[0]]
        if missing:
            raise SystemExit(f"{path} lacks the columns {missing}")
    return [{c: r[c] for c in cols} for r in rows]


def in_cell(row, cell):
    return all(row[n] == v for n, v in cell)


def features(row, kind, coins, cell=()):
    if kind == "cell":
        return [1.0, 1.0 if in_cell(row, cell) else 0.0]
    x = [1.0 if row[n] == "yes" else 0.0 for n in READINGS]
    out = list(x)
    if kind == "pairs":
        out += [a * b for a, b in itertools.combinations(x, 2)]
    out += [1.0 if row["subject"] == c else 0.0 for c in coins]
    return [1.0] + out          # the intercept first


def solve(a, b):
    """x with a x = b, Gaussian elimination with partial pivoting (a is small and positive definite)."""
    n = len(b)
    m = [list(a[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        if abs(m[col][col]) < 1e-12:
            raise ValueError("singular system")
        for r in range(col + 1, n):
            f = m[r][col] / m[col][col]
            for c in range(col, n + 1):
                m[r][c] -= f * m[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (m[r][n] - sum(m[r][c] * x[c] for c in range(r + 1, n))) / m[r][r]
    return x


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def fit(xs, ys, penalty, steps=25):
    k = len(xs[0])
    base = min(max(sum(ys) / len(ys), 1e-3), 1 - 1e-3)
    w = [math.log(base / (1 - base))] + [0.0] * (k - 1)
    for _ in range(steps):
        grad = [0.0] * k
        hess = [[0.0] * k for _ in range(k)]
        for x, y in zip(xs, ys):
            p = sigmoid(sum(wi * xi for wi, xi in zip(w, x)))
            g, h = y - p, p * (1 - p)
            for i in range(k):
                if x[i]:
                    grad[i] += g * x[i]
                    for j in range(k):
                        if x[j]:
                            hess[i][j] += h * x[i] * x[j]
        for i in range(1, k):       # the intercept is not penalised
            grad[i] -= penalty * w[i]
            hess[i][i] += penalty
        hess[0][0] += 1e-9
        step = solve(hess, grad)
        w = [wi + si for wi, si in zip(w, step)]
        if max(abs(s) for s in step) < 1e-8:
            break
    return w


def serve(a, cell, argv):
    """One hour's rows in, their chances out, through the lab's own helper."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
    import model_io
    columns = ["subject", "when"] + READINGS

    def learn(train):
        ys = [float(r["outcome"]) for r in train]
        if a.kind == "plain":
            return [], [sum(ys) / len(ys)]
        coins = sorted({r["subject"] for r in train})
        return coins, fit([features(r, a.kind, coins, cell) for r in train], ys, a.penalty)

    def chance(state, row):
        coins, w = state
        if a.kind == "plain":
            return round(w[0], 6)
        x = features({c: row[c] for c in columns}, a.kind, coins, cell)
        return round(sigmoid(sum(wi * xi for wi, xi in zip(w, x))), 6)
    sys.argv[1:] = argv
    model_io.serve(learn, chance)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["plain", "main", "pairs", "cell"], required=True)
    ap.add_argument("--penalty", type=float, default=1.0)
    ap.add_argument("--cell", action="append", default=[], help="kind cell: a reading written name:value, repeatable")
    ap.add_argument("--train", required=True)
    ap.add_argument("--predict")
    ap.add_argument("--out")
    ap.add_argument("--serve", action="store_true")
    a = ap.parse_args()
    if a.serve:
        cell = tuple(tuple(c.split(":", 1)) for c in a.cell)
        if a.kind == "cell" and (not cell or any(len(c) != 2 or c[0] not in READINGS for c in cell)):
            raise SystemExit("kind cell needs --cell name:value, name one of " + ", ".join(READINGS))
        return serve(a, cell, ["--train", a.train, "--serve"])
    if not (a.predict and a.out):
        ap.error("--predict and --out, or --serve")
    train = read(a.train, True)
    pred = read(a.predict, False)
    ys = [float(r["outcome"]) for r in train]
    if a.kind == "plain":
        base = sum(ys) / len(ys)
        chances = [base] * len(pred)
    else:
        cell = tuple(tuple(c.split(":", 1)) for c in a.cell)
        if a.kind == "cell" and (not cell or any(len(c) != 2 or c[0] not in READINGS for c in cell)):
            raise SystemExit("kind cell needs --cell name:value, name one of " + ", ".join(READINGS))
        coins = sorted({r["subject"] for r in train})
        w = fit([features(r, a.kind, coins, cell) for r in train], ys, a.penalty)
        chances = [sigmoid(sum(wi * xi for wi, xi in zip(w, features(r, a.kind, coins, cell)))) for r in pred]
    with open(a.out, "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["subject", "when", "forecast"])
        for r, p in zip(pred, chances):
            wr.writerow([r["subject"], r["when"], f"{p:.6f}"])


if __name__ == "__main__":
    main()
