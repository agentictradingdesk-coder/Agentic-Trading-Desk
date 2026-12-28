# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_9.md.

Question: T2 asks for a failing made-up test in test_real_ruling7.py.

Decision: read ruling 9, which replaces that part of ruling 8. Move the 2,000-file test into tests/test_openlog_pack.py (the reopened
file) and delete tests/test_real_ruling7.py. With no added file, K check runs the reopen path with no "fail on the old code" demand.
No owner tick is needed or given.
