#!/usr/bin/env python3
"""THE STORE-EDITION GUARD for the v1.3 conductor store (CONDFIX1 PIECE 4, F8814 -- the
fourth-time prevention: POLTAPE faces, PM_CURVE, canon_v13 -- three stale stocks under fixed code in
one week, each because the consumer never checked the store's edition).

LAW: no reader names a canon_v13 home by path. Every reader resolves it through
cond1_20260820/out/CANON_V13_EDITION.json (the pointer), and REFUSES BY NAME when:
  V13-EDITION-ABSENT      the pointer does not exist
  V13-HOME-ABSENT         the home it names does not exist
  V13-FREEZE-ABSENT       the freeze receipt it names does not exist
  V13-FREEZE-MISMATCH     the freeze receipt's sha16 != the pointer's freeze_sha16
  V13-PRE-LAW             the freeze receipt (or the pointer) is dated BEFORE the law it claims
                          (F7842 = 20260826): a store cut before the previous-bar law is same-bar
  V13-LAW-UNCITED         the pointer does not cite F7842
  V13-MANIFEST-ABSENT     the home carries no CANON_V13_B5_MANIFEST.json (or the edition's manifest)
  V13-DAY-UNRECEIPTED     (per day, when asked) the home has no COND_V13_RECEIPT_<day>.json
A refusal is a WORD, returned, never an exception: the caller prints it, writes it into its
receipt and STOPS the face that needed the store. Env CANON_V13_EDITION overrides the pointer
path (plants + rehearsals only; unset = canonical). PAPER F258."""
import hashlib, json, os

LAW_FLAG = 'F7842'
LAW_DATE = '20260826'
POINTER_REL = os.path.join('cond1_20260820', 'out', 'CANON_V13_EDITION.json')


def _sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()[:16]


def _date8(s):
    """'2026-09-02T15:25:29Z' or '20260902...' -> '20260902'; '' when unparseable"""
    s = str(s or '')
    d = ''.join(ch for ch in s[:10] if ch.isdigit())
    return d[:8] if len(d) >= 8 else ''


def resolve(root, day=None):
    """-> (home_abs, edition_dict, None) or (None, None, 'COND-REFUSED<...>: ...')"""
    pp = os.environ.get('CANON_V13_EDITION') or os.path.join(root, POINTER_REL)
    if not os.path.exists(pp):
        return None, None, 'COND-REFUSED<V13-EDITION-ABSENT>: %s does not exist; no canon_v13 home may be read by path' % os.path.relpath(pp, root)
    try:
        ed = json.load(open(pp))
    except Exception as e:
        return None, None, 'COND-REFUSED<V13-EDITION-ABSENT>: %s unreadable (%s)' % (os.path.relpath(pp, root), type(e).__name__)
    home = os.path.join(root, ed.get('home', ''))
    if not ed.get('home') or not os.path.isdir(home):
        return None, None, 'COND-REFUSED<V13-HOME-ABSENT>: the edition names home %r which does not exist' % ed.get('home')
    if LAW_FLAG not in str(ed.get('law', '')):
        return None, None, 'COND-REFUSED<V13-LAW-UNCITED>: the edition does not cite %s (the previous-bar law); law=%r' % (LAW_FLAG, ed.get('law'))
    fr = os.path.join(root, ed.get('freeze_receipt', ''))
    if not ed.get('freeze_receipt') or not os.path.exists(fr):
        return None, None, 'COND-REFUSED<V13-FREEZE-ABSENT>: the edition names freeze receipt %r which does not exist' % ed.get('freeze_receipt')
    if _sha16(fr) != ed.get('freeze_sha16'):
        return None, None, 'COND-REFUSED<V13-FREEZE-MISMATCH>: %s reads %s, the edition claims %s -- this is not the freeze the store was built on' % (ed['freeze_receipt'], _sha16(fr), ed.get('freeze_sha16'))
    try:
        fj = json.load(open(fr))
    except Exception as e:
        return None, None, 'COND-REFUSED<V13-FREEZE-ABSENT>: freeze receipt unreadable (%s)' % type(e).__name__
    for label, stamp in (('freeze receipt', fj.get('written_utc')), ('edition', ed.get('built_utc'))):
        d8 = _date8(stamp)
        if not d8 or d8 < LAW_DATE:
            return None, None, 'COND-REFUSED<V13-PRE-LAW>: the %s is dated %r, before the law it claims (%s = %s); a store cut before the previous-bar law reads the fire\'s own bar' % (label, stamp, LAW_FLAG, LAW_DATE)
    mp = os.path.join(home, ed.get('manifest', 'CANON_V13_B5_MANIFEST.json'))
    if not os.path.exists(mp):
        return None, None, 'COND-REFUSED<V13-MANIFEST-ABSENT>: %s carries no %s' % (ed['home'], os.path.basename(mp))
    if day:
        rp = os.path.join(home, 'COND_V13_RECEIPT_%s.json' % day)
        if not os.path.exists(rp):
            return None, None, 'COND-REFUSED<V13-DAY-UNRECEIPTED>: %s has no COND_V13_RECEIPT_%s.json' % (ed['home'], day)
    return home, ed, None


def decisions_path(root, day):
    """-> (path or None, refusal or None). The one spelling every reader uses."""
    home, ed, why = resolve(root, day)
    if why:
        return None, why
    return os.path.join(home, 'COND_V13_DECISIONS_%s.csv' % day), None


if __name__ == '__main__':
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    home, ed, why = resolve(root, sys.argv[2] if len(sys.argv) > 2 else None)
    print(why or 'OK %s (law %s, freeze %s)' % (os.path.relpath(home, root), ed.get('law'), ed.get('freeze_sha16')))
    sys.exit(2 if why else 0)
