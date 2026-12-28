"""T3: one test for each planted fault that outlived the other tests (the release is only read, a receipt's cells, --max-hours)."""
import builtins
import contextlib
import os
import sys

import faa_base as base
import faa_inputs as inputs
import faa_world as W

NAME = 'live/hour=2026030510/café one.arrow'


def test_x_loading_the_twin_writes_nothing_beside_it(tmp_path, monkeypatch):
    """python started without -B: the twin's folder still gets no __pycache__ (a stub twin, so that a fault never writes into the release)"""
    (tmp_path / 'feed_v16_seal.py').write_text('R = None\n')
    monkeypatch.setitem(sys.modules, 'feed_v16_seal', W.released('feed_v16_seal'))      # the module and the path are put back after the test
    monkeypatch.setattr(sys, 'path', list(sys.path))
    monkeypatch.setattr(sys, 'dont_write_bytecode', False)
    monkeypatch.setattr(sys, 'pycache_prefix', None)
    twin = base.load_twin(str(tmp_path))
    assert os.path.dirname(str(twin.__file__)) == str(tmp_path)
    assert os.listdir(tmp_path) == ['feed_v16_seal.py']


def test_x_receipt_is_cut_at_tabs_and_read_as_utf8(tmp_path, monkeypatch):
    """a blank inside a name is part of it, and the machine's own encoding (here latin-1) does not count"""
    path = tmp_path / 'receipt.tsv'
    path.write_bytes(('# head\n%s\t5\tabc\n# tar_sha256\tx\n' % NAME).encode('utf-8'))

    @contextlib.contextmanager
    def open_on_a_latin_machine(file, mode='r', encoding=None):
        with builtins.open(file, mode, encoding=encoding or 'latin-1') as f:
            yield f
    monkeypatch.setattr(inputs, 'open', open_on_a_latin_machine, raising=False)
    assert inputs.read_receipt(str(path)) == {NAME: (5, 'abc')}


def test_x_max_hours_counts_every_hour_made(tmp_path):
    """three hours are wanted, --max-hours 2 makes the two oldest and leaves the third to the next run"""
    W.quiet_clock()
    hours = [W.ago(k) for k in (11, 10, 9, 8, 7)]
    w = W.World(tmp_path / 'w', hours)
    code, said = W.call(w.argv('--max-hours', 2))
    assert code == 0, said
    assert w.done() == hours[1:3]
    code, said = W.call(w.argv('--max-hours', 2))
    assert code == 0, said
    assert w.done() == hours[1:4]
