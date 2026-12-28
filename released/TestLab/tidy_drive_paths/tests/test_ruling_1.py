"""Lab owner ruling 1, the planted tests (tester, 2026-12-13).

They are written in test_real_ruling_1.py; the keeper's ordinary run leaves out every file with test_real in its name, so
they are collected here too, for that run and for the planted faults. Ruling 2 (point 5) adds no planted case; the test of
holds_path stays in test_real_group_a.py, because it passes without the tool. This file is locked with the other two.
"""
from test_real_ruling_1 import (
    test_known_a_path_through_a_link_to_the_folder_is_a_reader,
    test_known_backslash_names_and_the_text_as_written,
    test_known_backslash_over_the_real_window_edge,
    test_known_relative_path_from_another_working_folder,
    test_known_two_dots_after_a_link_are_resolved_as_written,
    test_planted_hold_refuses_the_link_reader_and_the_unsettled_cd_form,
    test_property_small_windows_change_none_of_the_three_forms,
)

__all__ = [
    "test_known_a_path_through_a_link_to_the_folder_is_a_reader",
    "test_known_backslash_names_and_the_text_as_written",
    "test_known_backslash_over_the_real_window_edge",
    "test_known_relative_path_from_another_working_folder",
    "test_known_two_dots_after_a_link_are_resolved_as_written",
    "test_planted_hold_refuses_the_link_reader_and_the_unsettled_cd_form",
    "test_property_small_windows_change_none_of_the_three_forms",
]
