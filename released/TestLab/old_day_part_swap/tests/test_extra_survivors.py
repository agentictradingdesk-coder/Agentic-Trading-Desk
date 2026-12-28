"""T3 extra tests of old_day_part_swap (tester5, 8 Dec 2026): the planted faults that lived through the keeper's
outside run of 17:20:29Z, called in-process: the receipt's other_parts_same count, exact refusal texts with two parts,
a plain file in the day folder, the REFUSED line on stderr, and the command line's required flags and default.
"""
import os
import sys

import pytest

import old_day_part_swap as tool

DAY = '20230105'
FULL = ['--day', DAY, '--part', 'PCT', '--new-root', 'n', '--compare', 'c', '--lab-days', 'l', '--built', 'b',
        '--out', 'o']


def test_extra_refused_receipt_counts_others_as_same():
    """a refusal after the plan keeps no 'after': every other part counts as the same as before"""
    state = {'stamp': 's', 'others': ['A', 'B'], 'before': {'A': 'x', 'B': 'y'}}
    rows = tool.build_rows(DAY, ['PCT'], state, tool.REFUSED, 'r')
    assert rows[0]['other_parts_same'] == 2
    assert rows[0]['other_parts_total'] == 2


def test_extra_other_without_index_is_not_same():
    """an other part with no index.json before is never counted as the same, even when it has none after"""
    state = {'stamp': 's', 'others': ['A', 'C'], 'before': {'A': 'x'}, 'after': {'A': 'x'}}
    rows = tool.build_rows(DAY, ['PCT'], state, tool.SWAPPED, '')
    assert rows[0]['other_parts_same'] == 1
    assert rows[0]['other_parts_total'] == 2


def test_extra_two_parts_missing_index_named_exactly(tmp_path):
    """two named parts with no index.json are named with a comma and a space"""
    lab_dd = tmp_path / ('day=%s' % DAY)
    (lab_dd / 'A').mkdir(parents=True)
    (lab_dd / 'B').mkdir()
    fault = tool.check_built(DAY, ['A', 'B'], str(lab_dd), str(tmp_path / 'built'))
    assert fault == 'day %s is not built: A, B has no index.json in lab_days' % DAY


def test_extra_loose_folders_without_marker_named_exactly(tmp_path):
    """no marker and two part folders without index.json: the exact text"""
    lab_dd = tmp_path / ('day=%s' % DAY)
    (lab_dd / 'PCT').mkdir(parents=True)
    (lab_dd / 'PCT' / 'index.json').write_text('{}')
    (lab_dd / 'X').mkdir()
    (lab_dd / 'Y').mkdir()
    (tmp_path / 'built').mkdir()
    fault = tool.check_built(DAY, ['PCT'], str(lab_dd), str(tmp_path / 'built'))
    assert fault == 'day %s is not built: no marker and X, Y without index.json' % DAY


def test_extra_plain_file_in_day_is_no_part(tmp_path):
    """a plain file in the day folder is not a part folder"""
    (tmp_path / 'A').mkdir()
    (tmp_path / 'notes.txt').write_text('x')
    assert tool.day_folders(str(tmp_path)) == ['A']


def test_extra_compare_alien_field_names_both_parts(tmp_path):
    """a compare line naming a field of no named part names both parts with a comma and a space"""
    cmp = tmp_path / 'compare.txt'
    cmp.write_text('x')
    line = '%s Z PCT 1->2 changed 1 emptied 0' % DAY
    fault = tool.check_compare(DAY, ['A', 'B'], str(cmp), [line], ['Z'], {'Q'}, str(tmp_path / 'none'))
    assert fault == 'the compare names Z, not A, B'


def test_extra_new_index_wrong_part_named_exactly(tmp_path):
    """the new index.json naming another part is refused with the part it names"""
    folder = tmp_path / 'root' / ('day=%s' % DAY) / 'PCT'
    folder.mkdir(parents=True)
    fault = tool.check_new_root(str(tmp_path / 'root'), DAY, {'PCT': [str(folder)]},
                                {'PCT': {'day': int(DAY), 'part': 'OTHER'}})
    assert fault == 'the new index.json of PCT says day %s part OTHER' % DAY


def test_extra_refused_line_on_stderr_exactly(tmp_path, capsys):
    """a refusal prints one exact REFUSED line on stderr and exits 2"""
    cmp = tmp_path / 'compare.txt'
    cmp.write_text('20230106 nothing here\n')
    (tmp_path / 'new').mkdir()
    out = tmp_path / 'receipt.parquet'
    argv = ['--day', DAY, '--part', 'PCT', '--new-root', str(tmp_path / 'new'), '--compare', str(cmp),
            '--lab-days', str(tmp_path / 'lab'), '--built', str(tmp_path / 'built'), '--out', str(out)]
    assert tool.main(argv) == 2
    err = capsys.readouterr().err
    assert err == 'REFUSED %s: the compare file has no line for %s\n' % (DAY, DAY)
    assert out.is_file()


@pytest.mark.parametrize('flag', ['--day', '--part', '--new-root', '--compare', '--lab-days', '--built', '--out'])
def test_extra_each_flag_is_required(flag):
    """leaving out any flag of the card's command is an argparse error"""
    i = FULL.index(flag)
    argv = FULL[:i] + FULL[i + 2:]
    with pytest.raises(SystemExit):
        tool.parse_args(argv)


def test_extra_parse_args_reads_the_list_given(monkeypatch):
    """parse_args reads the list it is given, never sys.argv, and the marker default is built_marker_v2.py"""
    monkeypatch.setattr(sys, 'argv', ['old_day_part_swap.py'])
    a = tool.parse_args(FULL)
    assert (a.day, a.part, a.new_root, a.compare, a.lab_days, a.built, a.out) == (
        DAY, ['PCT'], 'n', 'c', 'l', 'b', 'o')
    assert a.marker == 'built_marker_v2.py'
    assert os.path.basename(a.marker) == a.marker
