"""start_check_v1.py (Live/live_inputs, LIVE4 3 Nov 2026): the start test. Reads the receipt of a main process start (live_inputs.sh run > receipt)
and says START OK only when: no Traceback or error line, the first N tick lines printed, each tick's parts (ms) add to under the ceiling.
  python3 start_check_v1.py <receipt> [n_ticks=3] [ceiling_ms=1000]      exit 0 START OK, 1 START FAILED (reason printed), 2 START NOT YET
  python3 start_check_v1.py --self                                       planted receipts: one good, four bad
"""
import re, sys

BAD = ('Traceback', 'Error:', 'REFUSED')


def tick_ms(line):
    """The tick line's parts in ms: 'tick <us> rows fed N lines N feed 94 E3 4 ... C4 3 ms, publish delay ..' -> sum of the parts."""
    body = line.split(' ms,')[0].split(' lines ', 1)[1].split(' ', 1)[1]
    return sum(int(v) for v in re.findall(r'[A-Za-z][A-Za-z0-9_+]* (\d+)', body))


def check(text, n=3, ceil=1000):
    lines = text.splitlines()
    for ln in lines:
        if any(b in ln for b in BAD):
            return 1, 'error line: ' + ln[:160]
    rc = [ln for ln in lines if ln.startswith('rc ')]
    ticks = [ln[ln.find('tick '):] for ln in lines if re.search(r'(^|\s)tick \d+ rows fed', ln)]   # V0_10 prints 'rss .. GB tick ..'
    if rc and rc[-1] != 'rc 0':
        return 1, 'exit ' + rc[-1]
    if len(ticks) < n:
        return (1, 'ended with %d ticks' % len(ticks)) if rc else (2, '%d of %d ticks so far' % (len(ticks), n))
    ms = [tick_ms(t) for t in ticks[:n]]
    if max(ms) >= ceil:
        return 1, 'tick parts ms %s, ceiling %d' % (ms, ceil)
    return 0, 'first %d ticks, parts ms %s, ceiling %d' % (n, ms, ceil)


def selftest():
    good = ('start, reading the parts of the last hours\n'
            'tick 1793685300000000 rows fed 10077 lines 7169 feed 94 E3 4 E2 11 book 8 trades_liq 28 C1 21 C2 3 depth 58 D3 35 E1 35 RETX 12 CTX 149 C4 3 ms, publish delay 2.82 s\n') * 3
    assert tick_ms(good.splitlines()[1]) == 461, tick_ms(good.splitlines()[1])
    assert check(good)[0] == 0
    assert check(good + 'Traceback (most recent call last):\n')[0] == 1
    assert check(good.replace('CTX 149', 'CTX 949'))[0] == 1
    assert check(good.splitlines()[0] + '\n')[0] == 2
    assert check(good.splitlines()[0] + '\nrc 1\n')[0] == 1
    assert check(good.replace('\ntick', '\nrss 5.29 GB tick'))[0] == 0
    print('START CHECK SELF OK 6 of 6')


if __name__ == '__main__':
    if sys.argv[1] == '--self':
        selftest(); sys.exit(0)
    code, why = check(open(sys.argv[1]).read(), *[int(a) for a in sys.argv[2:4]])
    print(('START OK ', 'START FAILED ', 'START NOT YET ')[code] + why)
    sys.exit(code)
