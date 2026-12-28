# ARCH REDESIGN L5 V2: layer 5 LEDGER on the new layers (LAYERS, 8 Oct 2026, PAPER F258)

Edition 2 of the document = V1 (ARCH_REDESIGN_L5_V1.md f518e53f765ec8fd) + code/prod_L5_v2.py (CARD_L5_V2.md): (1) THE SLICES in the twin (twin/L5_SLICE/<fire day>/slice.npz, int16, compressed, the cells with an answer): every layer 2 setting x side x set x axis, every answer of layer 4 (5 questions x 2 entries x 3 horizons), n and yes; the folder of D holds fire days D-1 (complete) and D (as of D); a window = a sum of slices, a floor or FOUND = a filter (CHOICE L5-2 A, FOR LAYERS 08:16:28Z); (2) the error in its centered form (LRUN's 21 Jul fault). Check L5.H12 SLICES EQUAL RECORD. Measured on LRUN's homes: 20 Jul 14.5 MB, 21 Jul 23.5 MB a folder; 10 s a day, 640 MB.

V1, carried forward:

Carried forward from the unit's existing document daybuilds/l5_ledger/ARCHITECTURE.md 7ae4456245bec9ea (s1 THE QUESTION, THE DEFINITION (1) to (9)), each change marked CHANGED; the store form of registers/LAYERS_DESIGN_V1.md section 2.

## s1 WHAT IT IS
THE QUESTION (carried forward, its currency CHANGED): "as of day D, which cells ... have PROVEN, on days they had not seen, that they pay, and does that list beat chance. Layer 5 writes ONE EDITION PER DAY and SELECTS NOTHING". CHANGED: "pay" is no longer money; . The score is each of the five D5 questions of layer 4.
THE DEFINITION:
(1) THE FIRES. CHANGED: layer 4's answers (not GRADINGS_L2's ref_net_pp); per side as layer 2 gives it (ALL, LONG, SHORT; on 20 Jul only ALL cells are SEARCHABLE) and per trade (FADE, RIDE). ENTRY (kept): a fire's answer is used only when known by the end of D.
(2) THE CELLS. CHANGED: the singles of layer 2 edition 2 (its SEARCHABLE cells on main axes of D), membership by layer 2's own functions; pairs and triples: not in edition 1.
(3) THE SCORE (kept, its x_t on a yes): pool_t = the share of yes of the side's fires on day t; x_t = yes_t - n_t pool_t; m = sum x_t / n; the day-clustered SE and z exactly as LEDGER_V2.
(4) THE EPISODES: not in edition 1 (layer 2's status already holds the episode floor).
(5) THE FLOORS AND THE LINE, (6) THE WORD, (7) THE CHANCE LINE, (8) THE VERDICT: NOT IN EDITION 1 (the owner's choice L5-1; CARD_L5_V1 section 7).
(9) NO LOOKAHEAD (kept): proved daily by L5.H02 and the time rule.
WHAT IT READS: the layer 1 home (through prod_L2_v2.load_day), the layer 2 final of D (L2_CELL), the layer 4 finals of the era days; registers/SETTINGS_L5_V1.tsv.
WHAT IT WRITES: <L5 home>/<D>_<tag>/: L5_CELL, L5_POOL, L5_ERA records, twin/L5_CELL, parts/, MANIFEST, HEALTH, SEAL; the pointer.
THE COMMAND: python3 code/prod_L5_v1.py day <D> --l1 <L1 home> --l2 <L2 home> --l4 <L4 home> --out <home> --tag <r tag>.

## s2 THE BASELINE
| piece | file | sha16 | test |
|---|---|---|---|
| the producer | code/prod_L5_v1.py | 5af46fd7adfb4723 | EDGES_L5_V1 37 answers; BREAKS 6 of 6; L5.H04 on the real days; T5 |
| the recompute apart | code/oracle_L5_v1.py | 6c3ae003f87a3a84 | equal on the edges |
| the prover | code/prove_L5_v1.py | 025a5682ae1faf65 | itself |
| the settings, the edges, the card | registers/SETTINGS_L5_V1.tsv, EDGES_L5_V1.tsv, CARD_L5_V1.md | SETTINGS b3226771c59fb508, EDGES fa2fa0408c1fa8ba, the card beside | |

## s4 HISTORY
8 Oct 2026: edition 1 (LAYERS). l5_forward.py d88552d1954a597f and the old receipts stay in daybuilds/l5_ledger for the old era.
