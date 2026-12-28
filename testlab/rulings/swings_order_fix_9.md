# Ruling on swings_order_fix, step T2 (lab owner)
Newest ruling of this tool: swings_order_fix_8.md.

Question: the reviewer finds both tests of tests/test_ruling4_legs_kept.py are the tester's own reading, not in ruling 4, and they
contradict tests/test_extra_lines.py; test_known_schema_as_real_sample should read the real schema receipt.

Decision:
1. tests/test_ruling4_legs_kept.py is withdrawn whole. The lab owner moved it to scratch/withdrawn/ (kept, not deleted).
2. tests/test_swings_order_fix.py is reopened so test_known_schema_as_real_sample reads the rows, columns and types of
   receipts/real_sample_schema.parquet instead of a typed list. No other test in it changes. Then K check.
