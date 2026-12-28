"""ll_c4_parts_v1.py (live_inputs V0_14, LIVE4 lane KIT2, 6 Nov 2026; layer L3, pure: no disk, no clock): the split of each coin's C4 state
(ll_c4_live_v2.C4Coin: one sample a second from S0, one block of statistics a minute) into SEALED HOURS and the live TAIL, and its exact
restore (design B: an hour is written once, the tail rides in the slot). Contract: c4_restore(c4_tail(HB) + every c4_hour(H), S0 <= H < HB)
gives arrays and lists EQUAL to the held ones (tests/test_warm_v0_14.py W4, also after a rebase).
  FIELDS = ('fday', 't', 'arr', 'num', 'known')   the per-second arrays; blocks: bsum, s60, bmax (per minute) and p60 (a prefix sum, kept as
      its first value and the per-block increments, so a rebased p60 that does not start at 0 comes back exactly)
  c4_hour(c4, coins, H) -> {coin: part} for hour H (samples with tau in (H, H+1h], blocks ending in it), or None when an array does not
      hold the whole hour (older than its origin, or not sampled to its end yet)
  c4_tail(c4, coins, HB) -> {coin: tail}: origin S0, E, sample 0, the samples after HB, their blocks, the p60 base
  c4_restore(c4, coins, tail, HB, get_hour, make) -> True, or False when an hour part between the origin's hour and HB is missing or the
      blocks do not add up; make(S0) builds an empty C4Coin of that origin (the caller's constructor: C4L.C4Coin(C4, S0, d0, seconds))"""
import numpy as np

FIELDS = ('fday', 't', 'arr', 'num', 'known')
HOUR_US = 3_600_000_000
MIN_US = 60_000_000


def c4_hour(c4, coins, H):
    out = {}
    for c in coins:
        x = c4[c]; i0 = (H - x.S0) // 1_000_000 + 1; j0 = (H - x.S0) // MIN_US
        if i0 < 1 or i0 + 3600 > x.E + 1:
            return None
        out[c] = dict({k: getattr(x, k)[i0:i0 + 3600].copy() for k in FIELDS}, bsum=list(x.bsum[j0:j0 + 60]), s60=list(x.s60[j0:j0 + 60]),
                      bmax=list(x.bmax[j0:j0 + 60]), pinc=[x.p60[j + 1] - x.p60[j] for j in range(j0, j0 + 60)])
    return out


def c4_tail(c4, coins, HB):
    out = {}
    for c in coins:
        x = c4[c]; i0 = max((HB - x.S0) // 1_000_000, 0) + 1; j0 = max((HB - x.S0) // MIN_US, 0)
        out[c] = dict({k: getattr(x, k)[i0:x.E + 1].copy() for k in FIELDS}, S0=x.S0, E=x.E, i0=i0, z={k: getattr(x, k)[0] for k in FIELDS},
                      p0=x.p60[0], bsum=list(x.bsum[j0:]), s60=list(x.s60[j0:]), bmax=list(x.bmax[j0:]),
                      pinc=[x.p60[j + 1] - x.p60[j] for j in range(j0, len(x.p60) - 1)])
    return out


def c4_restore(c4, coins, tail, HB, get_hour, make):
    for c in coins:
        t_ = tail[c]; S0 = t_['S0']; x = c4[c] = make(S0); bs, s6, bm, pi = [], [], [], []
        for k in FIELDS:
            getattr(x, k)[0] = t_['z'][k]
        for H in range(S0 // HOUR_US * HOUR_US, HB, HOUR_US):
            p = get_hour(H)
            if p is None or c not in p:
                return False
            q = p[c]; a = max(S0 - H, 0) // 1_000_000; b = max(S0 - H, 0) // MIN_US; i0 = (H - S0) // 1_000_000 + 1 + a
            for k in FIELDS:
                getattr(x, k)[i0:i0 + 3600 - a] = q[k][a:]
            bs += q['bsum'][b:]; s6 += q['s60'][b:]; bm += q['bmax'][b:]; pi += q['pinc'][b:]
        i0 = t_['i0']; E = t_['E']
        if len(t_['fday']) != E + 1 - i0 or E + 1 > len(x.taus):
            return False                                                   # a tail that does not fit its own E: refused, never raised
        for k in FIELDS:
            getattr(x, k)[i0:E + 1] = t_[k]
        bs += t_['bsum']; s6 += t_['s60']; bm += t_['bmax']; pi += t_['pinc']
        if len(bs) * 60 != E or len(pi) * 60 != E:
            return False
        x.bsum[:] = bs; x.s60[:] = s6; x.bmax[:] = bm; p60 = [t_['p0']]
        for v in pi:
            p60.append(p60[-1] + v)
        x.p60[:] = p60; x.E = E; x.unk[:] = 0; x.unk[2:E + 2] = np.cumsum(~x.known[1:E + 1]); x.g.E = E; x.g.J = E // 60; x.g.cache = {}
    return True
