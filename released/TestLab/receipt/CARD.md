# receipt: tool card (RECEIPT_V1_1)

## What it does
Write exactly one receipt per lab check, always in the same fixed shape, as a parquet file: tool name and version fingerprint, check name, input fingerprint, the pass line and when it was written, the result with its counts, and the run duration.

## Command
`python src/receipt.py DRAFT_PARQUET RECEIPTS_DIR`

## Inputs
one-row draft parquet from the check: tool str, tool_fp str (sha16 of the tool code), check str, input_fp str (sha16 of the input), pass_line str, pass_line_utc timestamp s UTC, started_utc timestamp s UTC, result str PASS or FAIL, n_cases int, n_pass int, n_fail int, run_s float seconds

## Outputs
one receipt: one run of one check on one tool edition and one input, in the fixed receipt schema, written once and never rewritten  Key columns: tool,tool_fp,check,input_fp,started_utc. Receipt: tool,tool_fp,check,input_fp,pass_line,pass_line_utc,started_utc,result,n_cases,n_pass,n_fail,run_s,written_utc.

## Limits
Real days: . Imports: pyarrow,pyarrow.parquet. Mutation survivors: receipt.x_main__mutmut_4 // receipt.x_main__mutmut_5 // receipt.x_main__mutmut_6 // receipt.x_receipt_bytes__mutmut_5 // receipt.x_receipt_bytes__mutmut_7 // receipt.x_receipt_name__mutmut_19 // receipt.x_receipt_name__mutmut_3 // receipt.x_refuse__mutmut_7 // receipt.x_refuse__mutmut_8 // receipt.x_schema_faults__mutmut_17 // receipt.x_to_seconds__mutmut_17 // receipt.x_to_seconds__mutmut_19 // receipt.x_value_faults__mutmut_18 // receipt.x_value_faults__mutmut_19 // receipt.x_value_faults__mutmut_3 // receipt.x_value_faults__mutmut_34 // receipt.x_value_faults__mutmut_46 // receipt.x_write_receipt__mutmut_17 // receipt.x_write_receipt__mutmut_4 receipt.x_main__mutmut_4: usage text wording, the contract section 6.5 fixes exit 2 and usage on stderr, not the exact words, and the tests check both // receipt.x_main__mutmut_5: usage text case only, same as main_4 // receipt.x_main__mutmut_6: usage text upper case, usage is still found case-blind, wording not in the contract // receipt.x_receipt_bytes__mutmut_5: equivalent, from_arrays with RECEIPT_SCHEMA gives written_utc the receipt time type whatever the array was inferred as, type and value are checked by tests // receipt.x_receipt_bytes__mutmut_7: equivalent, same as receipt_bytes_5, the type argument dropped and the schema sets it // receipt.x_receipt_name__mutmut_3: key8 separator changed, the contract sections 5.2 and 6.3 fix key8 as 8 hex from the key columns, not the separator, tests check the shape and that each key column changes it // receipt.x_receipt_name__mutmut_19: equivalent, UTF-8 and utf-8 name the same codec // receipt.x_refuse__mutmut_7: joiner between fault texts, the contract says every fault named after REFUSED, not the separator, the tests check each name is there // receipt.x_refuse__mutmut_8: end of the REFUSED line, wording, the contract fixes REFUSED and the named faults on stderr, both checked // receipt.x_schema_faults__mutmut_17: fault text wording, the word order is still in it and checked, exact words not in the contract // receipt.x_to_seconds__mutmut_17: equivalent, pyarrow cast with safe None uses the safe default, so a lost fraction still raises, checked by test_extra_fraction_of_second_refused // receipt.x_to_seconds__mutmut_19: equivalent, safe argument dropped, safe is the default // receipt.x_value_faults__mutmut_18: fault text wording, the field name result is still in it and checked // receipt.x_value_faults__mutmut_19: fault text case only, field name result still in it // receipt.x_value_faults__mutmut_3: equivalent, faults is empty at that line because nulls returned before, so assign and add give the same list // receipt.x_value_faults__mutmut_34: fault text wording, the field name n_cases still in it and checked // receipt.x_value_faults__mutmut_46: fault text wording, the field name run_s still in it and checked // receipt.x_write_receipt__mutmut_17: equivalent, None and False are both false for the cleanup test // receipt.x_write_receipt__mutmut_4: equivalent at the output, the time is stored in the seconds type so one microsecond is dropped, the stored written_utc is the same second, checked by test_extra_write_receipt_written_utc_is_now_to_the_second

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes"}. Judge: .

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by None, tested by None,
kept by the TESTLAB seat.
