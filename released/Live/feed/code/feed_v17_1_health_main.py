#!/usr/bin/env python3
"""feed_v17_1_health_main (team/FEED, release V1_7_1_1; 26 Oct 2026). The HEALTH process's entry with the V1_7_1 health table
(feed_v17_1_health: kline1m liveness on frames). Same as feed_v17_health_main otherwise: the released feed_v16_health_proc.Health on the
feed root every 5 s, writing only into --out; root and the FEED-A RAM ceiling from the recorder's settings; run identity = sha16 of the
release index RELEASE_V1_7_1_1.tsv beside this file.
  python3 -B feed_v17_1_health_main.py --settings <settings.json> --out <dir outside the root> [--cycles n]
V1.4 (Live/feed, LIVE4 31 Oct 2026; ARCHITECTURE.md): this file is the SERVICE's entry (com.volat.feed_health_v17_1 runs
it); the code is in code/ by layer (hc_l0_base .. hc_l5_process, the format libraries fd_pulse and fd_recvp99). One
table (hc_l3_table): no run-time swap of HP.H. Run identity = code_sha16 (D2), not the release index's sha16.
Behaviour EQUAL to V1.3 (tests/health/equality_gate_v1.py).
V1.7 (LIVE4 helper, DESIGN_feed_V1_7_fa.md D-FA3): the recorders it judges are the stream registry's (fa_l0_streams.health_sources:
{'FEED-A': hd, 'FEED-HL': (hd, 'hl_health_')}, as V1.6 wrote them); a new recorder is one SERVICE_ROWS row there (R14)."""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import hc_l5_process as HP                                                # noqa: E402
from hc_l0_base import HL_CEILING_MB, code_sha16                          # noqa: E402
from hc_l1_settings import DISKS                                          # noqa: E402
from hc_l2_inputs import measure_clock                                    # noqa: E402
from fa_l0_streams import health_sources                                  # noqa: E402  (V1.7: the stream registry's services)


def build(settings_path, out_dir):
    with open(settings_path) as f: s = json.load(f)
    root = os.path.abspath(s['root']); hd = s.get('health_dir') or os.path.join(root, 'health')
    sha = code_sha16()                                                     # V1.4 (D2): the code identity
    return HP.Health(root, out_dir, health_sources(hd), disks=dict(DISKS, mac=root),        # V1.7: the registry's recorders (R14)
                     ceilings_mb={'FEED-A': s.get('ram_ceiling_mb', 1024), 'FEED-HL': HL_CEILING_MB},
                     clock_fn=measure_clock, code_sha16=sha)


def main(argv=None):
    ap = argparse.ArgumentParser(prog='feed_v17_1_health_main.py')
    ap.add_argument('--settings', required=True); ap.add_argument('--out', required=True); ap.add_argument('--cycles', type=int)
    a = ap.parse_args(argv)
    HP.run(build(a.settings, a.out), cycles=a.cycles)
    return 0


if __name__ == '__main__':
    sys.exit(main())
