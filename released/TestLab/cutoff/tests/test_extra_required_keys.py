"""T3 extra tests for cutoff, second round: --run and --key are required, and --key names several columns split on
commas (the survivors parse_args 6 and 39 and Lab.__init__ 4 of the outside T3 run at 15:18Z).
"""
import argparse

import pytest

import cutoff

ALL = {"--run": "x {input} {output}", "--input": "in.parquet", "--in-time": "t", "--out-time": "t", "--key": "id",
       "--cuts": "2026-01-05T09:00:00+00:00", "--out": "o"}


def argv_without(name: str) -> list[str]:
    out: list[str] = []
    for flag, value in ALL.items():
        if flag != name:
            out += [flag, value]
    return out


def test_extra_parse_args_all_given_is_read():
    args = cutoff.parse_args(argv_without(""))
    assert args.run == "x {input} {output}" and args.key == "id"


@pytest.mark.parametrize("name", ["--run", "--input", "--in-time", "--out-time", "--key", "--out"])
def test_extra_parse_args_each_needed_flag_is_required(name):
    with pytest.raises(SystemExit) as caught:
        cutoff.parse_args(argv_without(name))
    assert caught.value.code == 2


def test_extra_key_splits_on_commas_and_strips(tmp_path):
    args = argparse.Namespace(key="id, side ,,t", run="x {input} {output}", input="in.parquet", in_time="t",
                              out_time="t", cuts=None, random=None, seed=None, out=str(tmp_path))
    lab = cutoff.Lab(args, tmp_path)
    assert lab.keys == ["id", "side", "t"]
