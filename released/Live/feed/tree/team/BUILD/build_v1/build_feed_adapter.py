"""build_feed_adapter: binds the daily build to the feed's TEST code (FEED V1_7 443c55ed, R/team/FEED/code_v17_test) instead of fixtures.
V1.7 N01: the one reader signature read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None,
grade=None, window=None), called by keyword only; feed_known_ns = first_declared_ns is the clock RECONSTRUCT cuts on (a row declared
after the cutoff is not returned even if it was received before it).
BUILD V1.6 sections 4.1 (COINLIST), 6.2 and 6.6 (feed markers, hour_grade), 6.9 (RECV_P99 per step). TEST mode: reads only, never
writes into the feed root.

What it binds:
  marks_view(view_dir, days)          feed markers -> the planner's flat marks dir (empty files named by the shared contract)
  hour_grade(hour, venue)             (grade, manifest_sha16). FINAL: the HOUR_FINAL snapshot sha16 (feed final_marker, its parts
                                      checked). PROVISIONAL: the feed's snapshot_sha16 over the MANIFEST rows a PROVISIONAL build reads
                                      (main and .late, no .refill). Equal only when FINAL added nothing, which is what can_promote needs.
  read(hour, venue, stream, mode, ...) feed_v16_read.read_hour (V1.7 signature), Typed answers turned into Refused codes
  recv_for(hour_label)                RECV_P99_<H-1> parsed by build_clock.parse_recv_p99, ready for wait_for / block_wait
  coinlist(t_ns)                      every COINLIST_<Monday>.tsv through admit_coinlist, the governing one at t_ns, or COINLIST_MISSING

Not bound here (stated, not guessed): late_before_seal (the feed has no LATE_BEFORE_SEAL count yet: Refused NOT_WIRED), producers and
run_producer (eligibility and producer classes, on hold), commit (the shared run check).

Legacy feed: today's sealer writes only SEALED_<H>.ok, for the venue group of its root. marks_view maps it to SEALED_<H>.<venue>.ok
only for the venue named in legacy_venue (an explicit setting, never inferred). Hours sealed before V1_6 have no feed_known_ns, so a
RECONSTRUCT read is refused NO_AVAILABILITY_CLOCK; they can only be built MODELLED.

feed_v16_read needs pyarrow, so it is imported only when a read or a grade needs it. Stdlib otherwise.
"""
import os
import sys

from build_clock import Refused, parse_recv_p99
import build_names as bn

FEED_TEST_CODE = os.environ.get("FEED_TEST_CODE", "")


def _feed_import(name):
    if FEED_TEST_CODE and FEED_TEST_CODE not in sys.path:
        sys.path.insert(0, FEED_TEST_CODE)
    try:
        return __import__(name)
    except ImportError as e:
        raise Refused("FEED_CODE_UNAVAILABLE", f"{name}: {e}")


class FeedSource:
    """One feed root per venue group. roots: {venue: feed root}. health_dir and coinlist_dir default to <root>/health and the
    LAYERS roster folder given by the caller."""

    def __init__(self, roots, legacy_venue=None, health_dir=None, coinlist_dir=None, keep_list=(), removals=(), limits=None):
        for v in roots:
            if v not in bn.VENUES:
                raise Refused("BAD_VENUE", v)
        if legacy_venue is not None and legacy_venue not in roots:
            raise Refused("BAD_LEGACY_VENUE", str(legacy_venue))
        self.roots = dict(roots)
        self.legacy_venue = legacy_venue
        self.health_dir = health_dir
        self.coinlist_dir = coinlist_dir
        self.keep_list = tuple(keep_list)
        self.removals = tuple(removals)
        self.limits = limits

    # ------------------------------------------------------------ markers

    def _sealed_dir(self, venue, day):
        return os.path.join(self.roots[venue], "sealed", f"day={day}")

    def _marker(self, venue, kind, label):
        """the venue marker if the V1_6 feed wrote it, else the legacy all-venue marker for legacy_venue only."""
        d = self._sealed_dir(venue, label[:8])
        p = os.path.join(d, f"{kind}_{label}.{venue}.ok")
        if os.path.isfile(p):
            return p
        if venue == self.legacy_venue:
            p = os.path.join(d, f"{kind}_{label}.ok")
            if os.path.isfile(p):
                return p
        return None

    def marks_view(self, view_dir, days):
        """write empty planner marks for every feed marker of the given days. Returns the names written."""
        os.makedirs(view_dir, exist_ok=True)
        out = []
        for day in days:
            bn.check_day(day)
            for v in self.roots:
                for h in range(24):
                    label = f"{day}{h:02d}"
                    for kind in ("SEALED", "HOUR_FINAL"):
                        if self._marker(v, kind, label):
                            out.append(bn.feed_mark(kind, label, v))
            if all(self._day_final(v, day) for v in self.roots):
                out.append(bn.feed_mark("DAY_FINAL", day, None))
        for name in out:
            p = os.path.join(view_dir, name)
            if not os.path.exists(p):
                open(p, "w").close()
        return out

    def _day_final(self, venue, day):
        d = self._sealed_dir(venue, day)
        return os.path.isfile(os.path.join(d, f"DAY_FINAL_{day}.{venue}.ok")) or (
            venue == self.legacy_venue and os.path.isfile(os.path.join(d, f"DAY_FINAL_{day}.ok")))

    # ------------------------------------------------------------ grade and reads

    def streams_of(self, venue, hour):
        """stream names listed in the MANIFEST of the hour's day (and the next day's, for late files of hour 23)."""
        bn.check_hour_label(hour)
        root = self.roots[venue]
        found = set()
        for day in (hour[:8], bn.next_day(hour[:8])):
            p = os.path.join(root, "sealed", f"day={day}", "MANIFEST.tsv")
            if not os.path.isfile(p):
                continue
            with open(p, encoding="utf-8") as f:
                head = f.readline().rstrip("\n").split("\t")
                if "stream" not in head or "file" not in head:
                    raise Refused("FEED_MANIFEST_BAD_HEADER", p)
                si, fi = head.index("stream"), head.index("file")
                for line in f:
                    r = line.rstrip("\n").split("\t")
                    if len(r) == len(head) and r[fi].startswith(f"day={hour[:8]}/") and \
                            r[fi].split("/")[-1].startswith(f"hour={hour[8:]}."):
                        found.add(r[si])
        return sorted(found)

    def hour_grade(self, hour, venue):
        """(grade, manifest_sha16). FINAL on HOUR_FINAL, PROVISIONAL on SEALED, else Refused NOT_SEALED. The sha16 is the feed's
        snapshot_sha16 over (file, sha16) of every MANIFEST row of every stream of the hour, so a refill or late part changes it."""
        if venue not in self.roots:
            raise Refused("VENUE_NOT_READ", venue)
        if self._marker(venue, "HOUR_FINAL", hour):
            grade = "FINAL"
        elif self._marker(venue, "SEALED", hour):
            grade = "PROVISIONAL"
        else:
            raise Refused("NOT_SEALED", f"{hour}.{venue}")
        R = _feed_import("feed_v16_read")
        F = _feed_import("feed_v16_final")
        if grade == "FINAL":
            fin = R.final_marker(self.roots[venue], hour)
            if fin is None:
                raise Refused("FINAL_MARKER_UNREADABLE", f"{hour}.{venue}")
            return grade, F.snapshot_sha16(sorted(fin[1].items()))
        parts = []
        for s in self.streams_of(venue, hour):
            parts += [(r["file"], r["sha16"]) for r in R.manifest_rows(self.roots[venue], hour, s)
                      if ".refill" not in r["file"].split("/")[-1]]
        if not parts:
            raise Refused("FEED_MANIFEST_EMPTY", f"{hour}.{venue}")
        return grade, F.snapshot_sha16(parts)

    def read(self, hour, venue, stream, mode, cutoff_ns=None, coins=None, columns=None, grade=None, window=None):
        """(header, table) through the one V1.7 signature, by keyword. A typed answer (NOT_SEALED, NOT_KNOWN_AT, NOT_FINAL,
        OUTSIDE_WINDOW, NO_AVAILABILITY_CLOCK) is Refused with its code; a feed integrity error is Refused FEED_INTEGRITY.
        GRADE_KNOWN_AT returns ('GRADE', code) instead, since its answer is a grade, not rows."""
        R = _feed_import("feed_v16_read")
        try:
            got = R.read_hour(self.roots[venue], hour, stream, coins=coins, columns=columns, mode=mode, cutoff_ns=cutoff_ns,
                              grade=grade, window=window)
        except R.FeedIntegrityError as e:
            raise Refused("FEED_INTEGRITY", str(e))
        if isinstance(got, R.Typed):
            if mode == "GRADE_KNOWN_AT" and got.code in ("FINAL", "PROVISIONAL"):
                return "GRADE", got.code
            raise Refused(got.code, f"{hour}.{venue}.{stream} {got.detail}".strip())
        return got

    def late_before_seal(self, hour, venue):
        raise Refused("NOT_WIRED", "late_before_seal: the feed has no LATE_BEFORE_SEAL count yet")

    # ------------------------------------------------------------ RECV_P99

    def recv_for(self, hour_label):
        """the RecvP99 the steps of hour_label wait on: RECV_P99_<H-1>. None when absent (wait_for then gives w_cap)."""
        if self.health_dir is None:
            raise Refused("NO_HEALTH_DIR")
        idx = bn.hour_index(hour_label)
        prev = bn.hour_label(idx - 1)
        tp = os.path.join(self.health_dir, f"RECV_P99_{prev}.tsv")
        okp = tp[:-4] + ".ok"
        if not (os.path.isfile(tp) and os.path.isfile(okp)):
            return None
        with open(tp, "rb") as f:
            raw = f.read()
        with open(okp, encoding="utf-8") as f:
            ok = f.read()
        return parse_recv_p99(idx - 1, raw, ok)

    # ------------------------------------------------------------ COINLIST

    def coinlist(self, t_ns):
        """(rows used by build and live, coinlist_sha16, refused list). Every COINLIST_<Monday>.tsv is admitted by the feed's own
        admit_coinlist; a refused list is never used; none governing at t_ns is Refused COINLIST_MISSING."""
        if self.coinlist_dir is None:
            raise Refused("NO_COINLIST_DIR")
        C = _feed_import("feed_v16_coinlist")
        admitted, refused = [], []
        for name in sorted(os.listdir(self.coinlist_dir)):
            if not (name.startswith("COINLIST_") and name.endswith(".tsv")):
                continue
            p = os.path.join(self.coinlist_dir, name)
            if not os.path.isfile(p[:-4] + ".ok"):
                refused.append((name, "NO_OK"))
                continue
            try:
                admitted.append(C.admit_coinlist(p, self.keep_list, self.removals, self.limits))
            except C.CoinlistRefused as e:
                refused.append((name, getattr(e, "code", str(e))))
        a = C.governing(admitted, t_ns)
        if a is None:
            raise Refused("COINLIST_MISSING", f"no admitted list at {t_ns}; refused {refused}")
        return C.used_by_build_and_live(a), a.sha16, refused
