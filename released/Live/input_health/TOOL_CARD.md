# input_health: tool card

Edition: LIVE_INPUT_HEALTH_V0_3 (dev home team/LIVE4/homes/input_health; name the next edition here).

> At this second, is each input of a strategy usable, and may the strategy act now in this phase? One contract row per input (its
> limits), one card per strategy (which inputs each phase needs, which may be carried). The caller (a strategy engine) hands it every
> arrival with two times: event_ts (what the value describes) and avail_ts (when the caller could first read it), and asks a verdict
> before every action. Pure: no I/O, no clock, so the same calls give the same answers in replay and live. Owner seat: LIVE4. Paper only.
> Every command: `TOOL.json`. Every field: `DATA_DICTIONARY.tsv`. How to add a strategy, an input, a limit: `REGISTER.tsv`.

## In one line
`StrategyHealth.verdict(phase, now, coin)` answers VALID, DEGRADED (a carried input the phase allows) or INVALID (a required input
UNKNOWN, RECOVERING or STALE, a carry the phase does not allow, or the health not fed for health_max_silence_s), with the reasons.

## Use it when
- a live strategy must refuse a new entry, a fill or a timed exit while an input it needs is stale, missing or recovering;
- you add a strategy: one card `strategies/<STRATEGY>.json`, no code (`REGISTER.tsv` IH01);
- you add an input or change a limit: one contract row (IH02, IH03);
- you need the holes of an input or the first second live saw it (window rules: `holes()`, `first_seen()`).

## Do not use it for
- recording, refilling or judging raw recorder streams (Live/feed, Live/feed_refill, feed health);
- computing metrics (Live/live_inputs, Live/live_layer);
- deciding trades: it only blocks; the engine decides what a refusal means (the engine: SKIP INVALID_OPEN, no TIME exit while PX3S is not FRESH);
- choosing limits: STRATEGY rules them; most are CODE_NEED or UNMEASURED today (contract column limit_source).

## Run it
From the release folder (or a writable copy of it); no settings file is read by the command in this edition.

| command | does | exit |
|---|---|---|
| `bash input_health.sh check` | loads the contract and every card; path scan of code/ | 0, 2 refused, 3 path |
| `bash input_health.sh units` | 24 planted tests, the agent files guard, 10 mutants (temp copies only) | 0 UNITS PASS, 3 |
| `bash input_health.sh version` | prints the edition | 0 |

Pin the interpreter with `PYTHON=/Library/Frameworks/Python.framework/Versions/3.11/bin/python3` (the live env); runner jobs run at nice 20 (units pass there: T2A receipts).

## Use it from an engine (IH04)
```
sys.path.insert(0, HOME + '/code'); import contract as IC, health_core as HC
con = IC.load_contract(HOME + '/contracts/INPUT_CONTRACT_V1.tsv')
H = HC.StrategyHealth(con, IC.load_card(HOME + '/strategies/EXAMPLE.json', con), health_max_silence_s=10)
H.observe('PX3S', 'MARKET', event_ts, avail_ts)          # every arrival
v = H.verdict('open', now, coin)                          # before every action; v.word, v.reasons
for line in H.log_lines: write(line)                      # then H.log_lines.clear()
```

## Read its lines
- `HEALTH`: `<now> HEALTH <code> <scope> <old> <new> <age>`, one per state change.
- `VERDICT`: `<now> VERDICT <strategy> <phase> <coin> <DEGRADED|INVALID> <reasons>`; a VALID verdict writes no line.
- `counts[(day, phase, reason)]`: refusals per UTC day. Fields: `DATA_DICTIONARY.tsv`.

## Refusals
A bad contract or card stops at load (ContractError naming the line, code or key). A bad observe() call (unknown code, wrong scope,
non-finite time) raises ValueError. A state asked before the kept history raises ValueError (never a guessed answer).

## Known limits of this edition
Limits for the first strategy: ALARMS 71 s, PX3S 6 s (CODE_NEED), SLOW_LEVEL 120 s fresh (UNMEASURED) and 3600 s carry (RULING d). No state is kept
across a restart (every input starts UNKNOWN). The card's overrides are refused. No log writer, settings loader or check-log command
here: the caller writes the lines (ARCHITECTURE.md sections 6.1 and 7.1).

## New in V0.3 (GPT REVIEW M1-M7)
- `observe(..., rev=n)`: a corrected value of the same event second; `known_rev()` says which revision was known at a second; a revision never makes an input fresher.
- A sample whose event second is more than 1 s after its arrival is refused and logged (`REFUSED_SAMPLE ... FUTURE`), never applied.
- Contract V2 (`contracts/INPUT_CONTRACT_V2.tsv`): `upstream` (a derived input takes the worst state of its upstream inputs: reason `D:STALE(Q)`), `window_s`, `publisher`.
- `snapshot()` + `snapshot_usable()`: a health snapshot read by another process expires (`SNAPSHOT_EXPIRED`).
- Card `observed`: inputs shown and logged but never gating (the first strategy: its five entry readings); `load_card(..., declared=...)` refuses an engine input the card does not name.
- HEALTH lines carry an 8th field: the upstream code that made a derived input worse (empty otherwise).
- `tests/oracle_check.py`: an independent checker of an action record (NO_ROW, MISSING_VERDICT, WORD_DIFFERS, ACTED_ON_INVALID, NOT_TAKEN, NO_OPPORTUNITY).
