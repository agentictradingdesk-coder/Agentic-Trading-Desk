"""hl_l3_router.py (Live/feed V1.6, LIVE4 31 Oct 2026; layer L3, FEED-HL): the Hyperliquid protocol, both ways, moved verbatim from
feed_hl_v1: subscriptions (the subscribe messages sent on every (re)connect, one per coin and channel) and HLRouter (one frame -> rows
for the writers: the channel names the block, the signed block parses the item, the common columns are added, the frame text kept once).
Exchange-specific: a new exchange's copy writes its own router (same route() signature: the signed Connection calls it) and its own
subscribe messages; the blocks it parses into are registered in the signed feed_v2_blocks."""
import collections
import json
import threading

from hl_l0_base import B, CHANNELS


class HLRouter(object):
    """route(conn, text, recv_wall_ns, recv_mono_ns, frame_seq): one Hyperliquid frame -> rows queued for the writers (put(stream, row))."""
    def __init__(self, put):
        self.put = put; self.seq = 0; self.stats = collections.Counter(); self.unlisted = collections.Counter()
        self.lock = threading.Lock(); self.last_T = {}

    def route(self, conn, text, recv_wall_ns, recv_mono_ns, frame_seq):
        with self.lock:
            try: d = json.loads(text)
            except ValueError: self.stats['bad_json'] += 1; return
            ch = d.get('channel'); st = CHANNELS.get(ch)
            if st is None: self.stats['other_' + str(ch)] += 1; return     # subscriptionResponse, pong, error
            items = d.get('data'); items = items if isinstance(items, list) else [items]
            raw = text.encode() if isinstance(text, str) else text
            # 23 Oct (trial 3): a trades frame can carry 843 fills (224 KB); the frame text on EVERY row stored it 843 times (hour 10:
            # 464 MB of raw for 7.2 MB of frames) and one such batch made a 369 MB Arrow peak. The frame text is kept ONCE, on the frame's
            # first row; the frame's other rows have raw None and share (conn, frame_seq) with it.
            first = True
            for it in items:
                if not isinstance(it, dict): self.stats['parse_error_' + st] += 1; continue
                for f in B.unlisted(st, it): self.unlisted[(st, f)] += 1
                try: rows = B.BLOCKS[st].parse(it)
                except (B.ParseError, KeyError, TypeError, ValueError): self.stats['parse_error_' + st] += 1; continue
                for r in rows:
                    if st == 'hl_ctx': r['T'] = recv_wall_ns // 1_000_000
                    self.seq += 1
                    r.update({'recv_wall_ns': recv_wall_ns, 'recv_mono_ns': recv_mono_ns, 'conn': conn, 'frame_seq': frame_seq,
                              'other_recv_mono_ns': None, 'arrival_seq': self.seq, 'write_wall_ns': None, 'src': 'ws', 'raw': raw if first else None,
                              'req_sent_ns': None, 'used_weight': None})
                    first = False
                    self.stats['rows_' + st] += 1; self.last_T[st] = r['T']
                    self.put(st, r)


def subscriptions(coins):
    return [json.dumps({'method': 'subscribe', 'subscription': {'type': t, 'coin': c}}) for c in coins for t in CHANNELS]
