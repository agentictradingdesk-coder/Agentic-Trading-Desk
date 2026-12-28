# add_row VM fix (SCO-LOG1), playground only. STRATEGY, 2026-11-05T14:33:10Z (date -u). Not released.
Cause: released research-learning-loop/scripts/add_row.py (686a09a9d9dd4718) line 79 reads os.stat().st_birthtime, which exists on macOS only. On this VM: AttributeError: 'os.stat_result' object has no attribute 'st_birthtime'.
Fix: code/add_row.py (3a4a3a7fd9862b2e) adds _started(p) = st_birthtime if present, else st_mtime; one call site changed; nothing else. Diff: DIFF.txt.
Test (foreground, synthetic, the skill's own test_loop.py, same in both folders 3c2e9dc0f0151b03):
- orig/ (released copy): rc 1, TEST_LOOP_ORIG.txt 0a58ca81a260b907: the TRIED file is never written.
- code/ (fixed): rc 0, TESTS PASS, mutants killed 42 of 42, TEST_LOOP_CODE.txt 0db3a3ab4e01ca01.
- test_scripts.py: 14 of 14 mutants killed in both.
On macOS behaviour is unchanged (st_birthtime is used when present). The printed minutes are only information; on Linux they count from the last change, not the creation.
Release: needs GPT review and the release path; until then a playground copy for tests of ideas only.
