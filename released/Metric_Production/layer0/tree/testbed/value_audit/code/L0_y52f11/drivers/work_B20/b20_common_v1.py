# b20_common_v1.py (B20, the JUDGE lane, 5 Oct 2026). PAPER F258. Helpers of the B20 day drivers; no value is changed by any of them.
#   args(argv)        <D> [--root <dir>] [--expect <text_sha16> --mark <new file>] [--twice]
#                     --root: the writer's root (a scratch root on the SSD; default the l0b root); --expect: the text_sha16 the day must
#                     give (the proof on 17 Sep: the built file's own); --mark: a new file written only when the text is SAME;
#                     --twice: the expected text is read from the built day's manifest part (<L0B>/<D>/parts/<P>.manifest.tsv)
#   peak_mb()         (this process, the largest worker) in MB
#   finish(...)       prints the writer's info and TEXT; with --expect or --twice compares and prints SAME or DIFFERENT; exits 3 on DIFFERENT
import os, resource, sys
L0B = '${DATA_DRIVE}/volat_l0b'


def args(argv):
    D = argv[1] if len(argv) > 1 else ''
    if not (len(D) == 8 and D.isdigit()):
        sys.exit('USAGE: <driver> <YYYYMMDD> [--root <dir>] [--expect <text_sha16> --mark <new file>] [--twice]')
    o = {k: (argv[argv.index('--' + k) + 1] if ('--' + k) in argv else None) for k in ('root', 'expect', 'mark')}
    if (o['expect'] is None) != (o['mark'] is None):
        sys.exit('--expect and --mark go together')
    tw = '--twice' in argv
    if tw and (o['expect'] or not o['root']):
        sys.exit('--twice needs --root and no --expect')
    return D, o['root'], o['expect'], o['mark'], tw


def peak_mb():
    k = 2 ** 20 if sys.platform == 'darwin' else 2 ** 10
    return (round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / k), round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / k))


def first_text(D, P):
    with open(os.path.join(L0B, D, 'parts', P + '.manifest.tsv')) as f:
        hd = f.readline().rstrip('\n').split('\t'); v = dict(zip(hd, f.readline().rstrip('\n').split('\t')))
    return v.get('text_sha16'), v.get('rows')


def finish(P, D, info, expect, mark, twice):
    print(info, flush=True)
    print('TEXT %s %s: text_sha16 %s, rows %s, file %s' % (P, D, info['text_sha16'], info['rows'], info['file']), flush=True)
    if twice:
        t, n = first_text(D, P)
        same = t == info['text_sha16']
        print('TWICE %s %s: text_sha16 first %s second %s: %s; rows %s and %s' % (P, D, t, info['text_sha16'], 'SAME' if same else 'DIFFERENT', n, info['rows']), flush=True)
        if not same:
            sys.exit(3)
    if expect:
        same = info['text_sha16'] == expect
        print('EXPECT %s %s: text_sha16 %s, expected %s: %s' % (P, D, info['text_sha16'], expect, 'SAME' if same else 'DIFFERENT'), flush=True)
        if not same:
            sys.exit(3)
        with open(mark, 'x') as f:
            f.write('%s %s text_sha16 %s SAME as expected; written %s\n' % (P, D, info['text_sha16'], info['file']))
