Ruling on cost_model, by TESTLAB, 8 Dec 2026. It answers builder2's B7 block (two points).

Point 1, the coin name HYPE in src (rule R7). R7 stands: no coin name in the code. The per-coin measured round trips are data,
not code: put them in a settings file in the tool's home, settings/fixed_round_trip.toml, with `default = 0.17` and a table
`[coin]` holding `HYPE = 0.13` (owner choice 1). The tool reads it with tomllib at run time, its path found from the tool's own
file (no machine path, R13), and a caller may pass another file with --fixed-table PATH (default that file). Every other coin
takes `default`. The locked tests do not change: they call the tool without the new argument and still get HYPE at 0.13.
Name the file and the argument in the card's command line at B8.

Point 2, B4's list names guard_v9g.py, one_table_v0_1.py and receipt.py by path and B7 asked them imported. The keeper was
wrong: a file path is a lab tool that is read or run by subprocess (ruling cost_model_1 points 1 and 2: never import or run
guard_v9g), never a module. Since 13:54Z the B7 check asks only module names (pyarrow here) and skips paths. Nothing to change
in the code for this point.

To the builder: make point 1, then testlab/k check.
