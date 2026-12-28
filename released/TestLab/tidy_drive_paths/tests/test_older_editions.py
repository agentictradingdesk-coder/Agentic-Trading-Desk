"""The older tests of the tool stay green (ASK.md, Reuses), less the cases the decided meanings change (tester, 2026-12-13).

The tests of tidy_drive_holes (H), tidy_drive_readers (R) and tidy_drive_notes_only (P) run here as they are, with three
changes: the READERS file is read by its first two columns (it has four more now); a planted reader written 'ONE_PLACE/am3'
is written 'LAB_DATA/ONE_PLACE/am3', which gives the folder from the drive root (Meaning 1: the last two names alone do
not); and the oldest tests run beside one quiet code file, as in the edition before (its ruling 1).
"""
import contextlib
import csv
import inspect
import os
import re
import subprocess
import sys
from unittest import mock

import pytest
from helpers_tdp import COLUMNS, H, P, R, T, checks_dir, find_tools, need

# Each of these asks for a reader that Meanings 1 to 3 no longer give (the last name alone in quotes or after a slash), or
# for "code names it" where a file is now UNSURE. Their subjects are tested again in test_tidy_drive_paths.py.
CHANGED = {
    "holes": {"test_known_third_piece_is_read_too", "test_known_binary_file_with_a_code_ending_is_searched",
              "test_known_every_cut_place_gives_the_whole_texts_answer", "test_known_example2_hold_refuses_both_rows",
              "test_known_example2_ask_says_the_same", "test_known_one_code_file_outside_keeps_the_dash",
              "test_known_own_file_is_left_out_for_its_path_alone", "test_known_nested_paths_each_leave_out_their_own",
              "test_known_a_path_that_is_a_code_file_is_not_its_own_reader", "test_planted_unread_file_beside_a_reader_and_a_free_row",
              "test_planted_error_after_some_pieces_keeps_what_was_found", "test_property_pieces_find_what_the_whole_text_finds",
              "test_recount_pieces_equal_a_second_count", "test_recount_whose_files_count_for_whom",
              "test_real_lab_tools_folder_gives_todays_readers_and_no_hole", "test_speed_one_walk_reads_each_file_once",
              "test_known_edition_before_stays_green", "test_speed_edition_before_stays_green", "test_real_edition_before_stays_green"},
    "readers": {"test_known_example1_four_joined_names_are_four_readers", "test_known_every_join_form_is_a_reader",
                "test_known_a_name_that_starts_with_another_hides_neither", "test_known_regex_characters_are_plain_text",
                "test_known_readers_file_holds_every_reader_not_five", "test_known_hold_dry_writes_the_readers_file_too",
                "test_planted_search_cut_midway_keeps_readers_found_and_says_unknown_for_the_rest",
                "test_property_a_join_form_of_any_name_is_a_reader", "test_recount_readers_equal_a_second_count",
                "test_speed_one_walk_for_all_paths"},
    "notes_only": set()}
PART_OF_A_NAME = "{BASE}ABC_CACHE"                                    # decisions.toml: an expression in part of a name, so UNSURE


def first_two(lab):
    """The (path, reader) pairs of the newest READERS file, of this edition's six columns or an older one's two."""
    fs = R.readers_files(lab)
    assert fs and re.fullmatch(r"READERS_\d{8}T\d{6}Z\.tsv", fs[-1]), fs
    with open(os.path.join(checks_dir(lab), fs[-1]), newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    assert rows[0] in (COLUMNS, COLUMNS[:2])
    return [tuple(r[:2]) for r in rows[1:]]


def every_case():
    out = [(e, n, v) for e, n, v in [("holes", n, v) for n, v in H.cases(H)] + H.EDITIONS if n not in CHANGED[e]]
    out = [(e, n, v) for e, n, v in out if v.get("text") != PART_OF_A_NAME]
    assert len(out) > 80
    return out


def pick(kind):
    got = [c for c in every_case() if ("real" if c[1].startswith("test_real_") else "speed" if c[1].startswith("test_speed_")
                                       else "known") == kind]
    assert got
    return pytest.mark.parametrize("edition,name,values", got, ids=[f"{e}-{n[5:]}-{i}" for i, (e, n, _) in enumerate(got)])


def run_case(edition, name, values, tmp_path):
    need()
    own_plant, own_init = P.plant_reader, P.Lab.__init__

    def plant(lab, name="x.py", text="DATA = 'ONE_PLACE/am3'\n", sub=""):
        return own_plant(lab, name, text.replace("'ONE_PLACE/am3", "'LAB_DATA/ONE_PLACE/am3"), sub)

    def with_quiet_file(self, *a, **k):
        own_init(self, *a, **k)
        H.quiet(self)
    f = getattr({"holes": H, "readers": R, "notes_only": P}[edition], name)
    params = inspect.signature(f).parameters
    more = dict(values, **({"tmp_path": tmp_path} if "tmp_path" in params else {}))
    quiet = edition == "notes_only" or name in H.QUIET
    with mock.patch.object(R, "readers_rows", first_two), mock.patch.object(P, "plant_reader", plant), \
            mock.patch.object(P.Lab, "__init__", with_quiet_file) if quiet else contextlib.nullcontext():
        if "lab" in params:
            with R.planted() as lab:
                f(lab, **more)
        else:
            f(**more)


@pick("known")
def test_known_older_test_stays_green(edition, name, values, tmp_path):
    run_case(edition, name, values, tmp_path)


@pick("speed")
def test_speed_older_test_stays_green(edition, name, values, tmp_path):
    run_case(edition, name, values, tmp_path)


@pytest.mark.parametrize("script", ["tidy_keep_inside/test_keep.py", "tidy_refused_receipt/test_refused.py"])
def test_known_request_script_stays_green(script, tmp_path):
    """ASK.md, Reuses: the two request scripts, run as programs on this edition's file."""
    need()
    src = T.__file__
    args = ["drive", src] if "refused" in script else [src]
    r = subprocess.run([sys.executable, "-B", os.path.join(os.path.dirname(find_tools()), "requests", script), *args],
                       capture_output=True, text=True, timeout=120, check=False, env=dict(os.environ, TIDY=src, TMPDIR=str(tmp_path)))
    assert r.returncode == 0 and "BAD " not in r.stdout and "FAIL" not in r.stdout, r.stdout + r.stderr
