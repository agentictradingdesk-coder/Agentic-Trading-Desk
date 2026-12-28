# CHANGELOG: downloads (Daily_Build)

- DOWNLOADS_V1_0_5 (2 Nov 2026, RELEASE; agreed by the owner): pages only, how to change this tool; code byte-identical to DOWNLOADS_V1_0_4.
- DOWNLOADS_V1_0_4 (2 Nov 2026, RELEASE): pages only after a fresh-agent test: edition names and paths; code byte-identical to DOWNLOADS_V1_0_3.
- DOWNLOADS_V1_0_3 (2 Nov 2026, RELEASE; a rule of the owner: the pages are kept up to date): pages only, code byte-identical to DOWNLOADS_V1_0_2.
## V1.0.2 (LAYERS, 31 Oct 2026)
- For the chain's job texts (the main LAYERS thread, 31 Oct 00:1xZ): `inventory <S> <D> [<name>]` takes a folder NAME, the run folder
  is OUT/<name> exactly (refused if it exists or if the name holds a path), so the job maker can name it (dlinv_<D>_J<J>) before the
  run; the inventory's RESULT.txt ends with one fixed line, `RUN <D> OK` or `RUN <D> FAILED rc <n>` (the chain's gate greps
  `RUN <D> OK`); the pulls accept an inventory folder only when its last line is `RUN <D> OK`. Nothing else changed (V1.0.1 was
  current for minutes and called by nothing).

## V1.0.1 (LAYERS, 31 Oct 2026)
- The units' copies of the raw roll, its two tables and year_manifests are made writable in the run folder (`units` and `inventory`):
  inv_dl_v1's units plant bad copies by appending to them, and copies of a read-only install are read-only (J20264719: V1.0's units
  passed in the dev home, failed in the install, PermissionError on rr_bad.py). V1.0 stays installed, never current. A new test (T16)
  runs the inventory from a read-only copy of the home.

## V1.0 (LAYERS, 31 Oct 2026)
- First release as one home (H1-H21): the nightly's three download jobs (dlinv, pull_g_m, pull_f) as one entry with three steps, every
  script copied exactly (LAYERS' inv_dl_v1, raw roll v5, vision_fetch_v1, gate_wait_v1; ARCH's year_manifests_v1; JUDGE's
  extcheck_fetch_v1 and dvol_pull), the small tables and data seller' two exchange details copied (the owner 31 Oct 00:40 Berlin: small files can
  move), JUDGE's curlrc copied, one settings file. The nightly ran these from the dev tree; a rule of the owner: every tool runs from the release folder alone. The chain's waits on the inventory stay in the chain's job texts.
