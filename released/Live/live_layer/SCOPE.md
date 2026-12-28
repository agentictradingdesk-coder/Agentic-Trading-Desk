# SCOPE: Live/live_layer V1.4 (LIVE_LIVE_LAYER_V1_4; LIVE4_LL for LIVE4, 6 Nov 2026; a behaviour edition on the owner's word)

## Why this edition
The owner's wish of 6 Nov 2026, in short: copy once, never rebuild.
Plan: team/LIVE4/plans/PLAN_LIVE_247_20261106.md (findings F1-F4, F8; section 5 row 2).

## Purpose and user (unchanged)
The live values every step (PRICE, C0, A1, A01, A02, NAUTILUS, B1-B3 and their bands), sealed each day into the live layer's OWN day store
(lab_days_live). Users: LIVE4, the UI's Live tab, paper trading (the export), LAB4 (ties), the owner (installs).

## In scope (V1.4)
1. Every input is LIVE (the recorder), RELEASE (this release folder) or OWN (this tool's state, day store, cache). A settings path of kind
   OUTSIDE refuses the start (code/ll_l1_inputs.py).
2. The coin roster and the A1 weekly rosters are release tables, copied once into settings/data/ (coin_roster/, a1_roster/); a missing
   week keeps the newest earlier week's coins (V1.3.6 rule, now with no 4-week limit: the release never gets a new file by itself).
3. The flow rows B1-B3 and the bands (A1.S01, A1.S02, B1-B3) are sealed as new parts of lab_days_live: FLOW_LIVE and BAND_LIVE.
4. The live layer's OWN band table: after its own day seal, a child at nice 10 (the existing prefetch child pattern, never on the step)
   builds the PCT24 rows of the band codes from the live layer's own sealed days with the vendored PCTMAKER/EDGE1 rule code; seeded ONCE
   from the research table rows of those codes copied into the release history/ (sha16-listed). Until a newer table is whole the previous
   one is used; a STATUS line names the table day; an ALARM BANDS line when, after 03:00Z, the table day is older than yesterday.
5. RAM: the footprint measured and what holds it named (fixed only if small).

## V1.4.1 (on V1.4)
6. Seed DAYS (31 days, the live codes, copied once) in an OWN store with their manifest in the release (LIVE4 judge 23:4xZ): the own band table rolls from the first night.
7. REVIEW_V1_4_R1 (HOLD) closed in this edition (LIVE4 judge 20:5xZ, 21:0xZ): M1-M3, A1-A11 (ARCHITECTURE.md V41-R4..R15); the live kit's
   guard and child are adopted now (vendored, pinned), the kit's other modules wait for the adoption edition.

## Out of scope (V1.4)
- The shared live kit (Live/live_kit, lane KIT): this edition keeps the live layer's own day clock, slots, seal child, own day store and
  guard; the kit adopts them; the adoption edition replaces them (ARCHITECTURE.md V1.4 section 6.9).
- What any value means or how it is computed (PRICE, A1, C0, A01, A02, NAUTILUS, B1-B3 are unchanged); the alarms; the export format.
- Making a new weekly roster (research's ROSTER_RULE_V1): the release carries the rosters of record as they exist on 6 Nov.

## Success means
units PASS from the held install with OUTSIDE folders unreadable; the new tests fail on V1_3_6; `equal` against V1_3_6 with every
difference named; a smoke on the real feed into a TEST root with every OUTSIDE folder unreadable (sandbox-exec deny file-read*) across a
planted or real midnight; every document true; the register guard passes.

---- V1.0 text follows (still true where V1.4 does not say otherwise) ----

# SCOPE: Live/live_layer V1.0

## Purpose and user
The home from which the live layer (the shadow service: live PRICE, C0, A1, A01, A02, indicators, flow and bands on every step, sealed
into live lab days) can be checked, tested, rendered for a machine and, after release and install, run, with nothing read from the dev
tree. Users: LIVE4, reviewers (LAB1 for live installs), the owner (installs), any machine that clones the repo.

## In scope
- The shadow as installed on 30 Oct (shadow v18, engine v16, alarms v4, seal v9, feed v5) and every file it and its suites load,
  including other teams' code it imports or loads by file (FEED readers, lab3, c22, SCOUT's alarms and cards, PRICES, LAYERS' price
  maker, PCTMAKER's band maker, the value_audit producers and their edition register).
- 14 copies patched: a dev-tree path made a path inside this home or a settings value (PATCHES_V1.json).
- One command: check, units (isolation proven), render (settings json + plist), read, submit.

## Out of scope
- Changing what the live layer computes (changes happen in team/LIVELAYER, reviewed, then vendored); the A/B split wip (LT20, LT20b).
- The UI's Live tab and its server (the UI seat's); the recorder (Live/feed).
- The data stores (FEED_ROOT, lab days, live lab days, checkpoints): never copied.
- BED's c22 research pipeline (steps/, cusum_check.py, CHECKS.tsv): only the cusum package is copied.

## Success means
check CHECK OK and units UNITS PASS with ISOLATION OK, from the GitHub copy and on a second machine with only its settings changed;
render's settings and plist name only this home and the settings' values.
