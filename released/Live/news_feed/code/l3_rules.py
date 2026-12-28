"""l3_rules.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 3, every rule of the feed as a pure function (no file, no network, no clock):
text folding, the item identity (sec 4), the source's time (sec 1.3), the list diff (sec 3), the poll interval and backoff (sec 2), and
the health of a source (sec 6). The per-source counters are one typed record (SourceState). Imports layer 0 only.
Each function is the V1.1 function of the same name with the same body (news_feed.py a4dec838a55521ad; fold from news_core_v2.py
6f01a6ebfaf0328d): ARCHITECTURE.md section 6.3 names each quantity once."""
import dataclasses
import datetime
import urllib.parse

from l0_base import (BACKOFF_CODES, BACKOFF_MAX_S, BACKOFF_STEPS_MAX, CONFS, FAILS_RED, HOUR_US, TRACKING, US, UTC, sha16)


# ------------------------------------------------------------------ text
def fold(s):
    """spaces folded: one line, single spaces (was news_core_v2.fold)"""
    return ' '.join((s or '').split())


def clean(v):
    """one line, no tab: every value a row carries (titles, links, hints)"""
    return fold(str(v if v is not None else '')).replace('\t', ' ')


# ------------------------------------------------------------------ time
def day_of(t_us):
    return int(datetime.datetime.fromtimestamp(t_us // US, UTC).strftime('%Y%m%d'))


def hms_of(t_us):
    return datetime.datetime.fromtimestamp(t_us // US, UTC).strftime('%H%M%S')


def hour_of(t_us):
    return datetime.datetime.fromtimestamp(t_us // US, UTC).strftime('%H')


def parse_published(s):
    """the source's time text -> integer microseconds UTC, or None (no time, or a text we cannot read)"""
    s = (s or '').strip()
    if not s:
        return None
    for fmt in ('%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%dT%H:%M:%S.%fZ', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
        try:
            return int(datetime.datetime.strptime(s, fmt).replace(tzinfo=UTC).timestamp() * US)
        except ValueError:
            pass
    try:
        d = datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))
        if d.tzinfo is None:
            d = d.replace(tzinfo=UTC)
        return int(d.timestamp() * US)
    except ValueError:
        return None


def normal_conf(c):
    """the collector's time confidence -> one of CONFS (PUBLISHER when missing or unknown)"""
    c = c or 'PUBLISHER'
    return c if c in CONFS else 'PUBLISHER'


# ------------------------------------------------------------------ identity (sec 4)
def canonical_link(url):
    """sec 4: host lower-cased, tracking parameters (utm_*, ref, fbclid) dropped, trailing slash dropped"""
    u = (url or '').strip()
    if not u:
        return ''
    p = urllib.parse.urlsplit(u)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if not TRACKING.match(k)]
    path = p.path.rstrip('/')
    return urllib.parse.urlunsplit((p.scheme.lower(), p.netloc.lower(), path, urllib.parse.urlencode(q), p.fragment))


def item_id(source, link, title, published):
    """sec 4: sha16(source + canonical link); no link: sha16(source + folded title + published)"""
    c = canonical_link(link)
    return sha16(source + c) if c else sha16(source + fold(title) + (published or ''))


# ------------------------------------------------------------------ list diffs (sec 3)
def list_rows(source, old, new):
    """[(symbol, title)] one per changed field, for EVERY symbol, in symbol then field order; a new symbol: 'listed: none -> listed', a gone
    one: 'listed: listed -> none'"""
    out = []
    for s in sorted(set(old) | set(new)):
        if s not in old:
            out.append((s, '%s %s listed: none -> listed' % (source, s)))
        elif s not in new:
            out.append((s, '%s %s listed: listed -> none' % (source, s)))
        else:
            a, b = old[s] or {}, new[s] or {}
            for k in sorted(set(a) | set(b)):
                va, vb = a.get(k, 'none'), b.get(k, 'none')
                if va != vb:
                    out.append((s, '%s %s %s: %s -> %s' % (source, s, k, va, vb)))
    return out


def normal_list(got):
    """a list collector's answer -> {symbol: {field: value}} with text keys (the form kept in state/lists)"""
    return {str(sym): {str(f): val for f, val in (fields or {}).items()} for sym, fields in (got or {}).items()}


# ------------------------------------------------------------------ the counters of one source since this process started
@dataclasses.dataclass
class SourceState:
    last_new: int                          # last new row (the process start before any), us UTC
    polls: int = 0                         # polls since start (skipped ones not counted)
    good: int = 0                          # polls that answered
    fails: int = 0                         # failed polls in a row now
    errors: int = 0                        # failed polls since start
    last_poll: int | None = None           # last answer or failure, us UTC
    next_due: int | None = None            # the next poll, us UTC
    old: int = 0                           # items older than SEEN_DAYS at first sight: counted, not written
    skipped: int = 0                       # big list polls skipped while the gate read PAUSE
    rows_last: int = 0                     # rows (or list symbols) in the last good answer
    new_last: int = 0                      # new rows from the last poll
    err_last: str = ''                     # the last error, in words
    backoff: int = 0                       # backoff steps now (0: none)


# ------------------------------------------------------------------ poll interval and backoff (sec 2)
def interval_us(name, poll_s, polls, backoff, jitter):
    """the wait before the next poll: poll_s doubled per backoff step (at most BACKOFF_MAX_S), spread by jitter (0 to 0.2) times a
    fraction made from the source name and its poll count (never random())"""
    iv = poll_s
    if backoff:
        iv = min(BACKOFF_MAX_S, iv * (2 ** backoff))
    if jitter:
        frac = int(sha16('%s:%d' % (name, polls)), 16) / float(16 ** 16)
        iv = iv * (1.0 + jitter * frac)
    return int(iv * US)


def backoff_after_failure(backoff, code):
    """one step more (at most BACKOFF_STEPS_MAX) on 429 or 5xx; any other failure resets it"""
    return min(backoff + 1, BACKOFF_STEPS_MAX) if code in BACKOFF_CODES else 0


def error_text(e):
    return '%s: %s' % (type(e).__name__, str(e)[:120])


# ------------------------------------------------------------------ health of a source (sec 6)
def source_status(kind, silence_s, st, now):
    """-> (GREEN | AMBER | RED, reasons): AMBER after 1 failed poll; RED after FAILS_RED in a row, a list source after any failed poll,
    or no new item for longer than its silence bar"""
    why = []
    if kind == 'list_diff' and st.fails >= 1:
        why.append('list poll failed: %s' % st.err_last)
    elif st.fails >= FAILS_RED:
        why.append('%d polls failed in a row: %s' % (st.fails, st.err_last))
    bar = int(silence_s or 0)
    if bar > 0 and now - st.last_new > bar * US:
        why.append('no new item for %.1f h (bar %.0f h)' % ((now - st.last_new) / HOUR_US, bar / 3600.0))
    if why:
        return 'RED', why
    if st.fails >= 1:
        return 'AMBER', ['%d failed poll(s): %s' % (st.fails, st.err_last)]
    return 'GREEN', []
