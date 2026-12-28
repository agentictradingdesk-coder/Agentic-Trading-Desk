"""TEST2 livelayer_iface_v3 (22 Oct 2026) = v2 dcb434a2 + cfg a1_roster (a folder of ROSTER_<monday>.csv: roster(D), LAB1 13:46:26Z), cfg live
(True: the start refuses unless every live alarm is on and pinned, LAB1 MUST 13:08:07Z), cfg scout_alarms (SCOUT's folder); the oracle is
oracle_v3. v2 text: TEST2 livelayer_iface_v2 (22 Oct 2026) = v1 + LAB1 12:25:02Z Q1 / 12:29:40Z: A1 is the producer's (rows by EXCHANGE time in
(t_k - 5 s, t_k] AND received by t_k; whole dollars; EMPTY = NaN with reason); every value row carries reason and vstale (the card's own
stale, rule 16 / TRADES_HOLE) beside the feed's stale flag; numbers compared at the type lab_days stores (A1 float, PRICE tl int,
px float, n int), never by repr; liquidation rows carry the exchange strings p_s/q_s and trades px_s/qty_s. v1 text: TEST2 livelayer_iface_v1 (22 Oct 2026): THE INTERFACE THE TESTS NEED from LIVE4's live engine, written from ARCH_LIVE_LAYER_V3
716edd7fed95a3b3 BEFORE any engine code exists. A PROPOSAL for LIVE4 (owner of team/LIVELAYER/code/): the names may change on review;
the facts each test reads may not. Times are integer microseconds since the epoch (UTC); steps are global: an A1 step k has as_of
t_k = k x 5 s and holds rows whose EXCHANGE time is in (t_k - 5 s, t_k] received by t_k (the A1 producer's rule); a PRICE bin j has te = j x 3 s and holds trades whose exchange time
is in [te - 3 s, te) (the tests' planted cases never put a row exactly on an edge, so the edge convention is the producer's).

HOW A TEST FINDS THE ENGINE: env LIVELAYER_ENGINE=<path to a .py file> exposing make_engine(cfg) -> Engine. Unset: the tests run on
TEST2's ORACLE (oracle_v1.py, the document read as code), which proves the test itself: its control must PASS and its mutants FAIL.

cfg (dict): coins [str]; w_us {'trade': int, 'liq': int} (the wait after a step's end, V3 s3.2); c0_mode 'tl' (a close known at its last
  trade time, the c22 driver's t3 convention: replay) or 'visible' (known at te + w: live); c22 the frozen c22 import root (C0 by sha);
  a02 [(tag, G, D, Q_s)] both settings; start_us (the engine's first instant; the A01 chain starts there, V3 s2 G4: D-1 00:00).

Engine (the methods the tests call):
  feed(stream, rows, watermark_us)  stream 'trade' | 'liq'; rows = dicts:
        trade: coin, id, t_ex_us, t_recv_us, px, qty, px_s, qty_s, buyer_maker (bool)
        liq:   coin, t_ex_us, t_recv_us, side ('SELL' = a long forced to sell = A1.S01; 'BUY' = a short forced = A1.S02), p, ap, q, z,
               p_s, ap_s, q_s, z_s (the exchange's strings)
               (the planted cases keep p == ap and q == z, so any of the producer's USD choices gives the same number)
        watermark_us: the stream is complete for key times < watermark_us (the follower's position, V3 s3.1; behind = STALE)
  advance(now_us)       compute and WRITE every step whose close time (step end + w) <= now_us, AS USED (V3 s3.4), then the alarms
  values()              [dict(code, coin, k, as_of_us, v, known_at_us, stale, reason, vstale)]  code 'PRICE' (v = (tl_us, px, n)) | 'A1.S01' | 'A1.S02'
  fires()               [dict(alarm 'C0'|'A01'|'A02', card sha16, setting, coin, side, as_of_us, t_ex_input_us, input_complete_us,
                         compute_us, write_us, n_rows, onset_k)]  (V3 s3.6)
  late()                [dict(code, coin, k, v, known_at_us)]  (V3 s3.4: a corrected value is a second row, the first never changes)
  checkpoint() -> bytes; restore(bytes) (V3 s3.7)
  restart_from_record(record_rows, now_us)  a NEW engine warm-started from the record (A01: the last 6 h + the chain from D-1 00:00)
  seal(day, root) -> {part: sha16}  (V3 s3.8: PRICE, A1, ALARM_LIVE, LATE, METRICS_LIVE; lab3.write in the real engine)
  state_size() -> {name: entries}  (V3 s6.2: every ring bounded)
  blocks() -> [dict(code, step_s, kind, dtype, inputs, card)]  (V3 s1: CATALOG_V1 is generated from the blocks)
"""
import importlib.util, os


def load_engine(mutant=None):
    """LIVE4's engine if LIVELAYER_ENGINE names one, else TEST2's oracle (with a mutant switch for the test's own proof)"""
    path = os.environ.get('LIVELAYER_ENGINE')
    if path and mutant is None:
        sp = importlib.util.spec_from_file_location('livelayer_engine', path); m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m.make_engine, 'ENGINE %s' % os.path.basename(path)
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import oracle_v3 as m
    return (lambda cfg: m.Engine(cfg, mutant=mutant)), ('ORACLE' if mutant is None else 'ORACLE+MUTANT %s' % mutant)
