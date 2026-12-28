"""NOT YET IS NOT ABSENT (F6827) -- the ONE reader that tells a cold era from a broken one.

Six producers stopped the walk on the FIRST day of the rebuilt era for the same reason and
each was found the expensive way, one build at a time (F6806, F6823, F6824, F6825, F6826).
The shape is always this: the producer's input is a POOLED / GRADED / MULTI-DAY population,
day one of a cold era has none of it, and the producer says INPUT-ABSENT -- which is false.
The input is not absent, it has not arrived. A hole and a young era must not print the same
sentence, and the difference is decidable FROM DISK, so it is decided here once instead of
being re-argued in every producer.

Family votes (vote_family_1/2 on the settlement) are cast from the GRADED board. Nothing on
the board grades until several days have landed -- days_sign_same, BH across days, the
early/late split all need days -- so on day one the settlement carries rows and NO vote
column at all. That is EMPTY BY POPULATION. A settlement that does not exist, or a board
that HAS graded cells while the settlement still cast no votes, is a real break and still
STOPS. Numbers, never assumption: every caller prints the counts this returns.
"""
import collections
import csv
import glob
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('U2_FORENSICS_ROOT') or os.path.dirname(HERE)   # UI2 home copy: the old tree's data root from the settings
VERD = os.path.join(ROOT, 'dayclose1_20260815', 'out', 'stores', 'DC_ENTRY_VERDICT_%s.csv')
BOARD = os.path.join(ROOT, 'dialledger1_20260814', 'out', 'stores', 'COMBO_BOARD_V1_POOLED.csv')
UNGRADED = ('', 'THIN', 'THIN_KEPT', 'NOT_GRADED')


def _era():
    """F7721 -- THE VERIFIER'S CATCH, AND IT FAILED OPEN. This read $ERA and defaulted to LIVE,
    while EVERY caller (cell_universe:970, cell_ledger:1052, cell_rank:250/265, cell_baseline:171)
    resolves its era through store_address.era_from_argv, WHERE AN EXPLICIT --era OUTRANKS $ERA.
    So `python3 tools/cell_universe.py --era DEC` -- the literal string in the finish script's own
    argv manifest -- measured a December build on 26 LIVE settlement days and the LIVE 136,113-cell
    board, reported era_scoped=True so no warning printed, and turned the correct ABSENT (stop)
    into NOT_YET (pass). The era now comes from THE SAME RESOLVER THE CALLERS USE, so the reader
    and its caller cannot disagree about which era is being measured.
    """
    try:
        import sys as _s
        if HERE not in _s.path:
            _s.path.insert(0, HERE)
        import store_address as _SA
        return _SA.era_from_argv('notyet')
    except SystemExit:
        # era_from_argv REFUSES BY NAME when nothing can supply an era. That refusal belongs to
        # a producer, not to this small reader: a LIVE walk that passes no --era and exports no
        # ERA behaved exactly this way before, and turning that into a crash would break every
        # LIVE caller. The historical answer is kept, and _era_source() carries the disclosure
        # into the artifact so a reader can tell a resolved era from a defaulted one.
        return os.environ.get('ERA', 'LIVE')
    except Exception:                                                    # noqa: BLE001
        return os.environ.get('ERA', 'LIVE')


def _era_source():
    """'--era' | 'ERA env' | 'day argument' | 'DEFAULTED to LIVE' -- named, never assumed."""
    import sys as _s
    argv = _s.argv[1:]
    if any(a == '--era' or a.startswith('--era=') for a in argv):
        return '--era'
    if os.environ.get('ERA'):
        return 'ERA env'
    import re as _re
    if any(_re.match(r'^\d{8}$', a) for a in argv):
        return 'day argument'
    return 'DEFAULTED to LIVE (nothing supplied an era)'


def _era_days(era=None):
    """The era's OWN declared days -- the SAME expression cell_universe.build() uses to
    enumerate settlements (_era_day_set -> period_resolve). None means 'could not be told',
    and the caller then keeps the historical unscoped read rather than guessing."""
    era = era or _era()
    try:
        import sys as _s
        if HERE not in _s.path:
            _s.path.insert(0, HERE)
        import period_resolve as PR
        eras, _home = PR.load_eras(ROOT)
        if era not in eras:
            return None
        blk = eras[era]
        return set(blk.get('days') if isinstance(blk, dict) else blk)
    except Exception:                                                    # noqa: BLE001
        return None


def _board_path(era=None):
    """COMBO_BOARD through the register that owns it. The literal at the top of this file is
    the LIVE pooled board; December's is a different root entirely (stores_DEC)."""
    era = era or _era()
    try:
        import sys as _s
        if HERE not in _s.path:
            _s.path.insert(0, HERE)
        import store_address as _SA
        homes = _SA.load_homes(ROOT)['stores']['COMBO_BOARD']
        r = (homes['eras'].get(era) or {}).get('root')
        return os.path.join(ROOT, r, homes['basename']) if r else BOARD
    except Exception:                                                    # noqa: BLE001
        return BOARD


def population(era=None):
    """Count the population from disk. No judgement, just the numbers the caller prints.

    F7716 -- THE ERA WALL, AT THE READ. This globbed EVERY settlement file and read the LIVE
    pooled board, whatever era was being walked. On a December build that meant the answer to
    'has this era graded yet?' was measured on 26 LIVE days (20260720..20260820, 1405 rows,
    1253 family votes) and the LIVE board's 136,113 cells -- not one December day among them --
    and cell_universe stopped a December build on it. The settlement lane is SHARED and
    day-separated (DC_ENTRY_VERDICT/DEC root == its LIVE root), so the era scope is the day
    set, exactly as cell_universe.build() already scopes its own enumeration; the board is a
    different root per era and comes from the register. THIS IS A STRICTER READ, NOT A LOOSER
    MATCH: nothing here was relaxed to make a count go green.
    """
    st = collections.OrderedDict()
    _days = _era_days(era)
    seen = sorted(glob.glob(VERD % '*'))
    st['era'] = era or _era()
    st['era_scoped'] = _days is not None
    st['era_source'] = _era_source()
    if _days is not None:
        seen = [q for q in seen if os.path.basename(q)[17:25] in _days]
    rows = votes = 0
    days = set()
    for q in seen:
        for r in csv.DictReader(open(q, newline='', encoding='utf-8')):
            rows += 1
            days.add(r.get('day') or os.path.basename(q)[17:25])
            if r.get('vote_family_1') and r.get('vote_family_2'):
                votes += 1
    brows = bgraded = bfam = 0
    _board = _board_path(era)
    st['board_read'] = os.path.relpath(_board, ROOT)
    if os.path.exists(_board):
        fams = set()
        for r in csv.DictReader(open(_board, newline='', encoding='utf-8')):
            brows += 1
            if (r.get('status') or '').upper() not in UNGRADED:
                bgraded += 1
            if r.get('family'):
                fams.add(r['family'])
        bfam = len(fams)
    st['files'] = len(seen)
    st['rows'] = rows
    st['days'] = len(days)
    st['votes'] = votes
    st['board_rows'] = brows
    st['board_graded'] = bgraded
    st['board_families'] = bfam
    return st


def era_filling(era=None):
    """(landed, declared) -- how much of the era exists. The period register is the one home
    (F6792); landed is counted from the receipts that say CHAIN COMPLETE, because a day that
    stopped is not a day the evidence has. The era is a PARAMETER (env ERA honoured, LIVE
    default) -- never a hardcoded register key, so any walked era can be measured."""
    import glob as _g
    import json as _j
    era = era or os.environ.get('ERA', 'LIVE')
    try:
        d = _j.load(open(os.path.join(ROOT, 'knowledge', 'PERIOD_REGISTER_V1.json'),
                         encoding='utf-8'))
        declared = sorted((d.get('periods', {}).get(era, {}) or {}).get('days') or [])
    except (OSError, ValueError):
        declared = []
    landed = []
    for q in sorted(_g.glob(os.path.join(ROOT, 'out', 'prewalk_day', 'PREWALK_*.json'))):
        try:
            if str(_j.load(open(q)).get('verdict', '')).startswith('CHAIN COMPLETE'):
                landed.append(os.path.basename(q)[8:16])
        except (OSError, ValueError):
            continue
    # THE ERA OWNS ITS COUNT (owner 20260824, the null_test intersect law): a receipt from
    # another era is not this era s evidence. 38 complete days of mostly-LIVE receipts made
    # a 3-of-7 walk read as whole.
    landed = [d for d in landed if d in declared]
    return sorted(landed), declared


def filling(era=None):
    """True while the era still has days to land. THE BOUNDARY, IN ONE PLACE (F6842).

    Three tools reached the same wall on three different days -- coded-gate on a reading
    shortfall (F6837), null_test on an episode floor (F6841), cell_rank on CLAIMABLE (here) --
    and each was patched separately with its own copy of `is the era still filling`. Three copies
    of one rule is how they drift, and the rule is not tool-specific: NO COUNT TAKEN BEFORE THE
    ERA IS WHOLE CAN TELL A FLOOR THAT FAILED FROM A FLOOR THAT WAS NEVER REACHED. So it lives
    here, once, and every caller asks the same question.
    """
    landed, declared = era_filling(era)
    return bool(declared) and len(landed) < len(declared)


def verdict(st):
    """ABSENT (stop) | BREAK (stop) | ERA-UNRESOLVED (stop) | NOT_YET (counts, return 0) | HAVE.

    F7721: era_scoped was disclosed in the printed sentence and IGNORED BY THE DECISION, so an
    era the register could not place fell through to the unscoped population -- every day on
    disk -- and could return NOT_YET or HAVE off another era's evidence. A reader that cannot
    tell WHICH era it measured cannot answer 'has this era graded yet', and says so.
    """
    if st.get('era_scoped') is False:
        return 'ERA_UNRESOLVED'
    if st['files'] == 0 or st['rows'] == 0:
        return 'ABSENT'
    if st['votes']:
        # Votes exist, so the settlement is working. Whether the EVIDENCE is enough is a
        # different question, and while the era is filling the answer is not yet knowable.
        return 'NOT_YET' if filling(st.get('era')) else 'HAVE'  # F7721 closed: the MEASURED era, never the env default (owner 20260824)
    return 'NOT_YET' if (st['board_graded'] == 0 or filling(st.get('era'))) else 'BREAK'


def line(st):
    # F7716: the era and the board it actually read are IN the sentence. The old line printed
    # '26 day(s)' inside a seven-day era's build and nothing in the text said which days those
    # were or which board they came from, so the number looked like December's and was not.
    return ('era %s (from %s)%s, board %s: settlement %d file(s) / %d row(s) / %d day(s) / %d family '
            'vote(s); board %d cell(s), %d GRADED, %d distinct famil(ies)'
            % (st.get('era', '?'), st.get('era_source', 'unrecorded'),
               '' if st.get('era_scoped', True) else ' (UNSCOPED -- the '
               'era could not be resolved, so this is every day on disk)',
               st.get('board_read', 'the LIVE board'),
               st['files'], st['rows'], st['days'], st['votes'], st['board_rows'],
               st['board_graded'], st['board_families']))


def stop_line(st, who):
    """The refusal, NAMED, for the cases that are genuinely wrong.

    F7717: this asserted 'the board HAS graded cells and the settlement still cast no family
    vote' for EVERY non-empty settlement -- including the HAVE verdict, where both halves of
    that sentence are false. The December run printed it over its own numbers: board_graded 0
    and votes 1253, the exact opposite of the claim, in the same line. The sentence is now
    DERIVED FROM THE VERDICT and each branch is checked against the numbers it is printed with.
    """
    v = verdict(st)
    if v == 'ERA_UNRESOLVED':
        return ('STOP ERA-UNRESOLVED: %s cannot tell which era it is measuring -- %s. The period '
                'register could not place this era, so this population is every day on disk and '
                'says nothing about the era being walked. Nothing is claimed.' % (who, line(st)))
    if v == 'ABSENT':
        # F7721: 'there is none' was printed even when files existed and carried zero rows --
        # the same shape as F7717, uncured on this branch.
        if st['files'] and not st['rows']:
            return ('STOP INPUT-EMPTY: %s needs the settlement and this era has %d settlement '
                    'file(s) carrying ZERO rows -- %s. That is an empty settlement, not a missing '
                    'one; re-run entryverdict for this era.' % (who, st['files'], line(st)))
        return ('STOP INPUT-ABSENT: %s needs the settlement and this era has none -- %s. Run '
                'entryverdict for this era.' % (who, line(st)))
    if v == 'BREAK':
        assert st['board_graded'] > 0 and st['votes'] == 0, (
            'BREAK claimed with board_graded=%r votes=%r' % (st['board_graded'], st['votes']))
        return ('STOP INPUT-BROKEN: %s -- %s. The board HAS graded cells and the settlement '
                'still cast no family vote: that is a real break, not a thin era.'
                % (who, line(st)))
    if v == 'HAVE':
        return ('STOP EVIDENCE-PRESENT-BUT-UNUSED: %s -- %s. The era has no days left to land '
                'and the '
                'settlement HAS cast family votes, so this is neither a cold era nor a broken '
                'one: the build kept no position from evidence that exists. Look at the join '
                'between the settlement and the board, not at the population.'
                % (who, line(st)))
    return ('STOP UNCLASSIFIED (%s): %s -- %s. The reader could not place this population; '
            'nothing is claimed about it.' % (v, who, line(st)))


def notyet_line(st, who, what):
    return ('%s NOT YET: %s. %s EMPTY BY POPULATION, not a hole: it fills as days land. '
            'Nothing claimed.' % (who, line(st), what))
