"""T3 extra tests of old_day_part_swap (tester5, 8 Dec 2026): the lines no T2 test ran, called in-process with
exact texts (a blank compare line, a part in an unfinished folder under new_root, a block that does not decode, a
copy that fails, the marker run as a file and as a command on PATH, the __main__ line).
"""
import json
import os
import runpy
import sys

import pyarrow as pa
import pytest

import old_day_part_swap as tool

DAY = '20230105'


def test_extra_blank_compare_lines_are_skipped(tmp_path):
    """a blank line in the compare file is no line and names no field"""
    cmp = tmp_path / 'compare.txt'
    cmp.write_text('\n   \n%s X1.POSX PCT 1->2 changed 1 emptied 0\n\n' % DAY)
    lines, fields = tool.read_compare(str(cmp), DAY)
    assert lines == ['%s X1.POSX PCT 1->2 changed 1 emptied 0' % DAY]
    assert fields == ['X1.POSX']


def test_extra_part_in_unfinished_folder_under_new_root(tmp_path):
    """a part found under a .tmp_ folder inside new_root is refused by name"""
    root = tmp_path / 'root'
    folder = root / 'build.tmp_1' / ('day=%s' % DAY) / 'PCT'
    folder.mkdir(parents=True)
    found = {'PCT': [str(folder)]}
    new_index = {'PCT': {'day': int(DAY), 'part': 'PCT'}}
    fault = tool.check_new_root(str(root), DAY, found, new_index)
    assert fault == 'PCT sits in a set-aside or unfinished folder under new_root'


def write_index(folder, files, dtypes):
    """an index.json with one reading R of shape 2x3"""
    index = {'day': int(DAY), 'part': 'PCT', 'readings': {'R': {'shape': [2, 3], 'files': files, 'dtypes': dtypes}}}
    (folder / 'index.json').write_text(json.dumps(index))


def test_extra_block_that_does_not_decode(tmp_path):
    """a block whose sha16 matches but whose bytes are not lz4 is refused with its size and shape"""
    data = b'not an lz4 frame at all'
    (tmp_path / 'R.v.lz4').write_bytes(data)
    write_index(tmp_path, {'v': tool.sha16(str(tmp_path / 'R.v.lz4'))}, {'v': '<f8'})
    assert tool.read_back(str(tmp_path)) == 'block R.v does not read back: not 48 bytes of shape 2x3'


def test_extra_block_of_wrong_size(tmp_path):
    """a block that decodes to fewer bytes than its shape is refused (answers.toml input: every block read back by
    sha16 and shape, claim 7: a block that fails to read back is REFUSED); here 12 bytes for 2x3 <i4"""
    data = pa.Codec('lz4').compress(b'\0' * 12, asbytes=True)
    (tmp_path / 'R.a.lz4').write_bytes(data)
    write_index(tmp_path, {'a': tool.sha16(str(tmp_path / 'R.a.lz4'))}, {'a': '<i4'})
    assert tool.read_back(str(tmp_path)) == 'block R.a does not read back: not 24 bytes of shape 2x3'


def test_extra_block_with_no_dtype(tmp_path):
    """a block whose dtype the index does not give has size 0 and is refused"""
    data = pa.Codec('lz4').compress(b'\0' * 24, asbytes=True)
    (tmp_path / 'R.a.lz4').write_bytes(data)
    write_index(tmp_path, {'a': tool.sha16(str(tmp_path / 'R.a.lz4'))}, {})
    assert tool.read_back(str(tmp_path)) == 'block R.a does not read back: not 0 bytes of shape 2x3'


def test_extra_copy_that_fails_removes_its_tmps(tmp_path):
    """a copy whose source is gone refuses with the OS error and leaves no tmp"""
    lab_dd = tmp_path / 'lab'
    lab_dd.mkdir()
    gone = tmp_path / 'gone'
    with pytest.raises(tool.Refusal) as info:
        tool.copy_parts(str(lab_dd), {'PCT': [str(gone)]}, ['PCT'], 'S1')
    assert str(info.value).startswith('PCT: copy of PCT failed: ')
    assert str(gone) in str(info.value)
    assert sorted(os.listdir(lab_dd)) == []


def test_extra_marker_as_a_file(tmp_path):
    """a marker file is run with python and its arguments; its return code comes back"""
    marker = tmp_path / 'marker.py'
    seen = tmp_path / 'seen.json'
    marker.write_text('import json, sys\nopen(%r, "w").write(json.dumps(sys.argv[1:]))\nsys.exit(3)\n' % str(seen))
    rc = tool.run_marker(str(marker), DAY, '/lab', '/built')
    assert rc == 3
    assert json.loads(seen.read_text()) == [DAY, '--lab-days', '/lab', '--marks', '/built']


def test_extra_marker_as_a_command_on_path(tmp_path, monkeypatch):
    """a marker name not a file but found on PATH is run as a command"""
    bindir = tmp_path / 'bin'
    bindir.mkdir()
    cmd = bindir / 'fake_marker_cmd'
    cmd.write_text('#!/bin/sh\nexit 5\n')
    cmd.chmod(0o755)
    monkeypatch.setenv('PATH', str(bindir) + os.pathsep + os.environ.get('PATH', ''))
    monkeypatch.chdir(tmp_path)
    assert tool.run_marker('fake_marker_cmd', DAY, '/lab', '/built') == 5


def test_extra_marker_not_found(tmp_path, monkeypatch):
    """a marker neither a file nor on PATH gives 127"""
    monkeypatch.chdir(tmp_path)
    assert tool.run_marker('no_such_marker_xyz', DAY, '/lab', '/built') == 127


def test_extra_main_line_runs_main(monkeypatch, capsys):
    """run as a program, the tool calls main and exits with its code (here --help, 0)"""
    monkeypatch.setattr(sys, 'argv', ['old_day_part_swap.py', '--help'])
    with pytest.raises(SystemExit) as info:
        runpy.run_path(tool.__file__, run_name='__main__')
    assert info.value.code == 0
    assert '--new-root' in capsys.readouterr().out
