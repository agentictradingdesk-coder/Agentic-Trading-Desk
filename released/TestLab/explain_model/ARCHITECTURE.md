# ARCHITECTURE: explain_model V0.1 (builder6, 8 Dec 2026; status: REGISTERED at B8, equal to src/explain_model.py)

Sources: the ask (owner yes; owner choices), lab owner ruling 1 (testlab/rulings/explain_model_1.md), SCOPE.md, answers.toml, decisions.toml, B3 rows, RULES.md.

## 1. Identity
| field | value |
|---|---|
| tool | explain_model (testlab/tools/explain_model), V0.1, registered (B8) |
| area | test lab, analysis shelf job J5 (explanation) (ask) |
| owner seat | builder6; reviewers: keeper reviewer, tester (T1-T3) |
| related | testlab/keeper/make_real_cut.py makes the cuts (the only reader of the stores, through guard_v9g); testlab/tools/receipt run as a command (subprocess) |

## 2. Purpose and scope
- 2.1 Question: "what drove a fitted model's answer, overall and for one minute?" (ask).
- 2.2 Not done: chooses no readings, fits no model, re-implements no SHAP, no return after costs, never runs guard_v9g and has no --guard (ruling point 2).
- 2.3 User: a lab member explaining a model to the owner; reads shap_values.parquet, importance.parquet, the receipt.
- 2.4 Done: every row of --rows and every named reading has the SHAP value shap gives; base value + sum of SHAP = the raw answer for the row; a linear model gives beta_i times (x_i - background mean) (B3 proof row); a minute_t from 1 Jun 2026 stops the run.

## 3. Requirements
| id | the tool must | test |
|---|---|---|
| F1 | load the pickled model; explain every --rows row against up to 1,000 rows sampled from --background: TreeExplainer for trees, shap.Explainer for the rest | T2 |
| F1b | refuse a run with no --background, or with a background coin-day that is also an explained coin-day | T2 |
| F2 | write shap_values.parquet: coin, minute_t, reading, output, shap_value (raw scale), base_value, chance_pct (read only, yes/no models) | T2 |
| F3 | write importance.parquet: reading, output, mean_abs_shap | T2 |
| F4 | second lock: any minute_t at or after 1780272000 in rows or background stops the run, nonzero exit, message naming the minute (ruling point 2) | T2, test_real_* |
| F5 | on refusal: no data file, FAIL receipt with the error, exit non-zero | T2 |
| F6 | one receipt through testlab/tools/receipt | T2 |
| N1 | speed: never over 5 minutes (R11), receipt run_s | T3 |
| N2 | same output every time: sorted by key columns, fixed sample seed, no wall clock in data | T2 |
| N3 | parquet in and out (R3) | level 1 |
Constraints: testlab/.venv_analysis (ask); B4 imports shap, pyarrow, lightgbm, pickle, subprocess; the code also uses the standard library's argparse, datetime, hashlib, math, shutil, sys, tempfile, time, pathlib, typing (section 19). Laws: R3, R4, R7, R11, R12, R13, REAL GATE.

## 4. Context
make_real_cut.py (through guard_v9g) gives cut files; the caller names ROWS cuts, BG cuts (fitting days) and MODEL.pkl; explain_model checks the second lock, runs shap, writes two parquet files, then runs the receipt tool.

## 5. Data
- 5.1 Inputs: --rows and --background, one or more parquet files, comma-separated (cuts: one per coin-day, one row per minute; or a parquet of the model's own columns); read coin (string), minute_t (int64 unix seconds, minute end) and the --readings columns (float64 as stored; the code takes any integer or float column for a reading and an integer minute_t, and reads them as float64 and int64, so a real cut's float64 and int64 columns pass unchanged). --model pickle, only loaded.
- 5.2 Outputs (--out): shap_values.parquet (coin, minute_t int64, reading, output int64, shap_value float64, base_value float64, chance_pct float64 or empty); importance.parquet (reading, output, mean_abs_shap float64); the receipt.
- 5.3 Time: minute_t int64 unix seconds, minute end (ruling point 3); coin-day = (d0, d0+86400] UTC, a minute ending at 00:00 belongs to the day before.
- 5.4 Refusal writes only a FAIL receipt; a row with no value counts in n_fail, never filled.

## 6. Design
| layer | holds | contract |
|---|---|---|
| L1 arguments | parse argv | no machine path in code (R13) |
| L2 readers | pq.ParquetFile(...).read(columns=...) of coin, minute_t, readings; pickle load | read only, types as stored |
| L3 locks | missing column, non-numeric reading, minute_t from 1780272000, no background, shared coin-days | stops before L4 |
| L4 compute | sample up to 1,000 background rows (fixed seed); TreeExplainer(model, bg) or shap.Explainer(raw output, bg); chance_pct; mean of abs | shap only, nothing re-made |
| L5 writers | two parquet files, receipt command | data files only on success |
| L6 entry | main, exit code | refusal writes only FAIL receipt |
One process, one subprocess call (receipt); one shap call over all rows. Extension: N/A, "Keep it small" (ask).

## 7. Interfaces
The command (the card, answers.toml, word for word):
testlab/.venv_analysis/bin/python -B testlab/tools/explain_model/src/explain_model.py --model MODEL.pkl --rows ROWS.parquet[,ROWS2.parquet...] --background BG.parquet[,BG2.parquet...] --readings A,B,C --out OUT_DIR (ruling: testlab/rulings/explain_model_1.md point 6: --model the fitted model file, --rows the rows to explain, a cut or a parquet of the model own columns, --background a parquet of rows from the days the model was fitted on, no --background is refused; point 2: no --guard argument and guard_v9g is never run by this tool. --rows and --background each take one or more files, comma-separated, since a cut is one coin-day. --readings names the model input columns in the order the model was fitted on, generic: any coins, any readings named by the caller (ask). --model is loaded with pickle (B4 import list). Runs in the analysis env testlab/.venv_analysis (ask))
Exit 0 = both files and a PASS receipt written; exit 2 = refused (no --background, missing or non-numeric column, minute_t from 1780272000, background coin-day also explained, model that does not load or that shap refuses): only a FAIL receipt, the reason on stderr after "REFUSED:". Output files as 5.2. TOOL.json: N/A, the card holds the command.

## 8. Implementation
Python, shap, pyarrow, lightgbm as installed in testlab/.venv_analysis. R13 code rules, pyright and ruff clean. Shared code: N/A, shared base empty (B3).

## 9. Where everything is placed
Home: SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/explain_model.py (the only file of src/), tests/ (tester), receipts/ (keeper). Outputs in the caller's --out.
src/explain_model.py by layer: L1 parse, files_of; L2 read_files, load_model; L3 Refused, read_files type checks, check_cutoff, coin_days, the no-background and shared coin-day refusals in compute; L4 compute, explain, is_yes_no, chance, shap_rows, counts; L5 shap_table, importance_table, write_receipt, receipt_tool, sha16_file, input_fp; L6 main.

## 10. Settings
N/A: every path is an argument (R13).

## 11. Running it on the Mac
N/A: one command run by the keeper or caller, no service.

## 12. Tests
Tester's T2 tests; proof of meaning: additivity, linear known answer, planted change moves only its reading (B3 proof row); level 1, mutants, test_real_* on the four real cuts (ruling point 4) with a day edge.

## 13. Release and install
N/A: keeper step B8.

## 14. Operations
Watched by the receipt. Failures (late minute, model that does not load or shap cannot explain, bad column, no background) give a FAIL receipt and nothing else.

## 15. Safety
Input and model only read; nothing from 1 June 2026 on (R12, second lock).

## 16. Documents of the tool
SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions
All in decisions.toml, each with its source: owner choices (background, explainer, scale); the ask's words; input, time, arguments, lock, real sample: ruling: testlab/rulings/explain_model_1.md.
| decision | short |
|---|---|
| rows explained | every row of --rows |
| background | up to 1,000 random rows of --background (fitting days), never an explained coin-day |
| explainer | TreeExplainer for trees, shap.Explainer for the rest |
| scale | raw (log-odds for yes/no), chance_pct beside it, read only |
| several outputs | one set of rows per output |
| overall | mean absolute SHAP per reading and output |
| lock | minute_t from 1780272000 stops the run; no guard run, no --guard |
| input, time | cuts, minute_t int64 seconds, minute end |
| return after costs | not worked out |
| receipt | n_cases, n_pass, n_fail, result, pass line |

## 18. Words used
reading: a model input column named by --readings. output: shap's output index, 0 for one output. coin-day: coin and UTC day by (d0, d0+86400].

## 19. Risks, open questions, what to revisit
| item | when | who |
|---|---|---|
| standard-library modules (sys, argparse and the rest in section 3) not in the B4 list; level 1 passed at B7 with them | done B7 | keeper |
| sklearn needed in testlab/.venv_analysis to unpickle sklearn models (B3) | open | keeper |
| the seed of the background sample (N2) has no owner source: SAMPLE_SEED = 0 in the code | open | judge |
| exact non-zero exit code: 2 in the code | done B7 | builder |
| 3 planted faults survive, each named with its reason in the keeper's state (zip strict twice, a temp folder prefix) | named T3 | tester |

## 20. Release checklist
- [x] Every section filled or N/A (B8)
- [x] Every requirement has a passing test: proven at T3, receipt receipts/receipts.parquet (levels 2-4 and speed: 35, 1, 2 and 1 tests passed; 100% of src/ lines run)
- [x] Mutants caught: proven at T3, receipt receipts/receipts.parquet (60 planted, 3 survived, all 3 named)
- [x] Proof of meaning passes (additivity, linear known answer, planted change): proven at T3, receipt receipts/receipts.parquet (level 4 equal to the separate recount, 2 of 2)
- [x] test_real_* passes on the real sample: proven at B7 and T3, receipt receipts/receipts.parquet (5 passed on the four real cuts)
- [x] Verdict on real days, both halves: proven at V1, receipt receipts/receipts.parquet (real_first 1.0000 and real_second 1.0000, line 1.0)
- [x] Trial by a fresh agent: proven at X1, receipt receipts/receipts.parquet (both card outputs found, code unchanged)
