#!/usr/bin/env python3
"""test_chain_plan_nofires_v1.py (Metric_Production / layer0 V1.2, LAYERS 31 Oct 2026: the engine's fires and Y3
dropped): the chain plan of `layer0.sh run` without the fire guard. bin/chain_plan_v1.py is unchanged: its fire guard runs only when a fire
folder is given (argv 6); V1.2 gives "" there. Planted YEAR_DAYS, news manifest and known gaps; then this home's own texts.
  python3 -B tests/test_chain_plan_nofires_v1.py     -> 'N of N OK'"""
import contextlib, io, os, re, sys, tempfile

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, 'bin'))
import chain_plan_v1 as C                                                           # noqa: E402


def plan(argv):
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        try:
            C.plan(list(argv))
        except SystemExit:
            pass
    return o.getvalue().strip()


def main():
    res = []; t = tempfile.mkdtemp(prefix='cpnf_')
    yd = os.path.join(t, 'YEAR_DAYS.tsv')
    open(yd, 'w').write('utc\tday\ttag\tverdict\tseal\tfiles\tbytes\ttest\tjob\tnote\n'
                        '2026-10-30T01:00Z\t20261029\tr1\tPASS\tx\t1\t1\t-\t100\t-\n')
    nm = os.path.join(t, 'news.csv'); kg = os.path.join(t, 'gaps.tsv'); fd = os.path.join(t, 'fires'); os.makedirs(fd)
    def news(days, skip=None):
        rows = []
        for d in days:
            for k in range(96):
                s = '%s%02d%02d00' % (d, k // 4, 15 * (k % 4))
                if s != skip:
                    rows.append('%s,OK,x\n' % s)
        open(nm, 'w').write(''.join(rows))
    days = ['202610%02d' % d for d in range(22, 32)]
    news(days); open(kg, 'w').write('')
    res.append(('N1 no fire folder (""): RUN up to the cap, no fire file anywhere', plan([yd, '20261030', '10', '200', nm, '', kg]) == 'RUN 20261030 20261030 20261030'
                and not os.listdir(fd)))
    res.append(('N2 the same with the fire folder given and no fire file: FIRES (v1\'s guard runs only when asked)', plan([yd, '20261030', '10', '200', nm, fd, kg]).startswith('FIRES 20261030')))
    news(days, skip='20261030231500')
    res.append(('N3 the news guard unchanged: one stamp of the day missing: NEWS', plan([yd, '20261030', '10', '200', nm, '', kg]).startswith('NEWS 20261030')))
    open(kg, 'w').write('20261030231500\truled gap\n')
    res.append(('N4 ... a ruled known gap counts as present: RUN', plan([yd, '20261030', '10', '200', nm, '', kg]) == 'RUN 20261030 20261030 20261030'))
    res.append(('N5 past the cap: DONE (a day already built)', plan([yd, '20261029', '10', '200', nm, '', kg]).startswith('DONE 20261030')))
    L = open(os.path.join(HOME, 'layer0.sh')).read(); body = L.split('\n', 2)[2]
    res.append(('N6 layer0.sh: the plan gets "" as its fire folder; NEWS ends 8 NOT BUILT; no FIRES answer, no FIRES_DIR key, no fire folder test',
                L.count('$S_NEWS_MANIFEST "" $YV/KNOWN_NEWS_GAPS_V1.tsv') == 1 and 'NEWS) fin 8 "NOT BUILT: NEWS: ' in L and 'FIRES' not in body
                and 'FIRES_DIR' not in L))
    res.append(('N7 layer0.sh: run_day expects producers/LIST.txt (the one list); kept text without Y3; board lines cut at 570; VERSION=V1.2',
                L.count('--expect $HOME_DIR/producers/LIST.txt --only 0=$GS') == 1 and 'FULL_51_EXPECT_NOFIF_V1' not in L and 'KTL=$(sed -n 2p $KT),NAUTILUS\n' in L
                and "| cut -c1-570 >> \"$S_BOARD\"" in L and 'VERSION=V1.2;' in L and 'Y3' not in body))
    S = open(os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env')).read(); M = [l for l in open(os.path.join(HOME, 'producers', 'LIST.txt')).read().split('\n') if l]
    res.append(('N8 the settings have no FIRES_DIR; LIST.txt 38 producers, no Y3, each once', 'FIRES_DIR' not in S and len(M) == 38 and 'Y3' not in M and len(set(M)) == 38
                and all(re.match(r'^[A-Z][A-Z0-9_]*$', x) for x in M)))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
