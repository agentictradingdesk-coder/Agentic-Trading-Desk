#!/usr/bin/env python3
"""u2_readers/common.py -- UI2's reader of the shared words (UI2 V2.11; refactor R3, 31 Oct 2026; ARCHITECTURE_UI2_V3 layer L2).

the shared words and wrappers every reader uses: the four absence words, absent() (a named absence with its reason and
source), wrap() (a value with where it was read), _iso (a file time as UTC text).

Every function here was moved WHOLE from code/u2_read.py (V2.10, RELEASE_UI2_V2_10 5c01af84e2399852); no line of a body changed.
READ-ONLY. PAPER F258."""


WORDS = ('ABSENT', 'NOT_YET', 'BREAK', 'HAVE')


def absent(word, why, rel='', show=None):
    """AN ABSENCE WEARS A CLASS WORD AND, WHEN IT HAS ONE, ITS OWN NAME.

    `word` is the CLASS and the vocabulary is closed -- four words, so a face can always
    reason about an absence it has never seen before. `show` is the NAMED reason, which the
    order writes as NAMED-ABSENT<NO-CROWNED-RULE>: the head is the class the machine knows,
    the tail is the sentence the reader needs. Keeping them apart is what lets the glass
    print the specific word without any face having to invent a fifth class."""
    assert word in WORDS
    card = {'word': word, 'why': why, 'read_from': rel}
    if show:
        card['show'] = show
    return card


def wrap(v, rel, fold=None):
    out = {'v': v, 'read_from': rel}
    if fold:
        out['fold'] = fold
    return out


def _iso(ts):
    import time as _t
    return _t.strftime('%Y-%m-%dT%H:%M:%SZ', _t.gmtime(ts))
