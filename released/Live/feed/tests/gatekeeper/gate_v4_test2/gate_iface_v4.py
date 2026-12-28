"""TEST2 gate_iface_v4 (23 Oct 2026): where the load gate tests meet the code. GATE_TARGET=oracle (tests' answer key) or code (default):
decide_v4 from env GATE_V4 (default the home's code/feed_gatekeeper_v4.py; V1.3), gate_wait from labcore (LAB1: 'labcore gate_wait'; any labcore
module that defines it). If BUILD1's names differ, only this file changes.

CONTRACT:
  decide_v4(rows, loads, current, now) -> (state 'RUN'|'PAUSE', reason)
    rows  = the feed_v2 health rows as written (dicts: utc 'YYYY-MM-DDTHH:MM:SSZ', streams.<s>.write_lag_ms.p99, streams.<s>.lag_ms.p99 ...), oldest first
    loads = [{t: epoch s, load1, idle_pct}] the gate keeper's own samples, oldest first; current = the gate's state now; now = epoch s
  gate_wait(gate_path, poll_s, max_wait_s=None, sleep=time.sleep) -> seconds waited; returns at once on RUN, sleeps and re-reads on PAUSE
    (a missing or unreadable gate = PAUSE), TimeoutError after max_wait_s.
"""
import importlib, importlib.util, os, pkgutil, sys

HERE = os.path.dirname(os.path.realpath(__file__))
HOME = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))              # V1.3: the feed home (tests/gatekeeper/gate_v4_test2)
FEED = os.path.join(HOME, 'tree', 'team', 'FEED')                            # the tree's team/FEED (TOOLS: labcore's copy beside it)
TOOLS = os.path.join(os.path.dirname(FEED), 'RESEARCH', 'tools')
sys.path.insert(0, TOOLS)


def _load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def _oracle():
    return os.environ.get('GATE_TARGET', 'code') == 'oracle'


def decide_v4(rows, loads, current, now):
    m = _load(os.path.join(HERE, 'oracle_gate_v4.py'), 'oracle_gate_v4') if _oracle() else \
        _load(os.environ.get('GATE_V4', os.path.join(HOME, 'code', 'feed_gatekeeper_v4.py')), 'feed_gatekeeper_v4_under_test')
    return m.decide_v4(rows, loads, current, now)


def gate_wait(gate_path, poll_s, max_wait_s=None, sleep=None):
    if _oracle():
        f = _load(os.path.join(HERE, 'oracle_gate_v4.py'), 'oracle_gate_v4').gate_wait
    else:
        import labcore
        f = None
        for mi in pkgutil.iter_modules(labcore.__path__):
            mod = importlib.import_module('labcore.' + mi.name)
            if hasattr(mod, 'gate_wait'):
                f = mod.gate_wait; break
        if f is None:
            raise AssertionError('labcore has no gate_wait yet (LAB1 13:20:39Z)')
    return f(gate_path, poll_s, max_wait_s=max_wait_s, sleep=sleep)
