# input_health (Live)

Edition: LIVE_INPUT_HEALTH_V0_3. One rule set, shared by every live strategy, that says at each second whether each input a strategy
needs is usable (FRESH, CARRIED, STALE, RECOVERING, UNKNOWN) and whether the strategy may act now in a phase (open, fill, exit):
VALID, DEGRADED or INVALID, with the reasons written down. Paper only: it only blocks actions, it never places one. Owner: LIVE4.

Asked by the owner. First user: Live/engine (its gates are off until its settings name an input_health home); next: every other strategy.

Start with `TOOL_CARD.md`: what it answers, how to use it, how to read its lines. Every command and API call: `TOOL.json`. Every file it
reads and every line field it hands back: `DATA_DICTIONARY.tsv`. How to add a strategy's health card, an input or a limit:
`REGISTER.tsv`. Design and its limits: `ARCHITECTURE.md`. Editions: `CHANGELOG.md`.

```
bash input_health.sh check      # contract and every card load; no machine path in code/
bash input_health.sh units      # planted tests, GPT M1-M7 tests, agent files guard, 15 mutants
bash input_health.sh version
```

Layout: `code/` (contract.py, health_core.py: standard library only, no I/O, no clock), `contracts/INPUT_CONTRACT_V2.tsv` (one row
per input; V1 kept for V0.2 callers), `strategies/<STRATEGY>.json` (one card per strategy), `settings/SETTINGS_EXAMPLE.env` (the keys a caller sets), `tests/` (oracle_check.py: the independent checker of an action record, tests only).
