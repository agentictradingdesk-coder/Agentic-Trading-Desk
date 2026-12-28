"""T3 extra test for day_recount (tester5, 8 Dec 2026): ruling 13's not-readable branch of the build reader.

Runs src/day_recount.py lines 327-328 at T3: a Days check reader that raises NotBuilt, StaleInput or BlockChanged
while reading the bins is a refusal (exit 3) naming the day and the reader's own text. No lab is needed here.
"""
import types

import pytest

import day_recount as dr


class Refused(Exception):
    pass


class NotBuilt(Exception):
    pass


class StaleInput(Exception):
    pass


class BlockChanged(Exception):
    pass


class Days:
    def __init__(self, root, purpose):
        assert purpose == 'check'


def fake_bins(kind):
    """a lab3.bins stand-in whose read_bins raises one of the reader's not-readable errors"""
    def read_bins(days, day, coins):
        raise kind('PRICE block 3 unreadable')

    dy = types.SimpleNamespace(Days=Days, Refused=Refused, NotBuilt=NotBuilt, StaleInput=StaleInput,
                               BlockChanged=BlockChanged)
    return types.SimpleNamespace(DY=dy, read_bins=read_bins)


@pytest.mark.parametrize('kind', [NotBuilt, StaleInput, BlockChanged])
def test_extra_build_reader_not_readable_is_refusal(kind):
    """lines 327-328"""
    with pytest.raises(dr.Refusal) as err:
        dr.read_build_bins(fake_bins(kind), 'lab', '20260115', ['BTC'])
    assert str(err.value) == ('20260115 not built: PRICE part not readable (PRICE block 3 unreadable); '
                              'nothing recounted')
    assert isinstance(err.value.__cause__, kind)
