"""feed_v16_final (team/FEED, FEED V1_7 TEST build, 26 Oct 2026; FEED_SCOPE_ARCH_V1_7 s3.4, B02; V1.7: late-window deadline): FINAL_INPUTS registry, the deadline,
the FINAL decision per venue hour, the immutable FINAL snapshot and the grade query. Pure functions on a plain state; the caller (the
sealer / refill lanes) supplies the state and writes markers. Stdlib only.
State of one venue hour: {'seal_valid': bool, 'late_window_closed': bool, 'inputs': {name: ('DONE'|'OPEN'|'UNFILLABLE', reason or '')}}.
An input not in the state has nothing missing and counts as DONE."""
import csv, hashlib, os

VENUES = ('binance', 'hl', 'deribit')
LATE_WINDOW_DEADLINE = 'late_window_deadline'      # V1.7 B02 (FINAL_INPUTS_V2.tsv)


class FinalRefused(Exception):
    def __init__(self, code, detail=''):
        Exception.__init__(self, '%s: %s' % (code, detail)); self.code = code


def load_registry(path):
    reg = {}
    with open(path, newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['venue'] not in VENUES + ('all',):
                raise FinalRefused('BAD_REGISTRY_VENUE', r['venue'])
            if r['venue'] == 'all':
                continue
            if r['input'] in reg.get(r['venue'], {}):
                raise FinalRefused('BAD_REGISTRY_DUPLICATE', r['input'])
            reg.setdefault(r['venue'], {})[r['input']] = (tuple(x for x in r['unfillable_reasons'].split(',') if x != '-'),
                                                           r['deadline_reason'])
    return reg


def deadline_ns(source_day_midnight_ns, deadline_hour=18):
    """source day D -> D+1 18:00Z (final_deadline_utc setting)."""
    return source_day_midnight_ns + 86400 * 10**9 + deadline_hour * 3600 * 10**9


def apply_deadline(reg, venue, state, now_ns, dl_ns):
    """at or after the deadline every OPEN input becomes UNFILLABLE with its deadline reason. Returns a new state."""
    inputs = dict(state.get('inputs', {}))
    for name, (st, why) in list(inputs.items()):
        if name not in reg[venue]:
            raise FinalRefused('INPUT_NOT_IN_REGISTRY', name)
        if st == 'UNFILLABLE' and why not in reg[venue][name][0] + (reg[venue][name][1],):
            raise FinalRefused('BAD_REASON', '%s %s' % (name, why))
        if st == 'OPEN' and now_ns >= dl_ns:
            inputs[name] = ('UNFILLABLE', reg[venue][name][1])
    out = dict(state); out['inputs'] = inputs
    return out


def final_decision(reg, venue, state, now_ns, dl_ns):
    """-> ('FINAL', state_after_deadline) or ('WAIT', [what is open]) or ('NO_FINAL', [reason]) (invalid seal: never FINAL)."""
    if not state.get('seal_valid'):
        return 'NO_FINAL', ['seal_not_valid']
    s = apply_deadline(reg, venue, state, now_ns, dl_ns)
    open_ = sorted(n for n, (st, _) in s['inputs'].items() if st == 'OPEN')
    if s.get('late_window_closed'):
        s['late_window'] = ('DONE', '')
    elif now_ns >= dl_ns:                                   # V1.7 B02: the late window has its own deadline transition
        s['late_window'] = ('UNFILLABLE', LATE_WINDOW_DEADLINE)   # H's verified snapshot is frozen; the missing H+2 coverage is recorded
    else:
        open_.insert(0, 'late_window')
    return ('WAIT', open_) if open_ else ('FINAL', s)


def all_venue_final(venue_markers):
    """HOUR_FINAL_<H>.ok only when every venue has its marker."""
    return all(venue_markers.get(v) for v in VENUES)


def snapshot_sha16(parts):
    """parts: [(relative_name, sha16)], main + .late.<n> + .refill.<n>; order-free, exact."""
    h = hashlib.sha256()
    for name, sha in sorted(parts):
        h.update(('%s\t%s\n' % (name, sha)).encode())
    return h.hexdigest()[:16]


def classify_arrival(final_written, part_name):
    """a part arriving after HOUR_FINAL is LATE_SOURCE (kept on its own, never in the snapshot)."""
    return 'LATE_SOURCE' if final_written else 'IN_HOUR'


def grade_known_at(markers, venue, known_by_ns):
    """GRADE_KNOWN_AT: markers = {'SEALED': written_at_ns or None, 'FINAL': written_at_ns or None} for that venue hour.
    Returns 'FINAL', 'PROVISIONAL' or 'NOT_KNOWN_AT' (strict marker time; never used to rebuild a value)."""
    if markers.get('FINAL') is not None and markers['FINAL'] <= known_by_ns:
        return 'FINAL'
    if markers.get('SEALED') is not None and markers['SEALED'] <= known_by_ns:
        return 'PROVISIONAL'
    return 'NOT_KNOWN_AT'
