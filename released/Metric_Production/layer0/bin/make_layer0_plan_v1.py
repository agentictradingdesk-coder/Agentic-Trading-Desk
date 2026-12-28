#!/usr/bin/env python3
"""make_layer0_plan_v1.py (Metric_Production / layer0 V1.0, LAYERS 30 Oct 2026): writes this home's VENDOR_PLAN.tsv from files, never typed:
every file layer0 copies from the team's dev tree (forensics root FX), at the same relative path under tree/ (H2), with its role.
  (1) the layer-0 home testbed/value_audit/code/L0_y52f11, whole (its MANIFEST.tsv pins every file: run_day --l0-pin);
  (2) every file under FX a traced run of layer 0 opened (DEV_OPENS.tsv of the dependency-map job: the home kit's hook on every Python step,
      run_day's own trace on every member), and every FX file the daily build inventory lists for the step l0;
  (3) the files layer0.sh names itself (the nightly job's units, tables and pins) and the remake's (remake_aside_v1);
  (4) the register METRICS_V2.tsv and the registers the producer docs read; the home kit's four files at bin/ and tests/.
Files under the old root, the WDBLACK FOR root and outside FX are data (settings), never copied.
  python3 -B bin/make_layer0_plan_v1.py <FX> <DEV_OPENS.tsv> <INV_DAILY_BUILD_V1.md> [--replace]     exit 0 written; 2 refused"""
import os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
L0H = 'testbed/value_audit/code/L0_y52f11'
JUNK = re.compile(r'(^\.BC\.T_|\.pyc$|^\.DS_Store$|\.pre_|\.twin_|\.agent\.jsonl$|^\.secrets|\.withdrawn|\.aside_|^__pycache__$)')
OWN = [  # the files layer0.sh names (the nightly job's units, tables and pins, the remake's), FX-relative
    'team/LAYERS/scripts/onecmd_v1/run_day_v48.py', 'team/LAYERS/scripts/onecmd_v1/year_remake_v1.py', 'team/LAYERS/scripts/onecmd_v1/year_isolation_v3.py',
    'team/LAYERS/scripts/year_v1/pack_roll_year_v1.py', 'team/LAYERS/scripts/year_v1/FILL_KEYS_V2.tsv', 'team/LAYERS/scripts/year_v1/FIRST_DAY_SKIP_V1.txt',
    'team/LAYERS/scripts/year_v1/MEM_Y52_T1_V3.tsv', 'team/LAYERS/scripts/year_v1/EDITS_L0_y52_v8.tsv', 'team/LAYERS/scripts/year_v1/KNOWN_NEWS_GAPS_V1.tsv',
    'team/LAYERS/scripts/home_v1/year_v1/FULL_51_EXPECT_NOFIF_V1.txt', 'team/LAYERS/scripts/home_v1/year_v1/FULL_51_NOFIF_V1.txt',
    'team/LAYERS/scripts/home_v1/test_l0h_trace_v4.py', 'team/LAYERS/scripts/home_v1/argv_files_v1.py',
    'team/LAYERS/scripts/raw_v2/raw_roll_year_v6.py', 'team/LAYERS/scripts/raw_v2/STREAM_WINDOWS_V2.tsv', 'team/LAYERS/scripts/raw_v2/BAD_RAW_V1.tsv',
    'team/LAYERS/scripts/daily_v5/premark_aside_v1.py', 'team/LAYERS/scripts/remake_v1/remake_aside_v1.py',
    'team/ARCH/tools/year_ready_v2.py', 'testbed/value_audit/registers/L0B_READER_MAP_V4.tsv', 'testbed/value_audit/registers/PRODUCER_EDITIONS.tsv',
    'team/YEARBUILD/code/l0b_write_v3.py', 'team/YEARBUILD/code/l0b_direct_v1.py', 'team/YEARBUILD/code/l0_close_direct_v1.py',
    'team/YEARBUILD/code/yrows_v1.py', 'team/YEARBUILD/code/l0bin_v1.py',
    'team/LAB3/code/lab3/write.py', 'team/LAB3/code/lab3/days.py', 'team/LAB3/code/lab3/parts.py', 'team/LAB3/METRICS_V1.tsv', 'team/LAB3/METRICS_V2.tsv',
    'team/BED/seats/TREE/proposals/y2w/KEEP_TEXT_V1.txt']
KIT = [('bin/home_v1.py', 'team/RESEARCH/tools/home_kit/home_v1.py'), ('bin/path_scan_v1.py', 'team/RESEARCH/tools/home_kit/path_scan_v1.py'),
       ('bin/isolation/sitecustomize.py', 'team/RESEARCH/tools/home_kit/isolation/sitecustomize.py'),
       ('tests/test_home_kit_v1.py', 'team/RESEARCH/tools/home_kit/test_home_kit_v1.py')]


def plan(FX, opens, inv):
    rows, why = [], {}
    def add(rel, role):
        rel = os.path.normpath(rel)
        if rel.startswith(('..', 'hb/')) or os.path.isabs(rel) or JUNK.search(os.path.basename(rel)) or '/__pycache__/' in '/' + rel + '/':
            return
        if not os.path.isfile(os.path.join(FX, rel)):
            return
        if rel not in why:
            why[rel] = role; rows.append(('tree/' + rel, rel, role))
    for dp, ds, fs in os.walk(os.path.join(FX, L0H)):
        ds[:] = sorted(d for d in ds if not JUNK.search(d))
        for f in sorted(fs):
            add(os.path.relpath(os.path.join(dp, f), FX), 'the layer-0 home L0_y52f11 (its MANIFEST.tsv pins every file)')
    for p in OWN:
        add(p, 'named by layer0.sh (the nightly job\'s units, tables and pins; the remake)')
    fxr = os.path.realpath(FX)
    for l in open(opens, encoding='utf-8', errors='replace'):
        p = re.sub(r'/__pycache__/([^/]+?)\.cpython-\d+\.pyc$', r'/\1.py', l.rstrip('\n').split('\t')[0])   # V1.0 b: a module run from its byte code: its source
        if p.startswith(fxr + '/'):
            add(os.path.relpath(p, fxr), 'opened by a traced run of layer 0 (DEV_OPENS.tsv)')
    on = False
    for l in open(inv, encoding='utf-8'):
        if l.startswith('B) FILE LIST'):
            on = True; continue
        if l.startswith('C) DATA'):
            break
        c = l.rstrip('\n').split('\t')
        if on and len(c) == 6 and 'l0' in c[4] and not c[0].startswith(('OLD/', 'R4/', '/')) and not c[0].endswith('.job.sh'):
            add(c[0], 'the daily build inventory, step l0 (%s)' % c[3])
    for f in sorted(os.listdir(os.path.join(FX, 'testbed/value_audit/registers'))):   # the producers' architecture documents (producers/<G>/)
        if re.match(r'^ARCH_[A-Z0-9_]+_V\d+\.md$', f):
            add('testbed/value_audit/registers/' + f, 'a producer\'s architecture document (producers/<G>/ARCHITECTURE.md)')
    for hp, dp in KIT:
        if os.path.isfile(os.path.join(FX, dp)):
            rows.append((hp, dp, 'the home kit'))
    return rows


def main(a):
    rep = a[-1:] == ['--replace']
    a = a[:-1] if rep else a
    if len(a) != 3:
        print(__doc__.split('\n\n')[0]); return 2
    FX, opens, inv = a
    dst = os.path.join(HERE, 'VENDOR_PLAN.tsv')
    if os.path.exists(dst) and not rep:
        print('REFUSED PLAN_EXISTS %s' % dst); return 2
    rows = plan(FX, opens, inv)
    with open(dst + '.tmp', 'w', encoding='utf-8') as f:
        f.write('# VENDOR_PLAN.tsv (Metric_Production / layer0 V1.0): written by bin/make_layer0_plan_v1.py from the layer-0 home, DEV_OPENS.tsv, the inventory and layer0.sh\'s own list; never typed.\n')
        f.write('# home_path: where the copy lives in this home (tree/ keeps the dev tree\'s layout). dev_path: the source, relative to the forensics root. role: why it is here.\n')
        f.write('home_path\tdev_path\trole\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    os.replace(dst + '.tmp', dst)
    by = {}
    for r in rows:
        by[r[2].split(' (')[0][:40]] = by.get(r[2].split(' (')[0][:40], 0) + 1
    print('VENDOR_PLAN: %d rows (%s) -> %s' % (len(rows), '; '.join('%s %d' % kv for kv in sorted(by.items())), dst))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
