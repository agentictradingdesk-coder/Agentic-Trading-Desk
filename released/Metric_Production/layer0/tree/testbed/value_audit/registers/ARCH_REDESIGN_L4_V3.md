# ARCH REDESIGN L4 V3 (LAYERS, 8 Oct 2026) = ARCH_REDESIGN_L4_V2.md 2d6ae6e2a0b0f51b + edition 3

Edition 3 (8 Oct 2026, LAYERS; FOR LAYERS 08:38:58Z GO) = edition 2 (code/prod_L4_v2.py b3c3b57bf3610031, CARD_L4_V2.md 617a79a45500df55) + two things, nothing of edition 2 changed:
1. THE MARKS (settings G05: 0, 5, ..., 240 min): per fire and entry, `<trade>|hi|M<m>` and `<trade>|lo|M<m>`, the exact highest and lowest of the path from the entry to the mark (TRUTH_PATH's own new highs and lows, the mark inclusive). With edition 2's net at every minute (`net|M<m>`) and first touches of every line (`up_t|<x>`, `down_t|<y>`), every value at every mark is a filter in the bed.
2. THE TRAIL (settings G06): every TRUTH_TRAIL setting (S0001 to S3248: net, secs, exit of every plan, fade and ride, 60 and 240 min) copied with its stamps as `TRAIL|<setting>` (one definition: layer 0's own). The trail's state at a mark m is then a filter, never a recompute: CLOSED (with its net and exit) when secs <= 60 m; else ARMED when the grid's up_t of the plan's arm <= 60 m; else WAITING; the net if closed at the mark = net|M<m>. Word values (TRAIL, STOP, OUT, OUT_ARMED) are kept in the twin as word codes (twin W.npy, index 'words').
Tests: EDGES_L4_V3.tsv 25 cases, 106 answers exact (producer and oracle_L4_v3.py); BREAKS 12 of 12 (a mark exclusive of its moment, a series copy known at its as_of, and edition 2's ten); T3 20 Jul (layer 0B 20260720_r14): 115 fires, 487,600 rows, 0 differ; T5 byte-equal (8 files); 20 and 21 Jul every check PASS (job 9806). Cost: 19 MB and 15 MB a day, 14 to 22 s, 1.3 GB (MEM_MB 1,500).

V2, carried forward:

# ARCH REDESIGN L4 V2: layer 4 GRADE on the built days (LAYERS, 8 Oct 2026, PAPER F258)

Edition 2 of the document = V1 (ARCH_REDESIGN_L4_V1.md 5c651456ec16a5de) + THE GRID of code/prod_L4_v2.py (CARD_L4_V2.md): per fire and entry, within 240 min, the seconds to the first touch of every up line +0.1 to +3.0 and every down line -0.1 to -5.0 (by 0.1), the heat before every up line, the net at every minute 0 to 240 (settings G01 to G04); the owner's standing rule (8 Oct 09:5x Berlin): any line and horizon is a filter of the bed. Edition 1's rows and checks unchanged; L4.H05 adds: each 120-minute answer equals its grid touch. Size: 2.7 to 3.1 MB a day (edition 1: 0.4 MB); 7 to 10 s a day, 340 MB.

V1, carried forward:

Carried forward, not written from scratch: the unit's existing document daybuilds/l4_grading/ARCHITECTURE.md 8c862d337fe0c2e4 (s1 THE QUESTION, THE DEFINITION (1) (5), WHAT IT READS, WHAT IT WRITES) with each change marked CHANGED, and the one store form of registers/LAYERS_DESIGN_V1.md d014caef31c35a14 section 2.

## s1 WHAT IT IS (carried forward)
THE QUESTION (unchanged): "for every fire of record, what did it EARN, atom by atom, on the reference exit, and WHEN was each label known, so that a cell can be scored (layer 5) only with labels resolved before the decision. Layer 4 grades fires, never cells."
THE DEFINITION:
(1) THE RULER. CHANGED: no longer the old era's FIRE_GRADINGS_<D>.csv (1-minute trade closes); the built day's TRUTH_PATH (mid of the top of book, every row in force, points net of the 0.09 fee, fade and ride, 240 min; CARD_TRUTH_PATH_V10). LAYERS_REVIEW_V1 section 2.3 named the change; the JUDGE's line FOR L15 6 Oct 08:32:48Z ruled it: "L4 v3 = D5 computed from TRUTH_PATH (a truth producer edition), no net judged".
(2) THE VIEW. CHANGED: one day folder of layer 0B, read through its SEAL; no mapping (the fid is layer 0B's key).
(3) THE ROW. CHANGED: one row per fire x name (layer 0B's row form), not 32 columns: the five atoms of D5 (moved_02, reached_06, never_below_1, touched_3, in_profit_end; their lines unchanged from gradings.py 9f1cc63c7fe7f086: +0.2, +0.6, -1.0, -3.0, 0 at minute 120), for the FADE and the RIDE (the old row graded the fire's side only); RECORDED beside: offer, heat, close, seconds to each line, heat before +0.6; ref_net_pp and every money column DROPPED; COPIED from TRUTH_GRADE: touch seconds and heat before the offer at +0.5 to +1.5 (one definition per quantity). The horizons 60 and 240 beside, switched off.
(4) AS-OF. CHANGED: as_of = known_at = the path rows' (e + 240 min on the 5 s grid): a label is never known before the path it reads. The old door (as_of within [entry, entry + 120]) is replaced by L4.H02 (known at or after the window's end).
(5) THE APPEND. CHANGED: no regrade of D-1, no frozen store: each day is its own sealed folder (layer 0B's late fires are inside its TRUTH_PATH of D).
WHAT IT READS: volat_l0b/<D> (final): TRUTH_PATH.tsv.gz, TRUTH_GRADE.tsv.gz; registers/SETTINGS_L4_V1.tsv.
WHAT IT WRITES: <L4 home>/<D>_<tag>/ (LAYERS_DESIGN_V1 2.2): L4_GRADE.tsv.gz, twin/L4_GRADE/, parts/, MANIFEST, HEALTH, SEAL; the pointer <D>.
THE COMMAND: python3 code/prod_L4_v1.py day <D> --l0b ${DATA_DRIVE}/volat_l0b --out <home> --tag <r tag>. About 2 s a day (20 Jul: 115 fires, 10,810 rows, 1.6 s, 270 MB).

## s2 THE BASELINE (one row per piece)
| piece | file | sha16 | test that proves it |
|---|---|---|---|
| the producer | code/prod_L4_v1.py | 0fa554d2b641e4a6 | EDGES_L4_V1 20 cases; BREAKS 6 of 6; T3 20 Jul; T5 |
| the recompute apart | code/oracle_L4_v1.py | a8b418a36ca53c87 | equal to the producer on the edges and on 20 Jul |
| the prover | code/prove_L4_v1.py | 204f3c32d5b6602e | itself |
| the settings | registers/SETTINGS_L4_V1.tsv | 15b19c15486aef2a | the input contract |
| the edges | registers/EDGES_L4_V1.tsv | 02e620f1512dc473 | 75 answers |
| the card | registers/CARD_L4_V1.md | the card beside (its INSTALL PASS line written by the install job) | |

## s3 THE STEPS
Reads the sealed layer 0B final of D; grades every fire; runs the 10 checks of CARD_L4_V1 section 6; seals; moves the pointer. A FAIL leaves the folder BUILDING (unsealed) and the pointer where it was.

## s4 HISTORY
8 Oct 2026: edition 1 (LAYERS). The old code (l4_gradings.py 44ed0d991b2bcf52, l4_gradings_v2.py 049c81b4676704e8) stays in daybuilds/l4_grading/code for the old era; nothing moved.
