"""feed_v16_pollers (team/FEED, TEST build of FEED_SCOPE_ARCH_V1_6 d033fe8e, D5 and 2.3; 26 Oct 2026).

The S11-S13 ratio pollers. RatioPoller is a twin of the signed feed_v2_main.Poller (same in-flight rule, same row fields, kind 'ls' on the
ONE signed REST lane and its weight budget), with one change: answers are parsed by feed_v16_blocks_ratios.parse_for_request, so the S13
symbol comes from the request and a wrong-symbol S11/S12 row is counted and dropped, never stored. The signed main is not imported (it pulls
the writer); wiring into a recorder twin happens only after sign-off and the owner's install.
Pacing (V1_6 2.3): Binance limits /futures/data/* per IP (1000 requests per 5 minutes, docs). data_requests_per_5m() counts ours, the
signed topLongShort poller included; check_budget refuses a plan above DATA_CAP_5M (half the venue limit, the other half is headroom)."""
import collections
import feed_v16_blocks_ratios as R
B = R.B

DATA_LIMIT_5M = 1000
DATA_CAP_5M = 500


class RatioPoller(object):
    def __init__(self, lane, put, stream, period_s, meta_cols):
        if stream not in R.STREAMS: raise KeyError(stream)
        self.lane = lane; self.put = put; self.kind = 'ls'; self.stream = stream; self.path_fmt = R.PATHS[stream]; self.period_s = period_s
        self.meta_cols = meta_cols                      # feed_v2_rest.meta_cols in the recorder; injected so tests need no network module
        self.inflight = set(); self.next_at = 0.0; self.stats = collections.Counter()

    def due(self, now, symbols):
        if now < self.next_at: return
        self.next_at = now + self.period_s
        for s in symbols:
            if s in self.inflight: self.stats['skipped_inflight'] += 1; continue
            self.inflight.add(s); self.lane.submit(self.kind, self.path_fmt % s, self._answer(s))

    def _answer(self, sym):
        def cb(status, body, meta):
            self.inflight.discard(sym)
            if status != 200: self.stats['http_%s' % status] += 1; return
            try: rows = R.parse_for_request(self.stream, body, sym)
            except (B.ParseError, KeyError, TypeError, ValueError): self.stats['parse_error'] += 1; return
            for r in rows:
                r.update({'src': 'rest_poll', 'conn': 'REST', 'raw': body.encode() if isinstance(body, str) else body}); r.update(self.meta_cols(meta))
                self.put(self.stream, r); self.stats['rows'] += 1
        return cb


def make_ratio_pollers(lane, put, settings, meta_cols):
    p = settings.get('ratio_period_s', settings['ls_period_s'])
    return [RatioPoller(lane, put, s, p, meta_cols) for s in R.STREAMS]


def data_requests_per_5m(n_symbols, ls_period_s, ratio_period_s, n_ratio_streams=len(R.STREAMS)):
    """requests to /futures/data/* in 5 minutes: the signed topLongShort poller plus the ratio pollers, one per symbol per period."""
    return n_symbols * (300.0 / ls_period_s + n_ratio_streams * 300.0 / ratio_period_s)


def check_budget(n_symbols, ls_period_s, ratio_period_s):
    n = data_requests_per_5m(n_symbols, ls_period_s, ratio_period_s)
    if n > DATA_CAP_5M: raise ValueError('ratio plan %.0f requests per 5 min over cap %d (venue limit %d)' % (n, DATA_CAP_5M, DATA_LIMIT_5M))
    return n
