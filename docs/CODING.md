# How the crew's programs use the machine

why: book chapter 8

The crew writes programs every night, on the one computer that also holds your data and runs your recurring jobs. These are
the rules for what a program may take from that computer. A rule is here only if a program checks it; the check is named
beside it. How a result is reported, saved and recounted is in AGENTS.md and the checks listed there.

| rule | what it means | checked by |
|---|---|---|
| C1 | the program compiles | tools/check_code.py, after every edit (hook) |
| C2 | every file is opened in a with-statement, so it is closed even when the program fails | tools/check_code.py, after every edit |
| C3 | no error is swallowed: no bare "except:", no "except Exception: pass" | tools/check_code.py, after every edit |
| C4 | every loop has a way out: no "while True" without a break, return or raise | tools/check_code.py, after every edit |
| C5 | a table is read by naming its columns (usecols= or columns=), never whole | tools/check_code.py, after every edit |
| B1 | a program that reads the data runs under a budget of memory and time, and is stopped when it passes it | tools/run_budget.py (team.toml [budget]) |
| B2 | no more budgeted programs at once than [budget] max_runs | tools/run_budget.py refuses one more |
| S1 | in-between files go to work/<study>/scratch/ or scratch/; results/ holds only what a report or a saved command names | tools/tidy.py report lists every result file nothing names (UNREAD) |
| S2 | what a program leaves behind is made again by its rule, or it is kept | tools/tidy.py plan (team.toml [tidy]) |

When a program is stopped for its budget, do not raise the budget: read the data in pieces, or only the columns and months
the question needs, and run it again. A budget is changed by the owner, in team.toml, with the reason in docs/CHANGES.md.

A speed change is measured, not guessed: run the old and the new program back to back through tools/run_budget.py, more than
once, and claim no gain smaller than the spread between the repeats. Both lines are in docs/BUDGET.csv.
