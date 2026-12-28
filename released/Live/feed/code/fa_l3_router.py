"""fa_l3_router.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; layer L3, FEED-A): the router twin and its receive-lag anchor.
router_v16 moved verbatim from tree/team/FEED/release_v17_2/feed_v16_recvhook.py (3445c7736072bbb1): a Router subclass of the signed
module V (feed_v2_recv) whose _route is the signed method copied unchanged plus ONE line, the RECV hook (every live websocket copy is
counted per stream per receipt hour before the A/B merge and the overlap dedupe). Built at run time from the module passed in.
reanchor moved verbatim from feed_v17_2_anchor.py (c8804c516f46a495; LIVE4 29 Oct, owner go via LAYERS ):
the signed Router and RpcRouter take anchor_ns = time.time_ns() - time.monotonic_ns() ONCE at start and receive lag is
(recv_mono_ns + anchor_ns) - exchange time; macOS monotonic time drifts ~17-20 ms an hour from wall time, so the twin writes a fresh
offset (fa_l2_inputs.offset_ns) to rec.router.anchor_ns and rec.rpc.anchor_ns at every health tick. Write lag is not touched."""
import time

from fa_l0_base import EVENT_COL, TARGETS
from fa_l2_inputs import offset_ns


def reanchor(rec, wall=time.time_ns, mono=time.monotonic_ns):
    """write one fresh offset to every target of rec that has anchor_ns -> (offset_ns, number of targets set)."""
    a = offset_ns(wall, mono); n = 0
    for name in TARGETS:
        o = getattr(rec, name, None)
        if o is not None and hasattr(o, 'anchor_ns'):
            o.anchor_ns = a; n += 1
    return a, n


def router_v16(V, hook):
    """-> a Router subclass of the signed module V (feed_v2_recv) whose _route also feeds hook. Built at run time, so this module needs no
    pyarrow; the copied body below must equal the signed _route except the marked line (test_v16_recvhook checks that on the Mac)."""
    B = V.B

    class RouterV16(V.Router):
        def _route(self, conn, text, recv_wall_ns, recv_mono_ns, frame_seq):
            recv_wall_ns += self.wall_offset_ns
            try:
                env = V.json.loads(text, parse_float=str, parse_int=str)
            except ValueError:
                self.stats['bad_json'] += 1; return
            if not isinstance(env, dict) or 'stream' not in env or 'data' not in env:
                self.stats['no_envelope'] += 1; return                            # e.g. a subscription answer
            blk = V.block_of(env['stream'])
            if blk is None:
                self.stats['unknown_stream'] += 1; return
            items = env['data'] if isinstance(env['data'], list) else [env['data']]
            raw = text.encode() if isinstance(text, str) else text
            self.frames_by[blk] += 1; self.bytes_by[blk] += len(raw); et = V.EXCH_TIME[blk]
            for it in items:
                for f in B.unlisted(blk, it): self.unlisted[(blk, f)] += 1
                try:
                    rows = B.BLOCKS[blk].parse(it)
                except (B.ParseError, KeyError, TypeError, ValueError):
                    self.stats['parse_error_' + blk] += 1; continue
                for r in rows:
                    r.update({'recv_wall_ns': recv_wall_ns, 'recv_mono_ns': recv_mono_ns, 'conn': conn, 'frame_seq': frame_seq,
                              'other_recv_mono_ns': None, 'arrival_seq': next(self.seq), 'write_wall_ns': None, 'src': 'ws', 'raw': raw,
                              'req_sent_ns': None, 'used_weight': None})
                    hook.observe(blk, recv_wall_ns, r.get(EVENT_COL.get(blk)))     # V16: the ONE added line (every live copy, before merge)
                    if blk in self.merge:
                        r = self.merge[blk].offer(r)
                        if r is None: continue
                    elif conn in self.pairs and self._overlap_dup(blk, r, conn): continue
                    if r.get(et) is not None: self.lag.add(blk, (recv_mono_ns + self.anchor_ns) / 1e6 - r[et])
                    if blk in V.ID_COL: self._prove(blk, r)
                    if blk == 'depth': self._chain(r)
                    self.stats['rows_' + blk] += 1
                    self.out(blk, r)

    return RouterV16
