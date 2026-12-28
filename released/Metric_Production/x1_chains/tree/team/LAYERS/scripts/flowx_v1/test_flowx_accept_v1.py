"""test_flowx_accept_v1.py (LAYERS, 21 Oct 2026): flowx_accept_v1 on the REAL refused 12 Mar 2026 RAWCHECK (read only) and planted variants of it.
python3 -B test_flowx_accept_v1.py <real RAWCHECK> -> 'N of N OK, P of P plants caught' (rc 0)"""
import importlib.util, io, contextlib, json, os, sys, tempfile, types
HERE = os.path.dirname(os.path.abspath(__file__))


def load(src=None):
    if src is None:
        sp = importlib.util.spec_from_file_location('fa', os.path.join(HERE, 'flowx_accept_v1.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
    m = types.ModuleType('plant'); exec(compile(src, 'plant', 'exec'), m.__dict__); return m


def edit(text, fn):
    return '\n'.join(fn(l.split('\t')) for l in text.split('\n')) if text else text


def clean(real):
    """the real 12 Mar less LINK's one added row at minute 881 (the only R2b breach): the accept fixture"""
    return edit(real, lambda r: '\t'.join(r[:7] + ['|'.join(x for x in r[7].split('|') if x != '881=1')] + r[8:]) if r[0] == 'ed4 added not_in' and r[1] == 'LINK' else '\t'.join(r))


def checks(M, real):
    out = []
    v = M.verdict(real)
    out.append(('R2b the REAL 12 Mar: accepted (LINK 881 compared equal)', v[0] and v[2]['next_day_minutes'] >= 1))
    t = edit(real, lambda r: '\t'.join(r[:8] + ['881'] + r[9:]) if r[0] == 'ed4 unknown a' and r[1] == 'LINK' else '\t'.join(r))
    out.append(('R2b LINK 881 lost (not compared): refuse', not M.verdict(t)[0]))
    t = edit(real, lambda r: '\t'.join(r[:5] + ['3'] + r[6:]) if r[0] == 'a B1 S01' and r[1] == 'LINK' else '\t'.join(r))
    out.append(('R2b LINK a rows miss year minutes: 881 unproven, refuse', not M.verdict(t)[0]))
    t = edit(real, lambda r: '\t'.join(r[:5] + ['3'] + r[6:]) if r[0] == 'a B1 S01' and r[1] == 'XRP' else '\t'.join(r))
    out.append(('R2b XRP not all compared: its 24:00 row is the next day, still accepted', M.verdict(t)[0]))
    ok, bad, n = M.verdict(real)
    out.append(('A1 12 Mar less LINK 881: accept', ok and n['hours_differ'] == [0, 8, 13, 14, 16, 23]))
    t = edit(real, lambda r: '\t'.join(r[:4] + ['1'] + r[5:]) if r[0] == 'a B1 S01' and r[1] == 'BTC' else '\t'.join(r))
    out.append(('R1 an a row differs: refuse', not M.verdict(t)[0]))
    t = edit(real, lambda r: '\t'.join(r[:4] + ['1'] + r[5:]) if r[0] == 'b aggTrades' and r[1] == 'ETH' else '\t'.join(r))
    out.append(('R1 a b row differs: refuse', not M.verdict(t)[0]))
    t = real.rstrip('\n') + '\nother check\tBTC\t10\t9\t1\t0\t0\t5\t\t\n'
    out.append(('R2 another kind differs: refuse', not M.verdict(t)[0]))
    t = edit(real, lambda r: '\t'.join(r[:3] + ['17', '7'] + r[5:7] + ['0,5,8,13,14,16,23'] + r[8:]) if r[0] == 'hours a c' else '\t'.join(r))
    out.append(('R3 hour 5 differs with no unknown minute: refuse', not M.verdict(t)[0]))
    t = edit(real, lambda r: '\t'.join(r[:7] + [','.join(x for x in r[7].split(',') if x != '0')] + r[8:]) if r[0] == 'ed4 unknown a' else '\t'.join(r))
    out.append(('R3 no coin has minute 0 unknown: hour 0 refuses', not M.verdict(t)[0]))
    t = edit(real, lambda r: '\t'.join(r[:8] + ['300'] + r[9:]) if r[0] == 'ed4 unknown a' and r[1] == 'BTC' else ('\t'.join(r[:7] + [r[7] + '|300=5'] + r[8:]) if r[0] == 'ed4 added not_in' and r[1] == 'BTC' else '\t'.join(r)))
    out.append(('R2b BTC added at 300, 300 lost: refuse', not M.verdict(t)[0]))
    out.append(('R2b XRP added at 24:00: named as next day, not refused', ok and n.get('next_day_minutes', 0) >= 1))
    t = edit(real, lambda r: '\t'.join(r[:8] + ['1439'] + r[9:]) if r[0] == 'ed4 unknown a' and r[1] == 'XRP' else ('\t'.join(r[:7] + [r[7] + '|1439=1'] + r[8:]) if r[0] == 'ed4 added gap' and r[1] == 'XRP' else '\t'.join(r)))
    out.append(('R2b 1439 is D: refused when lost', not M.verdict(t)[0]))
    with tempfile.TemporaryDirectory() as d:
        x1 = os.path.join(d, 'x1'); tmp = os.path.join(d, 'tmp'); os.makedirs(os.path.join(x1, '_failed', '20260312', 'FLOWX')); os.makedirs(tmp)
        open(os.path.join(x1, '_failed', '20260312', 'FLOWX', 'RAWCHECK_X1_20260312_FLOWX.tsv'), 'w').write(real)
        with contextlib.redirect_stdout(io.StringIO()):
            rc1 = M.accept(x1, tmp, '20260312'); rc2 = M.accept(x1, tmp, '20260312')
        a = json.load(open(os.path.join(tmp, 'ACCEPT_RAW.json')))
        out.append(('W1 accept rc 0, sha16 of the exact text', rc1 == 0 and a['20260312:FLOWX']['sha16'] == M.hashlib.sha256(real.encode()).hexdigest()[:16]))
        out.append(('W2 a second accept keeps it (rc 0, one twin)', rc2 == 0 and len([f for f in os.listdir(tmp) if '.pre_LAYERS_' in f]) == 0))
        a['20260312:FLOWX']['sha16'] = '0' * 16; json.dump(a, open(os.path.join(tmp, 'ACCEPT_RAW.json'), 'w'))
        with contextlib.redirect_stdout(io.StringIO()):
            rc3 = M.accept(x1, tmp, '20260312')
        out.append(('W3 another sha16 there: STOP rc 2, never changed', rc3 == 2 and json.load(open(os.path.join(tmp, 'ACCEPT_RAW.json')))['20260312:FLOWX']['sha16'] == '0' * 16))
        open(os.path.join(x1, '_failed', '20260312', 'FLOWX', 'RAWCHECK_X1_20260312_FLOWX.tsv'), 'w').write(edit(real, lambda r: '\t'.join(r[:4] + ['1'] + r[5:]) if r[0] == 'a B1 S01' and r[1] == 'BTC' else '\t'.join(r)))
        os.makedirs(os.path.join(tmp, 'b')); tb = os.path.join(tmp, 'b')
        with contextlib.redirect_stdout(io.StringIO()):
            rc4 = M.accept(x1, tb, '20260312')
        out.append(('W4 a refused day: rc 3, no file written', rc4 == 3 and not os.listdir(tb)))
    return out


if __name__ == '__main__':
    real = open(sys.argv[1], encoding='utf-8').read()
    res = checks(load(), real); bad = [k for k, ok in res if not ok]
    for k, ok in res:
        print(('OK   ' if ok else 'FAIL ') + k)
    src = open(os.path.join(HERE, 'flowx_accept_v1.py')).read()
    plants = [('no R1', "            if dif != 0:\n                bad.append('R1", "            if False:\n                bad.append('R1"),
              ('no R2', "        if dif != 0 or comp != eq or r[7]:", "        if False:"),
              ('no R3', "        if out:\n            bad.append('R3 hours", "        if False:\n            bad.append('R3 hours"),
              ('hour = minute // 30', "unk_hours |= {m // 60 for m in ms}", "unk_hours |= {m // 30 for m in ms}"),
              ('sha of the stripped text', "    h = sha16(text); key", "    h = sha16(text.strip()); key"),
              ('no R2b', "        if out_:\n            bad.append('R2b", "        if False:\n            bad.append('R2b"),
              ('compared always', "compared = lambda m: m not in lost_a.get(coin, set()) and amiss.get(coin, 1) == 0", "compared = lambda m: True"),
              ('year_missing ignored', "and amiss.get(coin, 1) == 0   # LAB1", "and True   # LAB1"),
              ('R2b on 1440 too', "if m < 1440 and m not in unk_by", "if m <= 1440 and m not in unk_by"),
              ('overwrite another sha16', "        print('STOP %s FLOWX", "        cur.pop(key)\n        print('STOP %s FLOWX")]
    caught = 0
    for name, old, new in plants:
        assert src.count(old) == 1, name
        try:
            hit = any(not ok for _, ok in checks(load(src.replace(old, new)), real))
        except Exception:
            hit = True                                  # a plant that breaks a check is caught
        caught += hit
        print(('CAUGHT ' if hit else 'MISSED ') + name)
    print('%d of %d OK, %d of %d plants caught' % (len(res) - len(bad), len(res), caught, len(plants)))
    sys.exit(0 if not bad and caught == len(plants) else 1)
