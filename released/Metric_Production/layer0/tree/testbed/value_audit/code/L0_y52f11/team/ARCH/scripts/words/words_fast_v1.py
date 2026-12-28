#!/usr/bin/env python3
"""words_fast_v1.py (ARCH, 12 Oct 2026, PAPER F258): THE THREE EXACT SHORTCUTS OF bed_words_arch_v9 (e170f08f1a259cfa; job 11335: the
layer 0.5 WORDS' rows the same, its builder 95.6 -> 69.1 s alone) for any process that runs the WORDS edition prod_WORDS_v12's core (the
day build's WORDS, drive_l0b_WORDS_v26_arch: its four processes): install(W) with W the edition module (prod_WORDS_v18): on the module of
W.machine (prod_WORDS_v12), (1) utc_day kept by UTC day index and its RD.day_start_us kept by D, (2) Feed.value_at: a closed fade's value
kept by its fid, (3) Feed.mean: the Fraction sum over the least common denominator. The functions are v9's own text (taken by ast).
  import words_fast_v1 as WF; WF.install(W)"""
import os, sys

DAYMEMO = {'on': False, 'ud': [0, 0], 'ds': [0, 0]}


DAY_US = 86400 * 1000000


def memo_days(mod):
    """V7 (3): mod.utc_day kept by UTC day index, mod.RD.day_start_us kept by D; each first answer the original's; installed once"""
    if getattr(mod, '_ARCH_DAY_MEMO', None) is not None:
        return
    o_ud, kud = mod.utc_day, {}

    def utc_day(us):
        if type(us) is int and us >= 0:
            DAYMEMO['ud'][0] += 1; k = us // DAY_US; v = kud.get(k)
            if v is None:
                v = kud[k] = o_ud(us)
            return v
        return o_ud(us)
    rd = getattr(mod, 'RD', None); o_ds = getattr(rd, 'day_start_us', None) if rd is not None else None; kds = {}

    def day_start_us(D):
        if type(D) is str:
            DAYMEMO['ds'][0] += 1; v = kds.get(D)
            if v is None:
                v = kds[D] = o_ds(D)
            return v
        return o_ds(D)
    mod._ARCH_DAY_MEMO = (o_ud, rd, o_ds, kud, kds); mod.utc_day = utc_day
    if o_ds is not None:
        rd.day_start_us = day_start_us


FAST = {'on': False, 'closed': [0, 0], 'mean': [0, 0]}


def sum_exact(vals):
    """V9 (4b): sum(vals), the same value and type: over the least common denominator when every value is a Fraction"""
    import math
    from fractions import Fraction
    if vals and all(type(v) is Fraction for v in vals):
        L = math.lcm(*[v.denominator for v in vals])
        return Fraction(sum(v.numerator * (L // v.denominator) for v in vals), L)
    return sum(vals)


def install_fast(mod):
    """V9 (4): the two shortcuts in mod.Feed; once"""
    Feed = getattr(mod, 'Feed', None)
    if Feed is None or getattr(Feed, '_ARCH_FAST', None) is not None:
        return
    o_va, o_mean, BOOK_US, MIN, kept = Feed.value_at, Feed.mean, mod.BOOK_US, mod.MIN, {}

    def value_at(self, g, t, R):
        if g['t'] + BOOK_US <= t:                                                          # the edition's closed branch, its value kept
            r = self.path(g)
            if r[2] is None:
                return self.left(R, r[3], r[5], r[4])
            R.saw(g['t'] + 240 * MIN, r[6])
            FAST['closed'][0] += 1; k = g['fid']; v = kept.get(k)
            if v is None:
                P = r[2]; v = kept[k] = P.v(P.closes[240])
            else:
                FAST['closed'][1] += 1
            return v
        return o_va(self, g, t, R)

    def mean(self, res, R):
        n, gs, t = res
        vals = self.valued(gs, t, R)
        FAST['mean'][0] += 1
        return sum_exact(vals) / len(vals)
    Feed._ARCH_FAST = (o_va, o_mean, kept); Feed.value_at = value_at; Feed.mean = mean


def install(W):
    """the three shortcuts on the module of W.machine; once; that module"""
    mod = sys.modules.get(W.machine.__module__)
    if mod is None or not hasattr(mod, 'utc_day') or not hasattr(mod, 'Feed'):
        raise SystemExit('STOP WORDS FAST: the module of %s.machine has no utc_day() or Feed (words_fast_v1)' % W.__name__)
    DAYMEMO['on'] = True; FAST['on'] = True
    memo_days(mod); install_fast(mod)
    return mod
