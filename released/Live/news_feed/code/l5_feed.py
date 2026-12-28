"""l5_feed.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 5, the feed's engine: one pass (tick) polls every due source once and hands
each answer through the rules (layer 3) to the files (layer 4). Inputs are injected, so the engine has no network and no wall clock of
its own: sources = SOURCES_NEWS_V1.tsv rows; collectors = {name: callable(now_us) -> rows} (a raise = a failed poll); gate_path = the
recorder's BACKFILL_GATE file; clock() -> now in us. jitter (0 to 0.2) spreads intervals by a fraction made from the source name and its
poll count (never random()); ntp() -> offset ms (read once an hour) or None; runner(name, fn, now) -> (rows, t_back) lets the process poll
in a thread pool with a timeout (None: a direct call).
Behaviour = V1.1 news_feed.Feed (news_feed.py a4dec838a55521ad), the same steps in the same order; its counters are now a typed record
(l3_rules.SourceState). Imports layers 0, 2, 3 and 4."""
from l0_base import BODY_HINT, DAY_US, HOUR_US, SEEN_DAYS
from l2_readback import gate_reads_pause, ids_of_live, ids_of_sealed, read_list_state
from l3_rules import (SourceState, backoff_after_failure, clean, day_of, error_text, interval_us, item_id, list_rows, normal_conf,
                      normal_list, parse_published, source_status)
from l4_store import write_health, write_list_state, write_segments


class Feed:
    """one process start (see the module text)"""

    def __init__(self, root, sources, collectors, gate_path, clock, jitter=0.0, ntp=None, runner=None, log=None):
        self.root = root; self.clock = clock; self.gate_path = gate_path; self.jitter = float(jitter); self.ntp = ntp
        self.runner = runner; self.log = log or (lambda s: None)
        self.src = {s['name']: dict(s) for s in sources}
        self.order = [s['name'] for s in sources]
        self.col = dict(collectors)
        missing = [n for n in self.order if n not in self.col]
        if missing:
            raise ValueError('no collector for %s' % missing)
        self.t_start = clock()
        self.seen = {}                                                  # day -> set of ids (SEEN_DAYS + 1 days kept)
        for k in range(SEEN_DAYS + 1):
            D = day_of(self.t_start - k * DAY_US)
            ids = ids_of_sealed(root, D) | ids_of_live(root, D)
            if ids:
                self.seen[D] = ids
        self.st = {n: SourceState(last_new=self.t_start) for n in self.order}
        self.offset_ms = None; self.offset_at = None
        self.lists = {}
        for n in self.order:
            if self.src[n]['kind'] == 'list_diff':
                got = read_list_state(root, n)
                if got is not None:
                    self.lists[n] = got

    # -------------------------------------------------------------- helpers
    def _is_seen(self, iid):
        return any(iid in s for s in self.seen.values())

    def _prune(self, now):
        keep = {day_of(now - k * DAY_US) for k in range(SEEN_DAYS + 1)}
        for D in [D for D in self.seen if D not in keep]:
            del self.seen[D]

    def _interval_us(self, n):
        st = self.st[n]
        return interval_us(n, self.src[n]['poll_s'], st.polls, st.backoff, self.jitter)

    def due(self, n, now):
        st = self.st[n]
        return st.last_poll is None or (st.next_due is not None and now >= st.next_due)

    # -------------------------------------------------------------- one pass
    def tick(self):
        """polls every due source once; returns the number of new rows written"""
        now = self.clock()
        self._prune(now)
        pause = gate_reads_pause(self.gate_path)
        rows = []
        for n in self.order:
            if not self.due(n, now):
                continue
            s = self.src[n]; st = self.st[n]
            if pause and int(s.get('big', 0)):
                st.skipped += 1                                         # counted, never a failure; still due next pass
                continue
            st.polls += 1
            try:
                if self.runner is not None:
                    got, t_back = self.runner(n, self.col[n], now)
                else:
                    got = self.col[n](now); t_back = self.clock()
            except Exception as e:                                      # one source never stops the others
                t_back = self.clock()
                st.fails += 1; st.errors += 1; st.err_last = error_text(e)
                st.backoff = backoff_after_failure(st.backoff, getattr(e, 'code', None))
                st.last_poll = t_back; st.next_due = t_back + self._interval_us(n); st.rows_last = st.new_last = 0
                continue
            st.backoff = 0
            first = st.good == 0
            st.good += 1; st.fails = 0; st.last_poll = t_back; st.next_due = t_back + self._interval_us(n)
            new = self._ingest_list(n, got, t_back, first) if s['kind'] == 'list_diff' else self._ingest_items(n, got, t_back, first)
            st.rows_last = len(got or []); st.new_last = len(new)
            if new:
                st.last_new = t_back
            rows.extend(new)
        write_segments(self.root, rows)
        self._write_health(self.clock())
        return len(rows)

    def _row(self, n, iid, pub_us, conf, t_back, first, title, url, symbols, hint):
        s = self.src[n]
        return {'item_id': iid, 'source': n, 'source_kind': s['kind'], 'trust': s['trust'],
                'published_utc': '' if pub_us is None else str(pub_us), 'published_conf': conf if pub_us is not None else 'NONE',
                'known_at_utc': str(t_back), 'first_poll_after_start': '1' if first else '0', 'title': clean(title), 'url': clean(url),
                'symbols': clean(symbols), 'body_hint': clean(hint)[:BODY_HINT]}

    def _ingest_items(self, n, got, t_back, first):
        st = self.st[n]; out = []
        for r in got or []:
            title, link = clean(r.get('title')), (r.get('link') or '').strip()
            if not title and not link:
                continue                                                # torn: neither title nor link
            pub_txt = (r.get('published') or '').strip()
            iid = item_id(n, link, title, pub_txt)
            if self._is_seen(iid):
                continue
            pub = parse_published(pub_txt)
            if pub is not None and pub < t_back - SEEN_DAYS * DAY_US:
                st.old += 1
                continue
            conf = normal_conf(r.get('time_conf'))
            self.seen.setdefault(day_of(t_back), set()).add(iid)
            out.append(self._row(n, iid, pub, conf, t_back, first, title, link, r.get('symbols') or '', r.get('summary') or ''))
        return out

    def _ingest_list(self, n, got, t_back, first):
        new_list = normal_list(got)
        old = self.lists.get(n)
        out = []
        if old is not None:                                             # the first run ever writes the baseline and no rows
            for sym, title in list_rows(n, old, new_list):
                iid = item_id(n, '', title, str(t_back))
                if self._is_seen(iid):
                    continue
                self.seen.setdefault(day_of(t_back), set()).add(iid)
                out.append(self._row(n, iid, None, 'NONE', t_back, first, title, '', sym, ''))
        self.lists[n] = new_list
        write_list_state(self.root, n, t_back, new_list)
        return out

    # -------------------------------------------------------------- health (sec 6)
    def status_of(self, n, now):
        s = self.src[n]
        return source_status(s['kind'], s.get('silence_s', 0), self.st[n], now)

    def _write_health(self, now):
        if self.ntp is not None and (self.offset_at is None or now - self.offset_at >= HOUR_US):
            self.offset_at = now
            try:
                self.offset_ms = self.ntp()
            except Exception:
                self.offset_ms = None
        out = {}
        for n in self.order:
            st = self.st[n]; status, why = self.status_of(n, now)
            out[n] = {'status': status, 'reasons': why, 'last_poll_utc': st.last_poll, 'last_new_utc': st.last_new,
                      'errors': st.errors, 'fails_in_row': st.fails, 'polls': st.polls, 'polls_skipped_gate': st.skipped,
                      'old': st.old, 'rows_last': st.rows_last, 'new_last': st.new_last, 'kind': self.src[n]['kind'],
                      'trust': self.src[n]['trust']}
        h = {'written_utc': now, 'clock_offset_ms': self.offset_ms, 'started_utc': self.t_start,
             'gate': 'PAUSE' if gate_reads_pause(self.gate_path) else 'RUN', 'sources': out,
             'red': sorted(n for n in self.order if out[n]['status'] == 'RED')}
        write_health(self.root, now, h)

    def stop(self):
        pass                                                            # nothing is held open: every file is written whole
