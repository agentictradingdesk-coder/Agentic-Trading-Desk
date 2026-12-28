#!/usr/bin/env python3
"""lw_release_v1.py (Live/live_watch V1.1): THE RELEASE of this home, through the vendored home kit bin/home_v1.py (unchanged) with ONE
difference: the files released are the tool's own, RELEASE_SCOPE, not the dev-only material this home also holds (jobs/ and receipts/:
runner job texts and their outputs; .twins/; .work_vm/: VM test folders; REVIEW_*.md: the reviews and the review package). The kit's
release, check, install and publish then work from the RELEASE json as for any home.
RELEASE_SCOPE: every file at the top of the home except REVIEW_*.md, RELEASE_*.json and the kit's records (RUN_PROOF.md,
BASELINE.tsv); every file under code/, tests/, settings/, bin/ (the kit's skips: .pre_ twins, .pyc, .DS_Store, .tmp, __pycache__).
USE: python3 -B bin/lw_release_v1.py <NAME>        exit 0 written; 2 refused (the kit's word, e.g. RELEASE_EXISTS)"""
import os
import sys

BIN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BIN)
import home_v1 as K  # noqa: E402

SCOPE_DIRS = ('code', 'tests', 'settings', 'bin')
TOP_LEFT_OUT = ('REVIEW_',)


def skipped(f):
    return '.pre_' in f or f.endswith('.pyc') or f == '.DS_Store' or '.tmp' in f


def release_scope():
    """{path relative to the home: sha16} of RELEASE_SCOPE (sorted walk, the kit's sha16)"""
    home, out = K.HOME, {}
    for f in sorted(os.listdir(home)):
        p = os.path.join(home, f)
        if not os.path.isfile(p) or f.startswith('.') or skipped(f) or f.startswith(TOP_LEFT_OUT) \
                or (f.startswith('RELEASE_') and f.endswith('.json')) or f in K.RECORDS:
            continue
        out[f] = K.sha16_file(p)
    for d in SCOPE_DIRS:
        for root, dirs, files in os.walk(os.path.join(home, d)):
            dirs[:] = sorted(x for x in dirs if x not in K.SKIP_DIRS)
            for f in sorted(files):
                if not skipped(f):
                    p = os.path.join(root, f)
                    out[os.path.relpath(p, home)] = K.sha16_file(p)
    return out


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    K.set_home(os.path.dirname(BIN))
    K.release_files = release_scope
    return K.main(['release', argv[0]])


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
