#!/usr/bin/env python3
"""prod_SIDE_v1.py (the JUDGE lane WI, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SIDE, written from registers/CARD_SIDE_V3.md
(rules 1 to 9) and SETTINGS_SIDE_V1.tsv only. It reads the fire list only through prod_reader_fire_list_v1.py (the engine's rows; the
replay beside, V-REPLAY) and stamps through prod_stamper_v2.py. No clock, no randomness; the only files written are the reader's packs.
  day(D)                    S01 (side) and S02 (up) at every fire of D: one row per engine row of trigger_type CUSUM, CUSUM_W30 or
                            CUSUM_W40 and mode EXHAUSTION with a valid t of D (rule 1), keyed by its fid, as_of its t; beside
                            '<S>.replay_off' (the replay's fires, V-REPLAY) and '<S>.all_modes_off' (every mode, V-ALLMODES)
  at(e_us, coin, fid=None)  the row of the fire named by fid, else the coin's fire at e exactly (rule 6), the variants beside
A row is (who, as_of_us, value or None, known_at_us, stale, empty_reason, flags); S01 is 'LONG' or 'SHORT', S02 1 or 0.
  python3 -c "import prod_SIDE_v1 as S; out, man = S.day('20260917'); print({k: len(v) for k, v in out.items()})"   (from code/)"""
import datetime, hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_fire_list_v1 as RD
import prod_stamper_v2 as ST
US = RD.US; DAYUS = 86400 * US
CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')
SETTINGS = os.path.join(HERE, '..', 'registers', 'SETTINGS_SIDE_V1.tsv')
PRODUCER = [os.path.abspath(__file__), RD.THIS, os.path.abspath(ST.__file__), SETTINGS]
VARS = (('replay_off', 'replay', False), ('all_modes_off', 'engine', True))


class Fires:
    """the fires of one list of D (rule 1), the bad-dir rows (rule 2) and the repeated fids (rule 3)"""

    def __init__(self, rd, kind, D, all_modes=False):
        pk = rd.pack(kind, D)                                                                 # M:r8_checksum_refuses
        self.has = bool(pk['meta']['has'])                                                    # M:r8_no_file
        coins, modes, tts = pk['meta']['coins'], pk['meta']['modes'], pk['meta']['trigger_types']
        d0 = RD.d0_us(D); self.rows = []; seen = set(); self.dupf = set()
        for i in range(len(pk['t'])):
            t = int(pk['t'][i]); c = coins[pk['coin'][i]]; md = modes[pk['mode'][i]]; tt = tts[pk['trigger_type'][i]]
            fid = str(pk['fid'][i])
            if t < 0 or not (d0 <= t < d0 + DAYUS) or not c:
                continue                                                                      # M:r1_valid_t_of_D_and_coin
            if tt not in CUSUM or not (all_modes or md == 'EXHAUSTION'):
                continue                                                                      # M:r1_cusum_types_exhaustion
            if bool(pk['dup'][i]):
                self.dupf.add(fid); continue                                                  # M:r3_repeated_row_not_a_second_fire
            dr = int(pk['dir'][i]); bad_dir = bool(int(pk['why'][i]) & RD.BAD['DIR']) or dr not in (1, -1)   # M:r2_bad_dir
            self.rows.append(dict(t=t, coin=c, fid=fid, up=(None if bad_dir else dr == 1)))   # M:r4_reader_LONG_is_up
        seen = None


def value(f, k):
    """(value, reason) of setting k (0 = S01, 1 = S02) for one fire row"""
    if f['up'] is None:
        return None, 'BAD_INPUT'                                                              # M:r2_bad_dir_empty_both
    if k == 0:
        return ('SHORT' if f['up'] else 'LONG'), None                                        # M:r4_side_is_the_fade_side
    return (1 if f['up'] else 0), None                                                        # M:r5_up_when_side_short


def row(F, f, k):
    v, rs = value(f, k); fl = 'DUPLICATE_ROW' if f['fid'] in F.dupf else ''                  # M:r3_flag_on_the_first_row
    if rs:
        return (f['fid'], f['t'], None, f['t'], False, rs, '')
    return (f['fid'], f['t'], v, f['t'], False, None, fl)                                     # M:r7_known_at_is_arr_t


def read_at(F, e_us, coin, fid, k):
    """rule 6: the fire named by fid, else the coin's fires at e exactly"""
    if not F.has:
        return (coin, e_us, None, e_us, False, 'NO_FILE', '')                                 # M:r8_no_file_every_read
    fs = [f for f in F.rows if f['fid'] == fid] if fid else [f for f in F.rows if f['coin'] == coin and f['t'] == e_us]
    if not fs:
        return (coin, e_us, None, e_us, False, 'NO_FIRE', '')                                 # M:r6_no_fire
    good = [f for f in fs if f['up'] is not None]
    if not good:
        return (coin, e_us, None, e_us, False, 'BAD_INPUT', '')                               # M:r2_bad_dir
    if len({f['up'] for f in good}) > 1:
        return (coin, e_us, None, e_us, False, 'TWO_SIDES', '')                               # M:r6_two_sides_open1_A
    r = row(F, good[0], k)                                                                    # M:r6_first_by_file_order
    return (coin,) + r[1:]


def lists(D, forensics, packs, expected):
    rd = RD.FireListReader(for_root=forensics, packs=packs, expected=expected)
    L = {'value': Fires(rd, 'engine', D)}                                                     # M:r1_engine_list_applied
    for name, kind, am in VARS:
        L[name] = Fires(rd, kind, D, all_modes=am)                                            # M:r1_variants_beside
    return rd, L


def manifest(rd):
    return ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(rd.sources.items()))


def day(D, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """S01 and S02 at every fire of D, the variants beside: ({name: [row]}, manifest)"""
    rd, L = lists(D, forensics, packs, expected); out = {}
    for k, s in enumerate(('S01', 'S02')):
        out[s] = [row(L['value'], f, k) for f in L['value'].rows]                             # M:r9_day_and_at_one_function
        for name, kind, am in VARS:
            out['%s.%s' % (s, name)] = [row(L[name], f, k) for f in L[name].rows]
    return out, manifest(rd)


def at(e_us, coin, fid=None, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """the read at e for the coin's fire (or the fire fid): ({name: row}, manifest)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    rd, L = lists(D, forensics, packs, expected); out = {}
    for k, s in enumerate(('S01', 'S02')):
        out[s] = read_at(L['value'], e_us, coin, fid, k)
        for name, kind, am in VARS:
            out['%s.%s' % (s, name)] = read_at(L[name], e_us, coin, fid, k)
    return out, manifest(rd)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (max_staleness 0: a side never ages; stale false)"""
    src = [('SOURCE_SIDEv1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us if entry_us is not None else P, 0, st, rs,
                     [x for x in fl.split(',') if x]) for who, P, v, ka, st, rs, fl in rows]
