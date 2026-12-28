# Card: api_credit.py

- level: B
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault could spend past the free credit (the owner's money on the API account), let a member read the owner's API key, or stop every run from starting. It changes no data, no result and no live service.

## Purpose
Let the crew's unattended runs spend the owner's free API credit first. The owner stores the key once in the Mac's Keychain himself; nothing in the lab holds it. tools/start_agent.sh asks this tool, before each night run, whether the run goes on the key: yes while the key is in the Keychain and this month's spending on the key is under the stop line; then Claude Code gets the key from this tool's helper (Claude Code's apiKeyHelper setting), so the key never sits in a file, a variable a member's shell can print, or the chat. From the stop line to the end of the month the runs go on the owner's subscription again. The owner's board shows the month's spending.

## Requirements
- R1: The tool shall, with spent [--month YYYY-MM], add up this month's (UTC) spending on the key: for each run record work/*/records/STAMP_*.jsonl or ops/records/STAMP_*.jsonl (a run with no study) whose stamp falls in the month and whose requests went on a key (an api-request-route line whose credential is not "login"), the last totalCostUSD of its cost-state lines; and print the sum in dollars, the number of runs, and team.toml [usage] api_credit_usd.
- R2: The tool shall, with use, print "key" when team.toml [usage] api_key_keychain names a Keychain item that holds a key and the month's spending (R1) is below [usage] api_credit_stop_usd, and otherwise "login" with the reason (not set, no key in the Keychain, the stop line reached, or a record that cannot be read); it never prints the key.
- R3: The tool shall, with settings FILE, write into FILE (adding to its JSON settings when it holds some) apiKeyHelper = this tool's helper command with the lab's full path, and nothing else.
- R4: The tool shall, with helper, print the key from the Keychain item and nothing else, or exit 1 with nothing on its output when there is none.
- R5: tools/start_agent.sh shall, for a night run, ask use (R2) and, on "key", give the run the settings of R3 (merged into the settings file it already gives the member, if any); on "login", or when the tool fails, start the run as before, on the owner's login.
- R6: guard_bash shall refuse to every member a command that runs the Keychain program (security) or names a Keychain read (find-generic-password, find-internet-password, dump-keychain, a Keychains folder) or this tool's helper, so a member's shell never reads the key.
- R7: The owner's board shall show the month's spending on the key, its stop line and its total ("API credit: $X of $T this month; the crew's runs use it until $S"), or nothing when api_key_keychain is not set.

## Design
- inputs: team.toml [usage] api_key_keychain (the Keychain item's service name), api_credit_usd, api_credit_stop_usd; work/*/records/*.jsonl; the Keychain (through /usr/bin/security; --security PROGRAM in tests)
- outputs: printed lines; a settings file when asked (R3)
- reads: the run records, team.toml, the Keychain item (helper and use only)
- writes: the settings FILE named on its command line (R3), and its own count of the records it has read (ops/api_credit/records.json: size, time, on the key, cost per record), so a count reads only new records
- clock: the clock (the month, UTC), or --month in tests
- reuses: tools/team.py (team.toml); the cost figure Claude Code itself writes into each record (cost-state totalCostUSD)
- called by: tools/start_agent.sh (use, settings), Claude Code (helper, through apiKeyHelper), tools/board.py (spent), the owner (spent, use)
- the owner's step, once: security add-generic-password -a crew -s tradinglab-anthropic-key -w (the name in [usage] api_key_keychain) (it asks for the key; nothing on screen)
- not counted: a run still going (its record is kept when it ends); one run spends at most [usage] max_budget_usd

## Hazards
- H1: use | done when it should not be | the crew spends past the free credit on the owner's API account | guard: R1, R2
- H2: helper | done when it should not be | a member reads the key from its shell and writes it into a note or a commit | guard: R6, R4
- H3: use | not done when it should | the key is there and the credit unspent, yet every run goes on the subscription | guard: R2, R5
- H4: start | not done when it should | a fault in the credit check stops every run from starting | guard: R5
- H5: use | done when it should not be | the key printed into a hand-back or a log | guard: R2, R4
- H6: board | not done when it should | the owner cannot see how much of the credit is gone | guard: R7

## Review
