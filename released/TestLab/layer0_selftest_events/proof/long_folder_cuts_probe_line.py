"""Proof for a dispute: the line 'a pack that is not fresh stops before the plan' fails in the UNCHANGED release too, only because the tests'
folder name is long. run_day writes its PACK PROBE line cut to 900 characters (before the self-test part, so no edition may change it). The
line holds four paths of the run's folder; in <pytest folder>/real0/10_flow_1.tmpdir the cut falls inside the words NOT FRESH.

Three runs of the same self-test part side by side, no delay: the release in a folder as long as the real run's, and the release and the
staged edition in one that is 6 characters shorter (the suffix .t for .tmpdir gives 5). Own temp folder, removed at the end. Exit 0: shown.
"""

import sys
import tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HOME / 'src'), str(HOME / 'tests')]
import helpers_lse as h  # noqa: E402

REAL = '/private/var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/pytest-of-owner/pytest-783/real0/10_flow_1.tmpdir'  # .keeper/real_run.log
LINE = 'a pack that is not fresh'


def out_file(top, length, mark):
    """an output file whose .tmpdir folder has exactly this path length"""
    pad = length - len(str(top)) - len('/') - len('.tmpdir')
    assert pad > len(mark), 'the temp folder of this shell is too long for the proof'
    return top / (mark + 'x' * (pad - len(mark)) + '.txt')


def main():
    with tempfile.TemporaryDirectory() as d:
        top = Path(d).resolve()
        h.stage_cli(h.BASE, top / 'ed')
        plan = {'release, real length': (h.BASE, len(REAL), 'a'), 'release, 6 shorter': (h.BASE, len(REAL) - 6, 'b')}
        plan['edition, 6 shorter'] = (top / 'ed', len(REAL) - 6, 'c')
        got = h.finish({k: h.start(home, out_file(top, n, mark), 'flow') for k, (home, n, mark) in plan.items()}, 100)
        said = {}
        for k, (code, text, secs) in got.items():
            rows = h.lines_of(text)
            said[k] = [ok for ok, name in rows if name.startswith(LINE)]
            print(f'{k} ({plan[k][1]} characters): code {code}, {secs:.0f} s, {len(rows)} lines; "{LINE}" passes: {said[k]}')
            print('   failed lines:', [name[:80] for ok, name in rows if not ok])
            cut = [row[-40:] for row in text.splitlines() if 'PACK PROBE' in row and 'NOT FRES' in row and 'STEP' not in row]
            print('   end of the probe line:', cut)
    shown = said == {'release, real length': [False], 'release, 6 shorter': [True], 'edition, 6 shorter': [True]}
    print('SHOWN' if shown else 'NOT SHOWN')
    return 0 if shown else 1


if __name__ == '__main__':
    sys.exit(main())
