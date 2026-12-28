"""T3 extra: ruling 13 decision 3, the open-file room for the part locks (rs_plan.nofile_room, take_part_locks)"""
from types import SimpleNamespace

import pytest
import rs_plan

INF = rs_plan.resource.RLIM_INFINITY


def fake_limits(monkeypatch, soft, hard):
    """make getrlimit give (soft, hard) and keep every setrlimit call"""
    calls = []
    monkeypatch.setattr(rs_plan.resource, 'getrlimit', lambda _k: (soft, hard))
    monkeypatch.setattr(rs_plan.resource, 'setrlimit', lambda k, v: calls.append((k, v)))
    return calls


def test_extra_nofile_enough_soft(monkeypatch):
    """soft already at the need: nothing raised, no reason"""
    calls = fake_limits(monkeypatch, 100, 200)
    assert rs_plan.nofile_room(100) == ''
    assert calls == []


def test_extra_nofile_soft_infinite(monkeypatch):
    """an unlimited soft limit needs nothing"""
    calls = fake_limits(monkeypatch, INF, INF)
    assert rs_plan.nofile_room(10 ** 6) == ''
    assert calls == []


def test_extra_nofile_raise_soft_to_need(monkeypatch):
    """soft below the need, hard above it: soft is raised to exactly the need, hard kept"""
    calls = fake_limits(monkeypatch, 50, 200)
    assert rs_plan.nofile_room(120) == ''
    assert calls == [(rs_plan.resource.RLIMIT_NOFILE, (120, 200))]


def test_extra_nofile_raise_soft_hard_infinite(monkeypatch):
    """an unlimited hard limit never gives a reason"""
    calls = fake_limits(monkeypatch, 50, INF)
    assert rs_plan.nofile_room(120) == ''
    assert calls == [(rs_plan.resource.RLIMIT_NOFILE, (120, INF))]


def test_extra_nofile_hard_equal_need(monkeypatch):
    """hard exactly at the need is enough: soft raised to it"""
    calls = fake_limits(monkeypatch, 50, 120)
    assert rs_plan.nofile_room(120) == ''
    assert calls == [(rs_plan.resource.RLIMIT_NOFILE, (120, 120))]


def test_extra_nofile_hard_short(monkeypatch):
    """hard below the need: the exact reason, and nothing raised"""
    calls = fake_limits(monkeypatch, 50, 119)
    assert rs_plan.nofile_room(120) == 'open-file limit 119 below the 120 files the part locks need'
    assert calls == []


def test_extra_take_part_locks_short_room(monkeypatch):
    """a short open-file room is a reason, and no lock is tried"""
    def no_flock(*_a):
        raise AssertionError('flock tried after a short room')
    seen = []
    monkeypatch.setattr(rs_plan, 'nofile_room', lambda need: seen.append(need) or 'short room')
    monkeypatch.setattr(rs_plan, 'flock_free', no_flock)
    ctx = SimpleNamespace(days=[], real={}, held=[], reasons=[])
    rs_plan.take_part_locks(ctx)
    assert ctx.reasons == ['short room']
    assert seen == [rs_plan.NOFILE_MARGIN]


@pytest.mark.parametrize('soft', [0, 1])
def test_extra_nofile_need_one_more_than_soft(monkeypatch, soft):
    """one file short of the need is still raised"""
    calls = fake_limits(monkeypatch, soft, 10)
    assert rs_plan.nofile_room(soft + 1) == ''
    assert calls == [(rs_plan.resource.RLIMIT_NOFILE, (soft + 1, 10))]
