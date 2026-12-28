"""build_runner: the main runner of the next live_inputs edition, made from the released ll_inputs_run_v5.py.

Usage: python -B build_runner.py RELEASED_RUNNER NEW_FILE
Each change is one exact old text and its new text. An old text not found exactly once refuses the whole build: the
released file is another one than these changes were written for. The released file is only read.
The new runner reads its settings row from settings/data/JUMP_V1.parquet of the edition, beside ROOTS.tsv.
Exit 0 = written, 2 = REFUSED and nothing written.
"""
import os
import sys

IMPORTS = (
    "import ll_roster_v1 as RO, ll_ownday_v2 as OD, ll_warm_v1 as W\n",
    "import ll_roster_v1 as RO, ll_ownday_v2 as OD, ll_warm_v1 as W\n"
    "import ll_warm_v2 as W2, live_inputs_backlog_jump as J                    # the backlog jump and the two start limits\n",
)
WARM = (
    "warm = W.Warm(state_dir, 'main', VERSION, float(os.environ.get('LL_SLOT_S') or 60), "
    "int(os.environ.get('LL_MAX_GAP_S') or 120), int(os.environ.get('LL_PLANNED_GAP_S') or 7200))\n",
    "JS = J.read_settings(os.path.join(os.path.dirname(here), 'settings', 'data', 'JUMP_V1.parquet'), 'main'); "
    "JN = JS['n_minutes']\n"
    "warm = W2.WarmTwoLimits(state_dir, 'main', VERSION, slot_max_age_s=JS['slot_max_age_s'], "
    "short_stop_s=JS['short_stop_s'], slot_s=float(os.environ.get('LL_SLOT_S') or 60), "
    "planned_gap_s=int(os.environ.get('LL_PLANNED_GAP_S') or 7200))\n",
)
DEPTH_SLOT = (
    "int(DEPTH_S) + warm.max_gap_s",
    "W2.depth_limit_s(depth_s=int(DEPTH_S), short_stop_s=JS['short_stop_s'], slot_max_age_s=JS['slot_max_age_s'])",
)
# The tick lines, as released. They move into one function, so a skipped and a published minute go through the same text.
TICK_LINES = """\
    for x in list(live.values()) + list(hll.values()) + list(books.values()):
        x.trim(D, u)
    b = time.perf_counter(); g3 = E3._run(D, [u], '', '', forensics, 1, None); c_ = time.perf_counter(); g2 = E2._run(D, [u], ro, '', '', '', 1, None)[0]; d_ = time.perf_counter()
    bl, bst = book_tick(u); e_ = time.perf_counter(); tl = tl_tick(u); f_ = time.perf_counter()
    h_ = time.perf_counter(); fl = c1_fine(u); cl, c1r = c1_tick(u); gnext = u + 5_000_000; i_ = time.perf_counter(); c2l = c2_lines(c1r, u) + c5_lines(c1r, u); j_ = time.perf_counter(); nd = feed_depth(); k_ = time.perf_counter(); d3l = d3_tick(u); l_ = time.perf_counter(); e1l = e1_tick(u); n_ = time.perf_counter(); rxl = retx_tick(u, c1r); o_ = time.perf_counter(); c4l = c4_lines(u); o2_ = time.perf_counter(); lines = list(bl) + tl + fl + cl + c2l + d3l + e1l + rxl + c4l
    m_ = E2.market_row(u, [(c, mk[0]) for c, o, mk, f in g2]); lines.append(('E2.S07', 'MARKET', m_[0]))
    for sid_ in E3.WIN:
        lines.append(('E3.' + sid_, 'MARKET', E3.market_row(u, [(c, sp_[sid_][0]) for c, r_, sp_, f in g3[1]])[0]))
    for c, o, mk, f in g2:
        for s, rr in o.items():
            r = rr[0]; lines.append(('E2.' + s, c, r))
    for c, o, sp, f in g3[1]:
        for s, rr in o.items():
            lines.append(('E3.' + s, c, rr[0]))
    ctx_put(lines); p_ = time.perf_counter()
    for code_, v_, rs_ in ctx.step((u - d0) // MIN):
        lines.append((code_, 'MARKET', ('MARKET', u, None if v_ is None else (v_ if isinstance(v_, str) else repr(v_)), u, False, rs_, '')))
    q_ = time.perf_counter()
    print('ctx', ctx.ms, flush=True)
    NTK[0] += 1
    if TR and NTK[0] == 5:
        TS[0] = tracemalloc.take_snapshot(); print('trace base at tick 5, footprint', subprocess_fp(), flush=True)
    if TR and NTK[0] % 20 == 5 and NTK[0] > 5:
        s2 = tracemalloc.take_snapshot(); print('trace tick %d footprint %s' % (NTK[0], subprocess_fp()), flush=True)
        for st in s2.compare_to(TS[0], 'traceback')[:12]:
            print('GROW %+.1f MB %d blocks' % (st.size_diff / 2**20, st.count_diff), ' | '.join('%s:%d' % (f.filename.split('/')[-1], f.lineno) for f in st.traceback), flush=True)
        del s2
    if os.environ.get('LL_COUNTS') and NTK[0] % 10 == 1:
        print('COUNTS tick %d footprint %s' % (NTK[0], subprocess_fp()), counts(), flush=True)
    if NTK[0] % 15 == 5:
        sizes('tick %d' % NTK[0]); print('footprint', subprocess_fp(), flush=True)
"""
TICK = (TICK_LINES, "    tick_lines(u)\n")
START = (
    """\
import ll_selffill_v2 as SF                                              # V0_14_1: the restart self-fill (at most 6 h back, within the day)
SF_LAST = SF.last_published(out, D)
if SF_LAST is not None and SF_LAST >= max(d0, now() - 6 * 3600 * 1_000_000) and SF_LAST + MIN < nextm:
    print('SELF-FILL main: missed minutes %s to %s ticked now (known late)' % (time.strftime('%H:%M', time.gmtime((SF_LAST + MIN) / 1e6)), time.strftime('%H:%M', time.gmtime((nextm - MIN) / 1e6))), flush=True)
    nextm = SF_LAST + MIN
if SF_LAST is not None and SF_LAST >= d0 and nextm <= SF_LAST:                       # V0_14_5: never a minute this runner already published
    print('SELF-FILL floor: the loop starts at %s (minute %s already published)' % (time.strftime('%H:%M', time.gmtime((SF_LAST + MIN) / 1e6)), time.strftime('%H:%M', time.gmtime(SF_LAST / 1e6))), flush=True)
    nextm = SF_LAST + MIN
""",
    """\
SF_LAST, SK_LAST = J.newest_published(out, now()), J.newest_skipped(out, now())   # the minute after the later of the two is due; the rule, asked in the loop, skips the old ones
if SF_LAST is not None or SK_LAST is not None:
    nextm = J.first_due(SF_LAST, SK_LAST)
FED_ = LASTU[0] if LASTU[0] is not None else hl[0]                        # the last minute the state holds
if gnext > nextm or (FED_ is not None and FED_ + MIN < nextm and gnext >= d0 + 86_400_000_000):
    gnext = nextm                                                        # no 5 s moment rolls the day before the old day's skipped minutes are fed
JUMP = [False]; SKQ = []; GAP = [True]
def mark_skipped(minutes, why):
    \"\"\"the skipped minutes to SKIPPED_<HH>.parquet; a write that fails is named and tried again at the next turn, the loop goes on\"\"\"
    if minutes:
        SKQ.append((minutes, now(), why))
    while SKQ:
        try:
            J.write_skipped(out, *SKQ[0])
        except (OSError, ValueError) as e_:
            print('SKIPPED not written, tried again at the next turn: %r' % e_, flush=True); break
        SKQ.pop(0)
def tick_lines(u):
    \"\"\"one minute ticked into the state and its lines made, nothing written: the one text a skipped and a published minute go through\"\"\"
    global gnext, lines, nd, b, c_, d_, e_, f_, h_, i_, j_, k_, l_, n_, o_, o2_, p_, q_
""" + TICK_LINES + """\
def feed_skipped(lo, hi, first):
    \"\"\"the minutes lo to before hi ticked oldest first, each with its own day step and trim, nothing published; LASTU after each, so a slot written in between is whole. first: C4's samples and RETX's open minutes before lo, as the released first tick; last the 5 s tops before hi\"\"\"
    if first:
        day_step(lo); held.cur = books; c4_to(lo - MIN, books)
        for n1_, cr_ in enumerate(retx.coins):
            for n2_ in range((lo - d0) // MIN):
                if retx.val[n1_, 5760 + n2_] != retx.val[n1_, 5760 + n2_]:
                    x_ = s25_at(cr_, d0 + n2_ * MIN)
                    if x_ is not None:
                        retx.val[n1_, 5760 + n2_] = float(x_)
    for t_ in range(lo, hi, MIN):
        day_step(t_); tick_lines(t_); LASTU[0] = t_; warm.step(time.time_ns(), make_state)
    for c, s in ro[2]:
        recent[c].update(C1.Tops(c, s, 'B', 'live').get(list(range(hi - 40_000_000, hi, 5_000_000))))
""",
)
FINE_TICK = (
    "    if now() >= gnext + GW and gnext != u:\n",
    "    if now() >= gnext + GW and gnext != u and J.may_publish(gnext, now(), JN):   # an old 5 s moment is not published either\n",
)
TURN = (
    """\
    day_step(u)
    a = time.perf_counter(); nf = feed() + feed_hl() + feed_book() + feed_tl()
    if FIRST[0]:
        try:
            gap_record(u)
        except Exception as e_:                               # a gap row must never stop the tick
            print('gap row not written', repr(e_), flush=True)
    if FIRST[0]:                                             # the minutes between the start's read and the first tick: held from the Books, not trimmed before this tick
        FIRST[0] = False; held.tops(books, list(range((hl[0] or u - MIN) + MIN, u, MIN))); held.cur = books; c4_to(u - MIN, books)
        for i_, cr_ in enumerate(retx.coins):                 # and RETX's minutes of that gap
            for k_ in range((u - d0) // MIN):
                if retx.val[i_, 5760 + k_] != retx.val[i_, 5760 + k_]:
                    x_ = s25_at(cr_, d0 + k_ * MIN)
                    if x_ is not None:
                        retx.val[i_, 5760 + k_] = float(x_)
""",
    """\
    a = time.perf_counter(); r0_ = now(); nf = feed() + feed_hl() + feed_book() + feed_tl()
    if JUMP[0] or J.pick_minute(nextm, now(), JN)[1]:         # behind: everything waiting is read before the rule is asked
        JUMP[0] = True; feed_depth()
    u, gone_ = J.pick_minute(nextm, now(), JN)
    mark_skipped(gone_, 'behind at start' if GAP[0] else 'behind in the loop')
    if gone_:
        JUMP[0] = True; nextm = gnext = u; print(J.jump_line('main', gone_), flush=True)
    if JUMP[0] and not J.read_is_whole(r0_, u, wait):         # this pass began before the picked minute's rows were all there: read again, ask again
        tl_flush(); continue
    first_ = FIRST[0]; FIRST[0] = False                       # the minutes after the last one in the state (after a COLD start: the newest one its read held), marked now or by an earlier run
    lo_ = min((LASTU[0] if LASTU[0] is not None else hl[0] or u - MIN) + MIN, u); new_ = d0 + 86_400_000_000
    if lo_ < new_ <= u:                                       # those of the old day, then those of the new one
        feed_skipped(lo_, new_, first_); lo_ = new_; first_ = False
    if first_ or lo_ < u:
        feed_skipped(lo_, u, first_)
    if J.pick_minute(u, now(), JN)[1]:                        # the feeding took too long: everything waiting is read and the rule asked again
        JUMP[0] = True; continue
    JUMP[0] = False; day_step(u)
    if GAP[0]:
        GAP[0] = False
        try:
            gap_record(u)
        except Exception as e_:                               # a gap row must never stop the tick
            print('gap row not written', repr(e_), flush=True)
""",
)
PUBLISH = (
    "    pub = now()\n    with fh(u, 'export') as f:\n",
    """\
    pub = now()
    if not J.may_publish(u, pub, JN):                         # asked once more: a late minute reaches neither the export nor TICKS (a start reads its newest minute there)
        print(J.late_line('main', u, pub), flush=True); mark_skipped([u], 'late at publish'); LASTU[0] = u; nextm = u + MIN; continue
    with fh(u, 'export') as f:
""",
)
CHANGES = (IMPORTS, WARM, DEPTH_SLOT, TICK, START, FINE_TICK, TURN, PUBLISH)  # TICK first: START puts its text back, once


def new_text(released: str) -> str:
    """The released text with every change made; ValueError names the first old text not there exactly once."""
    for old, new in CHANGES:
        found = released.count(old)
        if found != 1:
            raise ValueError(f"found {found} times, must be once: {old.strip().splitlines()[0][:100]}")
        released = released.replace(old, new)
    return released


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.stderr.write("REFUSED: usage: build_runner.py RELEASED_RUNNER NEW_FILE\n")
        return 2
    source, target = argv
    try:
        with open(source, "rb") as fh:
            text = new_text(fh.read().decode("utf-8"))
        with open(target, "xb") as fh:  # never over a file that is there, so never over the released one
            fh.write(text.encode("utf-8"))
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"REFUSED: {os.path.basename(source)}: {exc}\n")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
