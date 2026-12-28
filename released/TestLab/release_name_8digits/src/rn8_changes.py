"""Changes (L1): the list of (old text, new text) for a run_day file, and the function that applies it. Pure text.

Sources: ASK.md (design, meanings 1 to 4), ruling 2, decisions.toml. P1 is the one line of behaviour: the run names release_paths() accepts. All
other places are inside selftest_cut20(), whose number of test lines stays. The sweep's own pattern is no place here: it must not change.
"""

# ---- the run names that are accepted
P1 = (
    r'''RELEASE_NAME_RE = re.compile(r'^y[0-9]{11}$')''',
    r'''# the job number has exactly 5 or exactly 8 digits; release_sweep() below has its own pattern and still takes 5-digit numbers only
RELEASE_NAME_RE = re.compile(r'^y(?:[0-9]{5}|[0-9]{8})[0-9]{6}$')''',
)

# ---- the planted day with an 8-digit job number, and folders for the lengths that must be refused
P2 = (
    r'''    pths = release_paths(S_, ''',
    r'''    D8= shift(rows[-1][0], 1); j8 = 'y12345678' + D8[2:]                                  # a PASS day whose job number has 8 digits
    mk('%s/drivers_%s/r2_l0b/%s/A1.tsv.gz' % (W, j8, D8), b'A1' * 10)
    mk('%s/%s_%s/links_A1_12345678_r2/trades_v1/x/p.npz' % (W, D8, j8), b'p' * 200)
    mk('%s/%s_%s/pickles/lvfill/K/%s.pkl.gz' % (W, D8, j8, D8), b'f' * 50)
    os.makedirs('%s/%s_%s/links_C1_12345678_r2' % (W, D8, j8)); os.link(t + '/packs/q.npz', '%s/%s_%s/links_C1_12345678_r2/q.npz' % (W, D8, j8))
    os.makedirs(Y + '/l0b/%s_r1' % D8); os.link('%s/drivers_%s/r2_l0b/%s/A1.tsv.gz' % (W, j8, D8), Y + '/l0b/%s_r1/A1.tsv.gz' % D8)
    other = ['y' + '123456789'[:i] + D8[2:] for i in (4, 6, 7, 9)]                        # job numbers of other lengths: their folders must stay
    for j in [j8] + other:
        mk('%s/drivers_%s/judge_scratch/work_XDAY/cache/%s/x.pkl' % (W, j, D8), b'c' * 100)
    gone8 = ['%s/drivers_%s/judge_scratch/work_XDAY/cache' % (W, j8)] + ['%s/%s_%s/links_%s_12345678_r2' % (W, D8, j8, P) for P in ('A1', 'C1')]
    stay8 = [Y + '/l0b/%s_r1/A1.tsv.gz' % D8, '%s/drivers_%s/r2_l0b/%s/A1.tsv.gz' % (W, j8, D8), '%s/%s_%s/pickles/lvfill/K/%s.pkl.gz' % (W, D8, j8, D8),
             t + '/packs/q.npz']
    with open(Y + '/YEAR_DAYS.tsv', 'a') as yd:
        yd.write('%sT00:00:00Z\t%s\tr1\tPASS\t-\t-\t-\t%s/drivers_%s/r2_l0b/%s\t12345678\t-\n' % (D8, D8, W, j8, D8))
    pths = release_paths(S_, ''',
)

# ---- the first line: the folders of the day
P3 = (
    r'''release_paths: the cache and the two links_ folders of the day, nothing else (no pickles, no test day)''',
    r'''release_paths: the cache and the two links_ folders of the day, nothing else (no pickles, no test day); a job number of 5 or of 8 digits''',
)
P4 = (
    r'''/links_C1_12345_r2']))
''',
    r'''/links_C1_12345_r2']
                and release_paths(S_, D8, j8) == gone8))
''',
)

# ---- the line of names that give nothing
P5 = (
    r'''release_paths: a name that is not the day y<job><yymmdd> gives nothing''',
    r'''release_paths: a name that is not the day y<job><yymmdd>, or has a job number of another length, gives nothing''',
)
P6 = (
    r''''y123') == []''',
    r''''y123') == [] and release_paths(S_, shift(D8, -1), j8) == []
                and not any(release_paths(S_, D8, j) for j in other)''',
)

# ---- the sweep line
P7 = (
    r'''300 bytes held only there (the hard-linked pack not counted)''',
    r'''300 bytes held only there (the hard-linked pack not counted); the PASS day with an 8-digit job number untouched''',
)
P8 = (
    r'''(k, n, b) == (2, 3, 300)))
''',
    r'''(k, n, b) == (2, 3, 300)
                and all(os.path.isdir(p) for p in gone8)))
''',
)

# ---- the release_day line
P9 = (
    r'''release_day: a second time removes nothing and says nothing''',
    r'''release_day: a second time removes nothing and says nothing; an 8-digit job number: 3 folders, 300 bytes, all else stays''',
)
P10 = (
    r''' == (0, 0) and said == []))
''',
    r''' == (0, 0) and said == []
                and release_day(said.append, S_, D8, j8) == (3, 300) and not any(os.path.lexists(p) for p in gone8)
                and all(os.path.isfile(p) for p in stay8) and release_day(said.append, S_, D8, j8) == (0, 0) and said == []))
''',
)
CHANGES = [P1, P2, P3, P4, P5, P6, P7, P8, P9, P10]


def apply(text):
    """-> (the new text, []), or ("", the places that are not there exactly once)"""
    places, bad = [], []
    for old, new in CHANGES:
        n = text.count(old)
        if n == 1:
            places.append((text.index(old), old, new))
        else:
            bad.append(f"'{old.strip()[:90]}' is there {n} times")
    if bad:
        return "", bad
    out, done = [], 0
    for at, old, new in sorted(places):
        if at < done:
            return "", [f"two places overlap at '{old.strip()[:90]}'"]
        out += [text[done:at], new]
        done = at + len(old)
    return "".join(out) + text[done:], []
