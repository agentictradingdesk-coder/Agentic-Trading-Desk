#!/usr/bin/env python3
"""fifths_rule_v2.py (CLK for the JUDGE, 7 Oct 2026 07:0xZ, DRAFT; FOR CLK 06:46:57Z (1), FIFTHS card edition 9: the A2 ruling, each sign its
own fifths; work_JUDGE/review/FIFTHS_SENSE_REPORT_20260720_V2.md part 1). PAPER F258. = fifths_rule_v1.py 95536b8324441efc (every function kept, the
same answers for the same calls: LEVELS edition 13 imports v2 for v1 and gets the same rows) + EACH SIGN ITS OWN FIFTHS (rule 12c):
  cuts_signed(neg, pos, min_count, n_none=0)
                          (pooled, minus, plus): pooled = cuts() of all the sizes (neg and pos together, as v1); minus = cuts() of the
                          sizes of the values below 0 alone, plus = of the values above 0 alone; a side with fewer sizes than
                          min_count (the floor, rule 11), or one size only, uses the pooled cuts: its entry is (pooled, FALLBACK)
  grade_signed(v, cs, none)
                          rule 16 with the side's own cuts: v below 0 against minus, above 0 against plus, 0 (a size, not the none
                          value) against the pooled cuts; the minus kept; (grade or None, reason or None)
In words: a negative value is big or small among the negative values of the base, a positive one among the positive ones; a side too
small for its own scale is read on the one scale of |v|. EDITION 1, as written:
fifths_rule_v1.py (the JUDGE lane FIF, 6 Oct 2026 16:3xZ; draft 2: an empty grade has no cut). PAPER F258. THE FIFTHS RULE, WRITTEN
ONCE (registers/CARD_FIFTHS_V8.md part 3: rules 9, 10, 11, 12, 12b, 16, 19, 20, 21 and 22), from the owner's words of 6 Oct 2026 (13:2xZ to
13:3xZ: 'They are not fifths. They are fourths + 0 which makes no sense because then each bucket is a 25% not a 20%'; 11:3xZ: 'the fifths
should always be correct ... fifths that are continuous, or fifths that have mostly zeroes like liquidations where we would just measure how
big the liquidation is. We should classify each type of fifth') and the JUDGE's scope of 13:07:39Z (hb/JUDGE.txt 'FOR FIF:'). Every caller
that grades a value against a base of past values calls these functions and holds no copy of them: FIFTHS (its base: a metric's 14 days
before D, per coin and MARKET) and LEVELS (its bases: its past fires; its positions against past trades: the bases are its settings).
THE RULE (one for every type). The sizes are the magnitudes |v| of the base's values that are not the none value, sorted. A run is the
sizes equal to one number: it starts after b smaller sizes and holds e of them. Its grade is where the middle of its share falls:
ceil(5 (b + e/2) / n), from 1 to 5 (rule 12b). Every size of a run has the run's grade: a value is never split between two grades. Cut k
(k = 1 to 4) is the biggest size whose grade is k, or None (EMPTY_GRADE) when no size has grade k. A value v is graded by rule 16: 0 when it
is the none value; else, s = |v|, k for the first cut k that is a number and that s is at most, 5 when s is above every cut; the minus
kept when v is below 0. In words: the grade of the smallest size of the base at or above s, and 5 above every size. With n distinct sizes
each grade holds n/5 sizes, plus or minus one: the plain fifths.
  is_none(v, none)        v is the setting's none value: the label 'none', written as grade 0, never a bucket (rule 9)
  cuts(sizes, min_count, n_none=0, signs=1)
                          (c1, c2, c3, c4), each a number or None (EMPTY_GRADE), or the reason there are none: FEW_VALUES (fewer
                          sizes than min_count: rule 11), ONE_VALUE (no none value, one size, one sign: rule 12)
  grade(v, c, none)       (grade or None, reason or None) (rule 16)
  empty(c)                the grades 1 to 4 whose cut is None ([] when every one of them holds a size)
  counts(sizes)           the count of the base's sizes in each grade, (g1, g2, g3, g4, g5) (rule 19)
  runs(sizes)             (distinct sizes, the count of the commonest size) (rule 19)
  type_of(sizes, n_none, n_neg, n_same)
                          (type, signed), the first that holds (rule 20): NO_VALUES (no number), NEVER_CHANGES (only the none value,
                          or no none value and one size of one sign), FEW_DISTINCT (a grade holds no size; the owner's 'few values'),
                          MOSTLY_ZERO (the none value in at least half of the valued rows), CONTINUOUS; signed 'yes' when a value of
                          the base is below 0 (rule 21)
sizes: a sorted sequence (a numpy array of floats, or a list of int, Decimal or Fraction); a float is read as its shortest decimal form
(repr), the others as they are; a cut is returned as an int when whole, else a Decimal without exponent. No clock, no randomness, no
file: the same base gives the same cuts and grades."""
from decimal import Decimal
from fractions import Fraction
import numpy as np

PARTS = 5                                                                                    # M:r12b_five_grades
KS = (1, 2, 3, 4)                                                                            # M:r12b_four_cuts
MOSTLY_ZERO = Fraction(1, 2)                                                                 # M:r20d_mostly_zero_half (choice 3)
EMPTY = 'EMPTY_GRADE'
TYPES = ('NEVER_CHANGES', 'FEW_DISTINCT', 'MOSTLY_ZERO', 'CONTINUOUS')


def num(x):
    """an exact number as a plain number: int when whole, else a Decimal without exponent; a float by its shortest decimal form"""
    if isinstance(x, Fraction):
        d = Decimal(x.numerator) / Decimal(x.denominator)
    elif isinstance(x, float):
        d = Decimal(repr(float(x)))                                                          # M:r10_shortest_decimal
    else:
        d = Decimal(x)
    return int(d) if d == d.to_integral_value() else d.normalize()


def is_none(v, none):
    """v is the setting's none value: the label 'none' (rule 9)"""
    return none is not None and v == none                                                    # M:r9_the_none_label


def _runs(sizes):
    """the runs of a sorted sequence: (starts, lengths), numpy int64"""
    a = np.asarray(sizes); n = len(a)
    if n == 0:
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    st = np.concatenate(([0], np.flatnonzero(a[1:] != a[:-1]) + 1)).astype(np.int64)
    return st, np.diff(np.concatenate((st, [n]))).astype(np.int64)


def _grades(st, ln, n):
    """rule 12b: each run's grade ceil(5 (b + e/2) / n) = ceil(5 (2b + e) / 2n), in integers"""
    return (PARTS * (2 * st + ln) + 2 * n - 1) // (2 * n)                                     # M:r12b_the_middle_of_its_share


def positions(sizes):
    """rule 12b with no floor: (c1, c2, c3, c4) of a sorted sequence: ck the biggest size whose grade is k, None when no size has"""
    n = len(sizes); st, ln = _runs(sizes); g = _grades(st, ln, n); out = []
    for k in KS:
        i = np.flatnonzero(g == k)
        out.append(num(sizes[int(st[i[-1]])]) if len(i) else None)                           # M:r12b_ck_the_biggest_size_of_grade_k M:r12b_empty_grade_no_cut
    return tuple(out)


def cuts(sizes, min_count, n_none=0, signs=1):
    """rules 11, 12, 12b: (c1, c2, c3, c4) or the reason"""
    n = len(sizes)
    if n == 0 or n < min_count:
        return 'FEW_VALUES'                                                                  # M:r11_too_few
    if n_none == 0 and signs <= 1 and sizes[0] == sizes[n - 1]:
        return 'ONE_VALUE'                                                                   # M:r12_one_value
    return positions(sizes)                                                                  # M:r12b_the_cuts


def grade(v, c, none):
    """rule 16: (grade or None, reason or None) of a value v (Decimal or int) with cuts c (a tuple of 4, None for an empty grade) or a reason"""
    if is_none(v, none):
        return 0, None                                                                       # M:r16_none_is_0
    if isinstance(c, str):
        return None, c                                                                       # M:r16_no_cuts_empty
    s = abs(v); g = 5
    for k in KS:
        if c[k - 1] is not None and s <= c[k - 1]:
            g = k; break                                                                     # M:r16_the_first_cut_at_or_above (a value at a cut: that grade)
    return (-g if v < 0 else g), None                                                        # M:r16_sign_kept


def empty(c):
    """rule 23 C2: the grades 1 to 4 whose cut is None; [] when there are no cuts or none is empty"""
    if isinstance(c, str):
        return []
    return [k for k in KS if c[k - 1] is None]


def counts(sizes):
    """rule 19: the count of the sorted sizes in each grade, (g1, g2, g3, g4, g5)"""
    n = len(sizes); st, ln = _runs(sizes); g = _grades(st, ln, n)
    return tuple(int(ln[g == k].sum()) for k in range(1, PARTS + 1))                         # M:r19_the_grade_counts


def runs(sizes):
    """rule 19: (distinct sizes, the count of the commonest size) of a sorted sequence"""
    st, ln = _runs(sizes)
    return (int(len(ln)), int(ln.max())) if len(ln) else (0, 0)


def type_of(sizes, n_none, n_neg, n_same):
    """rules 20 and 21: (type, signed) of a base, the first type that holds"""
    n = len(sizes); rows = n + n_none
    if rows == 0:
        return 'NO_VALUES', 'no'                                                             # M:r20a_no_values
    signed = 'yes' if n_neg > 0 else 'no'                                                    # M:r21_signed_a_value_below_0
    d, t = runs(sizes)
    if n == 0 or (n_none == 0 and d == 1 and n_neg in (0, n)):
        return 'NEVER_CHANGES', signed                                                       # M:r20b_never_changes
    if 0 in counts(sizes):
        return 'FEW_DISTINCT', signed                                                        # M:r20c_few_distinct_a_grade_empty
    if Fraction(n_none, rows) >= MOSTLY_ZERO:
        return 'MOSTLY_ZERO', signed                                                         # M:r20d_mostly_zero
    return 'CONTINUOUS', signed                                                              # M:r20e_continuous


FALLBACK = 'POOLED_FALLBACK'                                                                 # M:r12c_a_small_side_reads_the_pooled_cuts


def _side(sizes, min_count, n_none, pooled):
    """one sign's cuts (rule 12c): (cuts, None), or (pooled, FALLBACK) when the side has fewer sizes than the floor or one size only"""
    if len(sizes) < max(min_count, 1) or sizes[0] == sizes[len(sizes) - 1]:
        return pooled, FALLBACK                                                              # M:r12c_fallback_to_pooled
    return positions(sizes), None                                                            # M:r12c_the_side_own_cuts


def cuts_signed(neg, pos, min_count, n_none=0):
    """rule 12c: (pooled, (minus cuts, flag), (plus cuts, flag)); neg and pos sorted sizes |v| of the values below and above 0 (0 itself,
    when it is a size, sits in pooled only: pass it in neither side and add it to pooled by cuts() of the caller's whole sizes)"""
    allz = np.sort(np.concatenate((np.asarray(neg, dtype=np.float64), np.asarray(pos, dtype=np.float64)))) if (len(neg) or len(pos)) else np.zeros(0)
    pooled = cuts(allz, min_count, n_none, 2 if (len(neg) and len(pos)) else 1)              # M:r12c_pooled_as_v1
    return pooled, _side(neg, min_count, n_none, pooled), _side(pos, min_count, n_none, pooled)


def grade_signed(v, cs, none):
    """rule 16 with rule 12c: cs = (pooled, (minus, flag), (plus, flag)) from cuts_signed (the caller may hand a pooled made with the zeros
    in it); v below 0 against minus, above 0 against plus, 0 (not the none value) against pooled"""
    pooled, (mi, _), (pl, _) = cs
    if is_none(v, none):
        return 0, None                                                                       # M:r16_none_is_0
    if v < 0:
        return grade(v, mi, none)                                                            # M:r12c_negative_against_its_own
    if v > 0:
        return grade(v, pl, none)                                                            # M:r12c_positive_against_its_own
    return grade(v, pooled, none)                                                            # M:r12c_zero_a_size_on_the_pooled
