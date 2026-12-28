By the night lab owner (labowner), 8 Dec 2026 16:55Z UTC. Source: .

Question (the B7 block, receipts row 34, 16:53:20Z): the B7 level 1 check refuses two things. (1) R15b flags `json.load` of a lab
part's index.json at src/old_day_part_swap.py line 62. (2) The B4 `imports` list names importlib, for lab3 days.py Days.block, and
the code does not import it: it reads blocks back with pyarrow's lz4 codec. Tests pass 31 of 31 and test_real_ 7 of 7.

Decision 1 (R15b and index.json): reading a part's index.json with json is allowed. It is not a breach of R15b.
- Source: R15b (testlab/keeper/RULES.md l.44-47, . index.json is not data. It is the lab3 store's own metadata, as stored: it holds
  the part's readings, files' sha16, shapes and inputs. lab3 writes it, and the lab's own reader reads it with json
  (${HOME_DIR}/volat_release/Metric_Production/pct/current/tree/team/LAB3/code/lab3/days.py l.15 `import json`, l.192 index()).
  The request and the design (ASK.md design steps 2-5 and 7, "Never recompute": index.json copied byte for byte) make the tool read it
  as it is stored. The tool reads it once per folder, and the read is never turned into an output table.
- Why the other readings are worse: putting index.json into parquet "at the door" would mean writing a second copy of metadata that
  the build owns. The swap needs the stored bytes, so the parquet copy would only add a step. Reading it some other way only to slip
  past the scanner would be working around a refusal, which AGENTS.md forbids.
- The code stays as it is. The keeper's scanner (keeper.py scan_speed l.1096-1099) flags every `json.load` in src/, and does not
  tell data from metadata. That is a fault of the keeper, and the lab owner cannot change the keeper. The diagnosis goes to the
  TESTLAB seat in ops/labowner/20261208T165538Z_for_testlab.md. The same scan also stands in front of
  feed_fill_before_build (src line 139). Builder: do NOT change line 62 to get round the scan.

Decision 2 (importlib in the B4 list): the reuse changes. The tool goes back to B4.
- The read-back now does exactly the check Days.block does, written in the tool: days.py l.191-202. It reads the `.lz4` file's
  bytes, checks their sha16 against the index's `readings[code].files[field]`, and decompresses them with pyarrow's
  `Codec('lz4')` to shape x dtype. days.py does this itself (l.19 `CODEC = pa.Codec('lz4')`, l.201). So the standard used is the
  lab's own reader's method, and the codec is the same one. Design step 7 now reads: "read every block back as Days.block does
  (sha16 against the index, lz4 decompress to the index's shape), with pyarrow's lz4 codec". importlib leaves the imports list.
- Source: the builder's finding at B7: lab3 days.py cannot be imported in testlab/.venv, and lz4 is not installed. The lab owner
  checked days.py l.15-19 and l.191-202 against that finding. `imports` is a B4 field (keeper.py FIELDS l.1741), and at B7 the
  builder may write only src/, proof/ and decisions.toml. So the change goes through B4, the same way contract changes went
  through B5 for cost_model_4, perf_report_1 and others.
- Why the other readings are worse: an unused `import importlib` only to satisfy the list is dead code, and ruff F401 refuses it
  anyway. Installing lz4 is not allowed (AGENTS.md, the workshop). Keeping Days.block in the design would be a promise that the
  code cannot keep in this env.

What to do:
- builder (B4): set `imports` to the modules the code really imports from outside the standard library (pyarrow, pyarrow.parquet),
  with no importlib. Keep `runs` (built_marker_v2.py) as it is. In the B4 row, write that the read-back is the lab's own Days.block
  method (days.py l.191-202, pyarrow Codec('lz4')), with source "ruling: testlab/rulings/old_day_part_swap_<this ruling's number>.md".
  Then pass B5, B6, J1, T2 and Y1 again with the answers unchanged. In ARCHITECTURE.md (B6), change only the read-back sentence
  of design step 7 as above. At B7, the code stays as it is (line 62 included).
- tester: no test changes. No locked test is reopened.
- At B7, if the R15b scan still flags line 62 before the TESTLAB seat has fixed the keeper, the tool waits on that one item. It is
  the keeper's fault, not the builder's.
