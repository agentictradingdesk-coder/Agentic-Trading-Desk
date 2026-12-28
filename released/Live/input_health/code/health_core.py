"""health_core.py (input_health V0.3, LIVE4): per-input states and per-phase strategy verdicts. Pure: no I/O, no clock.
The caller (a strategy engine) owns time: observe() each arrival with event_ts (what it describes) and avail_ts (when the caller
could first read it); verdict(phase, now, coin) before each action. Same calls -> same answers and same log lines (replay = live).
States (ARCHITECTURE.md F2): UNKNOWN, RECOVERING, FRESH, CARRIED, STALE. Verdicts (F6): VALID, DEGRADED, INVALID.
V0.3 (GPT REVIEW M3, M4, M7): revision identity per event second (known_rev), future-dated samples refused and logged, a derived
input never fresher than its upstream inputs, snapshots that expire (snapshot, snapshot_usable), observed (non-gating) inputs."""
import bisect, math, time
from collections import namedtuple

Verdict = namedtuple('Verdict', 'word reasons')
BAD = ('UNKNOWN', 'RECOVERING', 'STALE')
RANK = {'FRESH': 0, 'CARRIED': 1, 'RECOVERING': 2, 'UNKNOWN': 3, 'STALE': 4}   # worse = higher (a derived input takes the worst)
FUTURE_TOL_S = 1.0                                   # a sample describing a second more than this after its arrival is a clock fault


def snapshot_usable(snap, now, max_age_s):
    """(ok, reason) for a health snapshot read by another process: never from the future, never older than max_age_s (GPT M4)"""
    age = now - snap['as_of']
    if age < 0:
        return False, 'SNAPSHOT_FROM_FUTURE %.3f' % age
    if age > max_age_s:
        return False, 'SNAPSHOT_EXPIRED age=%.3f > %.3f' % (age, max_age_s)
    return True, ''


class InputTrack:
    """One input for one scope. Arrivals are applied in avail_ts order once now >= avail_ts (no lookahead)."""
    __slots__ = ('row', 'pending', 'last_event', 'last_avail', 'run', 'logged', 'holes', 'first_avail', 'hist_t', 'hist_run', 'trimmed', 'logged_now', 'keep_s', 'revs')

    def __init__(self, row):
        self.row, self.pending = row, []
        self.last_event = self.last_avail = None
        self.run, self.logged = 0, 'UNKNOWN'
        self.first_avail = None
        self.holes = []                                     # (start, end): no fresh value from start (last avail + max_stale) to end (the next avail)
        self.hist_t, self.hist_run, self.trimmed = [], [], False   # applied arrivals (avail, run): a state at an earlier second uses only what was known then (STRATEGY ASK3 M1)
        self.logged_now = None
        self.keep_s = max(7200.0, 2 * row.carry_max_s, 2 * row.max_stale_s)
        self.revs = {}                                      # event_ts -> [(avail, rev)] in arrival order (GPT M3: which version was known when)

    def add(self, event_ts, avail_ts, seq, rev=0):
        x = (avail_ts, seq, event_ts, rev)
        if not self.pending or x >= self.pending[-1]:
            self.pending.append(x)                          # the usual case: arrivals in time order
        else:
            bisect.insort(self.pending, x)

    def advance(self, now):
        p = self.pending
        k = bisect.bisect_right(p, (now, float('inf')))
        for avail, _, ev, rev in p[:k]:
            self.revs.setdefault(ev, []).append((avail, rev))
            if self.last_event is not None and ev <= self.last_event:
                continue                                    # duplicate or older event: never makes the input fresher
            if self.last_avail is None or avail - self.last_avail > self.row.max_stale_s:
                if self.last_avail is not None:
                    self.holes.append((self.last_avail + self.row.max_stale_s, avail))
                self.run = 1                                # first value, or after a hole: must prove itself again
            else:
                self.run += 1
            self.last_event, self.last_avail = ev, avail
            self.hist_t.append(avail); self.hist_run.append(self.run)
            if self.first_avail is None:
                self.first_avail = avail
        del p[:k]
        if self.hist_t and self.hist_t[0] < self.hist_t[-1] - 2 * self.keep_s:     # bounded memory: keep the last keep_s seconds
            j = bisect.bisect_left(self.hist_t, self.hist_t[-1] - self.keep_s)
            del self.hist_t[:j]; del self.hist_run[:j]; self.trimmed = True
            cut = self.last_event - self.keep_s
            for e in [e for e in self.revs if e < cut]:
                del self.revs[e]

    def state(self, now):
        i = bisect.bisect_right(self.hist_t, now) - 1        # the newest arrival known at now (never one applied for a later second)
        if i < 0:
            if self.trimmed:
                raise ValueError('%s: state asked at %r, before the kept history' % (self.row.code, now))
            return 'UNKNOWN', None
        age, run = now - self.hist_t[i], self.hist_run[i]
        r = self.row
        if age <= r.max_stale_s:
            return ('FRESH' if run >= r.recover_n else 'RECOVERING'), age
        if r.carry_max_s and age <= r.carry_max_s and run >= r.recover_n:
            return 'CARRIED', age
        return 'STALE', age


class StrategyHealth:
    def __init__(self, contract, card, health_max_silence_s=10.0):
        self.contract, self.card = contract, card
        self.silence = float(health_max_silence_s)
        self.tracks, self.seq, self.last_now = {}, 0, None
        self.max_avail = None
        self.counts, self.log_lines = {}, []

    def _scope_ok(self, code, scope):
        row = self.contract.get(code)
        if row is None:
            raise ValueError('unknown input %r' % code)
        if (row.scope_kind == 'market') != (scope == 'MARKET'):
            raise ValueError('%s is a %s input; scope %r' % (code, row.scope_kind, scope))
        return row

    def observe(self, code, scope, event_ts, avail_ts, rev=0):
        """one arrival: event_ts = the second it describes, avail_ts = when the caller could first read it, rev = its revision
        (0 first; a corrected value of the same event second comes with a higher rev and never makes the input fresher)"""
        row = self._scope_ok(code, scope)
        if not (isinstance(event_ts, (int, float)) and isinstance(avail_ts, (int, float))
                and math.isfinite(event_ts) and math.isfinite(avail_ts)):
            raise ValueError('%s %s: times must be finite numbers' % (code, scope))
        if event_ts > avail_ts + FUTURE_TOL_S:              # describes a later second than it was read: a clock fault, never applied
            k = ('FUTURE_SAMPLE', code); self.counts[k] = self.counts.get(k, 0) + 1
            self.log_lines.append('%.6f\tREFUSED_SAMPLE\t%s\t%s\tFUTURE\t%.6f' % (avail_ts, code, scope, event_ts))
            return
        t = self.tracks.get((code, scope))
        if t is None:
            t = self.tracks[(code, scope)] = InputTrack(row)
        self.seq += 1
        t.add(float(event_ts), float(avail_ts), self.seq, rev)
        self.max_avail = avail_ts if self.max_avail is None else max(self.max_avail, avail_ts)

    def holes(self, code, scope, now):
        """the (start, end) intervals with no fresh value, known by now (from arrivals only; same in live and replay)"""
        self._scope_ok(code, scope)
        t = self.tracks.get((code, scope))
        if t is None:
            return ()
        t.advance(now)
        return tuple(h for h in t.holes if h[1] <= now)

    def first_seen(self, code, scope, now):
        """avail_ts of the first usable value since this process started (None before): the start of what live knows"""
        self._scope_ok(code, scope)
        t = self.tracks.get((code, scope))
        if t is None:
            return None
        t.advance(now)
        return t.first_avail

    def known_rev(self, code, scope, event_ts, now):
        """the revision of event second event_ts known at now (the newest arrived by now), None before its first arrival"""
        self._scope_ok(code, scope)
        t = self.tracks.get((code, scope))
        if t is None:
            return None
        t.advance(now)
        got = [r for a, r in t.revs.get(float(event_ts), ()) if a <= now]
        return got[-1] if got else None

    def _state3(self, code, scope, now):
        """(word, age, cause): the input's own state, made worse by any upstream input's state (cause = that upstream code)"""
        row = self._scope_ok(code, scope)
        t = self.tracks.get((code, scope))
        if t is None:
            w, age = 'UNKNOWN', None
        else:
            t.advance(now)
            w, age = t.state(now)
        cause = ''
        for u in row.upstream:
            uw = self._logged(u, 'MARKET' if self.contract[u].scope_kind == 'market' else scope, now)[0]
            if RANK[uw] > RANK[w]:
                w, cause = uw, u
        return w, age, cause

    def _logged(self, code, scope, now):
        st = self._state3(code, scope, now)
        t = self.tracks.get((code, scope))
        if t is not None and st[0] != t.logged and (t.logged_now is None or now >= t.logged_now):     # log changes in time order only
            self.log_lines.append('%.6f\tHEALTH\t%s\t%s\t%s\t%s\t%s\t%s' % (now, code, scope, t.logged, st[0],
                                                                             '' if st[1] is None else '%.6f' % st[1], st[2]))
            t.logged = st[0]; t.logged_now = now
        return st

    def state(self, code, scope, now):
        st = self._logged(code, scope, now)
        return st[0], st[1]

    def observed_states(self, now, coin=None):
        """((code, word), ...) of the card's observed inputs: logged and shown, never part of a verdict (GPT M7)"""
        return tuple((c, self.state(c, 'MARKET' if self.contract[c].scope_kind == 'market' else coin, now)[0]) for c in self.card.observed)

    def snapshot(self, now, coins=()):
        """the states at now for another reader; it must check snapshot_usable() before using it"""
        out = {}
        for code in sorted(self.contract):
            for sc in (('MARKET',) if self.contract[code].scope_kind == 'market' else tuple(coins)):
                out['%s|%s' % (code, sc)] = list(self.state(code, sc, now))
        return {'as_of': now, 'strategy': self.card.strategy, 'inputs': out}

    def verdict(self, phase, now, coin=None):
        if phase not in self.card.phases:
            raise ValueError('unknown phase %r' % phase)
        req, carry_ok = self.card.phases[phase]
        bad, degraded = [], []
        for code in req:
            scope = 'MARKET' if self.contract[code].scope_kind == 'market' else coin
            word, _, cause = self._logged(code, scope, now)
            if word in BAD or (word == 'CARRIED' and code not in carry_ok):
                bad.append('%s:%s%s' % (code, word, '(%s)' % cause if cause else ''))
            elif word == 'CARRIED':
                degraded.append('%s:CARRIED' % code)
        ages = [self.state(k[0], k[1], now)[1] for k in sorted(self.tracks)]
        ages = [a for a in ages if a is not None]
        if ages and min(ages) > self.silence:
            bad.append('HEALTH_SILENT')
        if bad:
            v = Verdict('INVALID', tuple(bad))
        elif degraded:
            v = Verdict('DEGRADED', tuple(degraded))
        else:
            return Verdict('VALID', ())
        day = time.strftime('%Y%m%d', time.gmtime(now))
        for r in v.reasons:
            k = (day, phase, r)
            self.counts[k] = self.counts.get(k, 0) + 1
        self.log_lines.append('%.6f\tVERDICT\t%s\t%s\t%s\t%s\t%s' % (now, self.card.strategy, phase, coin, v.word, ','.join(v.reasons)))
        return v
