"""l0b_direct_v1.py (TREE, kanban Y2 W1; ARCH 14 rev 22, 22a): the ONE switch that makes a layer 0 member write the one format.
A member process (day_build_v59 run() and poolrun) calls install(W1) right after it has given W1 v2's writer (W2.configure is shared
by v3: the inputs file names the same job, driver, markers). With DB2_DIRECT=1 in the environment, W1.write_day_file becomes
team/YEARBUILD l0b_write_v3.write_day_file with, from the environment, by name (a missing one: REFUSED, nothing installed):
  DB2_LAB_DAYS   the lab_days root (read: TAIL.<G> of D-1, published)          DB2_STAGE   the day's staging root (same disk; written)
  DB2_METRICS    team/LAB3/METRICS_V1.tsv (the catalog)                       DB2_PREV_TEXT  the sealed text root (19 Jul for 20 Jul), or '-'
  DB2_COINS      the day's roster file (BASE's coins: the roster + MARKET by lab3.parts), or '-' (the group's own): the year's
                 ROSTER_<monday>.csv as it is ('#' lines, a header with a 'coin' column: LAYERS W1 item 2, 19 Jul = BASE's 53 coins,
                 J20260836), or one coin a line; several fields and no 'coin' column: REFUSED
  DB2_KEEP_TEXT  optional (LAB1 14:46:39Z (1)): the groups that ALSO keep v2's text file, comma list; '-' none; unset: v3's KEEP_TEXT
Without DB2_DIRECT=1 install does nothing (v2, the text day, as today). Returns the installed function or None.
A stage on another disk than lab_days: REFUSED at install (LAB1 14:19:57Z). Tests: tests/test_l0b_direct_v1.py D1 to D8."""
import os

KEYS = ('DB2_LAB_DAYS', 'DB2_STAGE', 'DB2_METRICS', 'DB2_PREV_TEXT', 'DB2_COINS')


class Refused(Exception):
    """the switch not installed, named"""


def roster_coins(path):
    """the coins of a roster file: the ROSTER csv's 'coin' column, or one coin a line; refused by name otherwise"""
    rows = [l.strip() for l in open(path) if l.strip() and not l.startswith('#')]
    if not rows:
        raise Refused('DB2_COINS %s holds no coin: refused' % path)
    head = [h.strip().lower() for h in rows[0].split(',')]
    if 'coin' in head:
        i = head.index('coin')
        return sorted(set(r.split(',')[i].strip() for r in rows[1:]))
    if any(',' in r or '\t' in r for r in rows):
        raise Refused('DB2_COINS %s has several fields a line and no coin column: refused' % path)
    return sorted(set(rows))


def install(W1, env=None):
    env = os.environ if env is None else env
    if env.get('DB2_DIRECT') != '1':
        return None
    miss = [k for k in KEYS if not env.get(k)]
    if miss:
        raise Refused('DB2_DIRECT=1 but %s not set: refused, the member writes nothing' % ', '.join(miss))
    import l0b_write_v3 as W3
    lab, stage, met = env['DB2_LAB_DAYS'], env['DB2_STAGE'], env['DB2_METRICS']
    prev = None if env['DB2_PREV_TEXT'] == '-' else env['DB2_PREV_TEXT']
    coins = None
    if env['DB2_COINS'] != '-':
        from lab3 import parts as PT
        roster = roster_coins(env['DB2_COINS'])
        coins = PT.part_coins(sorted(set(roster) - {'MARKET'}) + ['MARKET'], ['market'])     # the day's roster, MARKET last (rule 32)
    kt = env.get('DB2_KEEP_TEXT')
    keep = None if kt is None else (frozenset() if kt.strip() == '-' else frozenset(g.strip() for g in kt.split(',') if g.strip()))
    for k, p in (('DB2_LAB_DAYS', lab), ('DB2_METRICS', met)):
        if not os.path.exists(p):
            raise Refused('%s %s does not exist: refused' % (k, p))
    if not W3._same_disk(stage, lab):                                          # LAB1 14:19:57Z: refused before the member computes
        raise Refused('DB2_STAGE %s and DB2_LAB_DAYS %s are on two disks (the close publishes by one rename): refused' % (stage, lab))

    def write_day_file(day, producer, edition_path, out, seconds=None, t5_hash=None, t5_recorded=None, root=None):
        return W3.write_day_file(day, producer, edition_path, out, seconds=seconds, t5_hash=t5_hash, t5_recorded=t5_recorded, root=root,
                                 lab_days=lab, metrics=met, prev_text_root=prev, coins=coins, stage_root=stage,
                                 keep_text=keep)
    write_day_file.direct = True
    W1.write_day_file = write_day_file
    return write_day_file
