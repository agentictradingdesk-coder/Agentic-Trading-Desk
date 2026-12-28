"""OWNER: TREE (WP1). lab/paths.py: every root, folder and file name of the lab in one place (LAB_ARCH_V3 12.2).
No other lab file writes a path by hand: it asks this module. Environment overrides (tests): LAB_WD (the fast drive),
LAB_ROOT (the tables' root), LAB_TEAM (team/LAB in the repo). Edition 2 (15 Oct 15:0xZ, EDGE1 14:40:05Z, EDGE2 14:33:53Z): base= for a scratch root; COIN_SYMBOLS,
PERIODS_PY, BENCH_DIR, CUSUM_DIR, LAB_READS_LOG. Edition 3 (15 Oct 18:4xZ, EDGE1 18:22:55Z): 'ladder' in TABLES. Edition 4 (15 Oct 21:xxZ, EDGE2 19:59:18Z TP1 test 6, EDGE1 20:03:24Z):
the Mac's runner paths (MAC_*) that a job text names wherever it is written (cloud, VM or Mac); client.py imports them.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FORENSICS = os.path.normpath(os.path.join(HERE, '../../../..'))                 # volat-agent/forensics
TEAM = os.path.join(FORENSICS, 'team')

WD = os.environ.get('LAB_WD') or ('${DATA_DRIVE}' if os.path.isdir('${DATA_DRIVE}') else os.path.expanduser('~/mnt/WDBLACK'))
LAB_ROOT = os.environ.get('LAB_ROOT') or os.path.join(WD, 'volat_lab')            # the tables: rebuildable, not in the nightly backup
LOOK = os.path.join(LAB_ROOT, 'look')                                             # the LOOK ROOT: learning days
KEPT = os.path.join(LAB_ROOT, 'kept')                                             # the KEPT ROOT: 6 Apr to 5 Jul 2026; no look view names it
MANIFEST = os.path.join(LAB_ROOT, 'manifest')                                     # manifest/<root>/day=<D>/<group>.parquet, one row, written once
PACKS = os.path.join(LAB_ROOT, 'packs')                                           # packs/<group>/month=<YYYYMM>.parquet, closed months only
CACHE = os.path.join(LAB_ROOT, 'cache')                                           # cache/<sha16>.txt: an answer asked again

TEAM_LAB = os.environ.get('LAB_TEAM') or os.path.join(TEAM, 'LAB')                # in the repo: code, desk, ledger, notes
INBOX = os.path.join(TEAM_LAB, 'desk', 'inbox')
OUTBOX = os.path.join(TEAM_LAB, 'desk', 'outbox')
LEDGER = os.path.join(TEAM_LAB, 'ledger')                                         # ledger/<writer>/<YYYYMMDD>.tsv

# sources (read only; the lab never writes there)
L0B_2026 = os.path.join(WD, 'volat_l0b')                                          # <D>/by_coin/<COIN>.tsv.gz
L0B_YEAR = os.path.join(WD, 'volat_year_20250910', 'l0b')                         # a day only with its SEAL_<D>.tsv
STORE = os.path.join(WD, 'judge_scratch', 'work_BED', 'seats', 'TREE', 'datatool_store', 'l0')   # Tier 2, summer days
PERIODS_DIR = os.path.join(TEAM, 'BED', 'scripts', 'bench', 'config')
NOWREAD_DIR = os.path.join(TEAM, 'BED', 'seats', 'EDGE1', 'scripts')             # nowread_v3.py (C1)
DATATOOL_DIR = os.path.join(TEAM, 'BED', 'seats', 'TREE', 'scripts')            # datatool.view.as_known (D6)
COIN_SYMBOLS = os.path.join(TEAM, 'LAB', 'code', 'COIN_SYMBOLS_V1.tsv')        # EDGE2's roster (WP5): the lab's 37 coins and symbols
PERIODS_PY = os.path.join(TEAM, 'BED', 'scripts', 'bench', 'volbench', 'periods.py')   # BED's guard reader (imported, never copied)
BENCH_DIR = os.path.join(TEAM, 'BED', 'scripts', 'bench')                        # BED's bench package (volbench)
CUSUM_DIR = os.path.join(TEAM, 'BED', 'scripts', 'cusum')                        # BED's cusum package (reader, opportunity, outcome, ...)
LAB_READS_LOG = os.path.join(TEAM_LAB, 'reads', 'READS_LOG_LAB.tsv')            # the lab's own reads log (never BED's READS_LOG)

# the Mac, named for runner job texts (a job runs on the Mac whatever machine wrote its text)
MAC_WD = '${DATA_DRIVE}'
MAC_FORENSICS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
MAC_LAB_CODE = MAC_FORENSICS + '/team/LAB/code'                                  # where a lab job runs from (cd)
MAC_ANALYST_PY = '${HOME_DIR}/dev/venvs/analyst/bin/python3'                    # the Mac analyst venv (LAB_LOCK_V2)
MAC_WORK_TREE = MAC_WD + '/judge_scratch/work_TREE'                               # the lab jobs' logs JOB<J>.log

ROOTS = ('look', 'kept')
TABLES = ('price', 'price_state', 'next', 'events', 'ladder')                     # ladder: EDGE1's WP15 (18:22:55Z)


def root_dir(root, base=None):
    """base: another tables' root in place of LAB_ROOT (tests, a scratch build); the layout under it is the same"""
    if root not in ROOTS:
        raise ValueError('unknown root %r' % root)
    if base is not None:
        return os.path.join(base, root)
    return LOOK if root == 'look' else KEPT


def minute_file(root, group, D, base=None):
    """one Parquet file per day and column group, all coins (day D holds ts_end 00:00 to 23:59)"""
    return os.path.join(root_dir(root, base), 'minute', group, 'day=%s' % D, 'part-0.parquet')


def table_file(root, table, D, base=None):
    if table not in TABLES:
        raise ValueError('unknown table %r' % table)
    return os.path.join(root_dir(root, base), table, 'day=%s' % D, 'part-0.parquet')


def manifest_file(root, D, group, base=None):
    root_dir(root)
    return os.path.join(MANIFEST if base is None else os.path.join(base, 'manifest'), root, 'day=%s' % D, '%s.parquet' % group)


def check_file(root, D, kind, base=None):
    """a minute check's result for a built day (full, asof, standing), one row, written once:
    manifest/<root>/checks/day=<D>/minute-<kind>.parquet"""
    return os.path.join(manifest_dir(root, base), 'checks', 'day=%s' % D, 'minute-%s.parquet' % kind)


def manifest_dir(root, base=None):
    root_dir(root)
    return os.path.join(MANIFEST if base is None else os.path.join(base, 'manifest'), root)


def ledger_file(writer, yyyymmdd):
    return os.path.join(LEDGER, writer, '%s.tsv' % yyyymmdd)
