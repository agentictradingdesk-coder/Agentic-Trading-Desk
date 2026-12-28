"""mac_watchdog: watch the main Mac from another Mac (ARCHITECTURE sections 6.1 L5 and 7.1).

Command: python -B mac_watchdog.py --settings SETTINGS_JSON [--once]
Each round: one TCP connect to host:ssh_port, then (only if it answers) one read-only ssh command; four rows (main_up,
recorder, paper, live) judged against the state file; a change is logged and alerted once. --once does one round and
prints the four rows as tsv. Exit 0 round done, 2 REFUSED settings, 3 settings unreadable or a key missing.
"""
from __future__ import annotations

import argparse
import math
import signal
import sys
import time
from types import FrameType

import mw_judge
import mw_probe
import mw_remote
import mw_settings
import mw_write

STOP = {'flag': False}


def one_round(s: mw_settings.Settings) -> list[mw_judge.Row]:
    """One round at the round time (time.time() read once): connect, read, judge, write; returns the four rows."""
    now = math.floor(time.time())
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    state = mw_write.read_state(s.state_path)
    c = mw_probe.connect(s.host, s.ssh_port, s.connect_timeout_s)
    r = mw_remote.read(s, day) if c.ok else None
    rows = mw_judge.judge_all(s, c, r, state, now)
    ssh = mw_judge.judge_ssh(c, r, state.get('ssh'), now)
    mw_write.apply(s, rows, ssh, state)
    return rows


def stop(signum: int, frame: FrameType | None) -> None:
    """SIGTERM: end the loop between rounds."""
    del signum, frame
    STOP['flag'] = True


def loop(s: mw_settings.Settings) -> None:
    """Rounds every interval_s until SIGTERM, each started on the next interval mark."""
    signal.signal(signal.SIGTERM, stop)
    while not STOP['flag']:
        one_round(s)
        wait = s.interval_s - (time.time() % s.interval_s)
        time.sleep(max(wait, 0.0))


def main(argv: list[str] | None = None) -> int:
    """The command; returns the exit code (0, 2 or 3)."""
    ap = argparse.ArgumentParser(prog='mac_watchdog', description='watch the main Mac: four checks per round')
    ap.add_argument('--settings', required=True, help='the settings json')
    ap.add_argument('--once', action='store_true', help='one round, rows on stdout')
    args = ap.parse_args(argv)
    try:
        s = mw_settings.load(args.settings)
    except mw_settings.SettingsError as e:
        print(f'SETTINGS: {e}', file=sys.stderr)
        return 3
    except mw_settings.Refused as e:
        print(f'REFUSED: {e}', file=sys.stderr)
        return 2
    if not args.once:
        loop(s)
        return 0
    for row in one_round(s):
        print('\t'.join(mw_write.clean(v) for v in (row.utc, row.check, row.state, row.since, row.detail)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
