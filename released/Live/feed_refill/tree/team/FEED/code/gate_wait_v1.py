"""gate_wait_v1.py (BUILD1 for LIVE4, 23 Oct 2026; LAB1 13:20:39Z: 'every batch job waits on the gate at start and between chunks
(labcore gate_wait)'; to be MOVED into labcore by BUILD2, owner LAB1, then imported from there).
  gate_wait(gate=GATE, poll_s=30, log=print, max_wait_s=None, sleep=None) -> seconds waited (the sum of the polls)
  Blocks while the first line of team/FEED/stops/BACKFILL_GATE.txt is not RUN (a missing or unreadable gate is PAUSE: a job never runs
  blind). Prints one line when it starts waiting and one when it goes on. max_wait_s: raise TimeoutError after it (None = wait).
Use in a job: gate_wait() before the first chunk and between chunks; a chunk already running is never killed by the gate."""
import os, time

GATE = os.environ.get('FEED_GATE_FILE', '')


def state(gate=GATE):
    try:
        with open(gate) as f:
            s = f.readline().strip().upper()
        return s if s in ('RUN', 'PAUSE') else 'PAUSE'
    except OSError:
        return 'PAUSE'


def gate_wait(gate=GATE, poll_s=30, log=print, max_wait_s=None, sleep=None):
    """-> seconds waited = the sum of the polls slept (deterministic; a planted sleep counts the same as a real one, TEST2 13:42:41Z)"""
    sleep = time.sleep if sleep is None else sleep
    waited = 0; said = False
    while state(gate) != 'RUN':
        if not said:
            log('gate_wait: %s reads PAUSE: waiting (polling every %d s)' % (gate, poll_s)); said = True
        if max_wait_s is not None and waited >= max_wait_s:
            raise TimeoutError('gate_wait: still PAUSE after %d s' % waited)
        sleep(poll_s); waited += poll_s
    if said:
        log('gate_wait: RUN after %d s: going on' % waited)
    return waited
