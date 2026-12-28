# ab2_common_v1.py (AB2, the JUDGE lane, 5 Oct 2026). PAPER F258. Helpers of the AB2 l0b drivers, no value changed by any of them:
#   exh_fids(D, packs)      the fids of D's engine rows of a CUSUM type and mode EXHAUSTION, neither bad nor repeated, through
#                           prod_reader_fire_list_v1.py (the owner's ruling of 04:40 and 05:27 UTC; the replay is never read)
#   by_coin(out, fires)     per-fire rows (fid, as_of_us, value, known_at_us, stale, empty_reason, flags), one per fire in the list's
#                           order, to the writer's form (the fire's coin, as_of_us, value, known_at_us, stale, empty_reason, flags)
#   by_coin_map(out, m)     the same for rows keyed by fid or MARKET (m: fid -> coin)
#   write_fidmap(p, rows)   fid, coin, e_us, side of each fire (a new file, opened with 'x')
#   packs_tr(packs, work)   the T5's pack folders with this job's own folder last (a pack missing everywhere is built on the WDBLACK)
import os
CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')


def exh_fids(D, packs, forensics=None):
    import paths_v1 as PT
    import prod_reader_fire_list_v1 as FL
    rd = FL.FireListReader(for_root=forensics or PT.FOR, packs=packs)
    pk = rd.pack('engine', D); tt, md = pk['meta']['trigger_types'], pk['meta']['modes']
    return set(str(pk['fid'][i]) for i in range(len(pk['t']))
               if not pk['bad'][i] and not pk['dup'][i] and tt[pk['trigger_type'][i]] in CUSUM and md[pk['mode'][i]] == 'EXHAUSTION')


def by_coin(out, fires):
    res = {}
    for n, rows in out.items():
        if len(rows) != len(fires):
            raise SystemExit('ROWS %s: %d rows for %d fires' % (n, len(rows), len(fires)))
        o = res[n] = []
        for F, r in zip(fires, rows):
            if str(r[0]) != str(F['fid']) or len(r) != 7:
                raise SystemExit('KEY %s: row %r is not of fire %s' % (n, r[:2], F['fid']))
            o.append((F['coin'],) + tuple(r[1:]))
    return res


def by_coin_map(out, m):
    res = {}; nf = nm = 0
    for n, rows in out.items():
        o = res[n] = []
        for r in rows:
            w = str(r[0])
            if len(r) != 7:
                raise SystemExit('ROW %s: %d fields' % (n, len(r)))
            if w == 'MARKET':
                o.append(tuple(r)); nm += 1
            elif w in m:
                o.append((m[w],) + tuple(r[1:])); nf += 1
            else:
                raise SystemExit('KEY %s: %r is neither MARKET nor a fire of the list' % (n, r[0]))
    return res, nf, nm


def write_fidmap(path, rows):
    with open(path, 'x') as f:
        f.write('fid\tcoin\te_us\tside\n')
        for F in rows:
            f.write('%s\t%s\t%s\t%s\n' % (F['fid'], F['coin'], F['e'], F['side']))


def packs_tr(packs, work):
    out = {}
    for k, v in packs.items():
        v = list(v) if isinstance(v, (list, tuple)) else [v]
        out[k] = v + [os.path.join(work, 'packs_%s' % k)]
    return out
