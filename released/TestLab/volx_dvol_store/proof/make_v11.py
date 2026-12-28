"""Builder2's B7 helper: copy chains_v10.py (sha16 39df96a6cb8fb917) to src/chains_v11.py and apply the v11 changes.

Each replaced text must stand exactly once in the base, or the script stops. Prints the base sha16 and the new file's sha16.
"""
import hashlib
import pathlib
import sys

BASE = pathlib.Path('${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/scripts/'
                    'producers_v6/chains_v10.py')
OUT = pathlib.Path(__file__).resolve().parent.parent / 'src' / 'chains_v11.py'

HEAD = ('# chains_v11.py (TESTLAB lab, builder2, volx_dvol_store V1.0; Baker\'s ask from the lab owner\'s DVOL ruling A1) = chains_v10.py\n'
        '# 39df96a6cb8fb917 with ONE change: --dvol-store PATH (no default). Given, every job of a chain holding VOLX (VOLX, COMBO3,\n'
        '# COMBO4) passes --stores deribit_dvol=PATH to addon_day_v3 (the A= line, or the addon_day call of a light block), checks the\n'
        '# store before the first addon_day call ([ -d PATH ] or exit 8), writes the line DVOL STORE PATH into run.log, and carries\n'
        '# --dvol-store PATH into every trap re-call. PATH must be absolute, of letters, digits and _ . / - only, and an existing folder,\n'
        '# else exit 2 before anything is filed. Not given: every text is v10\'s. Its traps call chains_v11 itself (me). v10 follows.\n'
        '# (ruling volx_dvol_store_2: v10\'s docstring below stands unchanged.)\n'
        '"""chains_v10.py (LAYERS, 28 Oct 2026;')
BASE_COPY = pathlib.Path(__file__).resolve().parent / 'v10_base' / 'chains_v11.py'   # ruling 2: v10's bytes under v11's name

NEW_FUNCS = '''

def has_volx(P):
    """v11: chain P holds VOLX (VOLX, COMBO3, COMBO4), so its jobs read the DVOL store. In: a chain name. Out: bool."""
    return 'VOLX' in groups(P)


def dvol_args(P):
    """v11: ' --stores deribit_dvol=PATH' for a VOLX chain when --dvol-store is given; '' otherwise."""
    return ' --stores deribit_dvol=%s' % DVOL if DVOL and has_volx(P) else ''


def dvol_lines(P):
    """v11: the in-job store check (exit 8 when PATH is gone) and the DVOL STORE line for a VOLX chain; '' otherwise."""
    if not (DVOL and has_volx(P)):
        return ''
    return '[ -d %s ] || { echo "DVOL STORE MISSING %s: stop"; exit 8; }\\necho "DVOL STORE %s"\\n' % (DVOL, DVOL, DVOL)


SAFE_PATH = re.compile(r'^/[A-Za-z0-9_./-]*$')   # v11 (D7): absolute, no shell character, so it is written unquoted


def check_store(path):
    """v11: refuse with exit 2, before any filing, a --dvol-store PATH that is relative, holds an unsafe character or is no folder.
    In: the argument (None: not given, nothing checked). Out: None, or SystemExit(2) with the message naming PATH on stderr."""
    if path is None:
        return
    if not SAFE_PATH.match(path):
        sys.stderr.write('refused: --dvol-store %s must be an absolute path of letters, digits and _ . / -\\n' % path)
        sys.exit(2)
    if not os.path.isdir(path):
        sys.stderr.write('refused: --dvol-store %s is not an existing folder\\n' % path)
        sys.exit(2)
'''

SWAPS = [
    ('"""chains_v10.py (LAYERS, 28 Oct 2026;', HEAD),
    ("SELLER = '/Volumes/Expansion/volat_archive/pulled_20260910_eramap/seller'   # v2: set by --seller in main()\n",
     "SELLER = '/Volumes/Expansion/volat_archive/pulled_20260910_eramap/seller'   # v2: set by --seller in main()\n"
     "DVOL = ''   # v11: the DVOL store of --dvol-store ('': not given, v10's texts)\n"),
    ("            '(cd $CH && %(guard)s$PY", "            '%(dvl)s(cd $CH && %(guard)s$PY"),
    ("'--lab-days $LD --lab-out $LD --lab3-code $L3 > $RC/addon.log 2>&1); rca=$?\\n'",
     "'--lab-days $LD --lab-out $LD --lab3-code $L3%(dva)s > $RC/addon.log 2>&1); rca=$?\\n'"),
    ("% dict(seller=SELLER, FX=FX,", "% dict(dvl=dvol_lines(P), dva=dvol_args(P), seller=SELLER, FX=FX,"),
    ("    return '${DATA_DRIVE}/judge_scratch/work_P1/X1_%s' % P\n",
     "    return '${DATA_DRIVE}/judge_scratch/work_P1/X1_%s' % P\n" + NEW_FUNCS),
    ("            '%s'\n            'A=\"--producers %s", "            '%s%s'\n            'A=\"--producers %s"),
    ("--lab-days $LD --lab-out $LD --lab3-code $L3\"\\n%s'", "--lab-days $LD --lab-out $LD --lab3-code $L3%s\"\\n%s'"),
    ("checks, prods, SELLER, extra))", "checks, dvol_lines(P), prods, SELLER, dvol_args(P), extra))"),
    ("def trap(cmds):", "def trap(cmds, P=''):"),
    ("/producers_v6/chains_v10.py'   # v10 (v8", "/producers_v6/chains_v11.py'   # v11 (v10: chains_v10, v8"),
    ("""'... %s %s%s >> "$RC/next.log" 2>&1' % (me, c, '' if '--seller' in c else ' --seller %s' % SELLER)""", None),
    ("""-B %s %s%s >> "$RC/next.log" 2>&1' % (me, c, '' if '--seller' in c else ' --seller %s' % SELLER)""",
     """-B %s %s%s%s >> "$RC/next.log" 2>&1' % (me, c, '' if '--seller' in c else ' --seller %s' % SELLER, """
     """(' --dvol-store %s' % DVOL) if DVOL and has_volx(P) and '--dvol-store' not in c else '')"""),
    ("    if BAD.search(body):\n        raise SystemExit('refused: %s in the body' % BAD.search(body).group(0))\n",
     "    bad = BAD.search(body.replace(DVOL, '') if DVOL else body)   # v11: a word inside the checked store path is no command\n"
     "    if bad:\n        raise SystemExit('refused: %s in the body' % bad.group(0))\n"),
    ("% (a.P, rng, a.parts, a.cap)])", "% (a.P, rng, a.parts, a.cap)], a.P)"),
    ("(['file_b COMBO4 %d 20260719' % SWITCH] if a.P in ENDS else [])) +",
     "(['file_b COMBO4 %d %d' % (SWITCH, SEED3_DAY)] if a.P in ENDS else []), a.P) +"),
    ("pre = trap(['file_b COMBO4 %d 20260719' % SWITCH])", "pre = trap(['file_b COMBO4 %d %d' % (SWITCH, SEED3_DAY)], a.P)"),
    ("ap.add_argument('--runner', default=RUNNER);",
     "ap.add_argument('--dvol-store', dest='dvol_store', default=None)   # v11: no default\n    ap.add_argument('--runner', default=RUNNER);"),
    ("    global QMAX; QMAX = a.quota   # v8\n",
     "    global QMAX; QMAX = a.quota   # v8\n    global DVOL; check_store(a.dvol_store); DVOL = a.dvol_store or ''   # v11: refused (exit 2) before any filing\n"),
]


def main() -> None:
    """Build src/chains_v11.py from the base; stop if a text does not stand exactly once."""
    raw = BASE.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()[:16]
    print('base sha16', sha)
    if sha != '39df96a6cb8fb917':
        sys.exit('base sha16 is not 39df96a6cb8fb917: stop')
    BASE_COPY.parent.mkdir(exist_ok=True)
    BASE_COPY.write_bytes(raw)
    print('copy', BASE_COPY, 'sha16', hashlib.sha256(BASE_COPY.read_bytes()).hexdigest()[:16])
    txt = raw.decode()
    for old, new in SWAPS:
        if new is None:
            continue
        n = txt.count(old)
        if n != 1:
            sys.exit('stands %d times: %r' % (n, old[:80]))
        txt = txt.replace(old, new)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(txt)
    print('wrote', OUT, 'sha16', hashlib.sha256(txt.encode()).hexdigest()[:16])


if __name__ == '__main__':
    main()
