# 15. Infrastructure and runs

## 15.1 Why

Everything runs on one research computer: the recorders day and night, the nightly build, every agent's jobs, the tests
and the releases. One heavy job can starve the rest, and a recorder that falls behind loses data for good. The November
design (written jobs with door checks, a heavy-job slot, a runner outside the sandbox) still holds. December added the members and programs that watch it.

## 15.2 Who watches what

| Watch | By | How often |
|---|---|---|
| A run that hangs | the watchdog around every crew run | stopped and started again after 10 minutes with no work, 3 times at most |
| Disks and drives | Tidy's round | every hour |
| Memory and swap | Tidy's memory alarm | every minute |
| One heavy job at a time | Tidy's check across all members | every hour |
| Finished recorder days moved off the main machine | Tidy's feed day move | every night |
| The nightly build | Baker's watch | every hour, plus a morning check |
| The live services and the screens | Scribe's live check | every hour |
| Anything stuck in the test lab | the flow guard | every minute |

## 15.3 A heavy job

```mermaid
flowchart LR
  J["A heavy job"] --> B["Speed budget first: one unit timed, multiplied; over 5 minutes means redesign"]
  B --> C["Run with a memory and a time cap"]
  C --> T["Tidy's alarm watches memory every minute"]
  T -- "memory or swap over the line" --> S["Flagged at once to Tidy, which stops it"]
  C --> D["Done: output marked finished, Tidy cleans the test output"]
```

## 15.4 Rules

- One heavy job at a time on the machine, always with a memory and a time cap.
- Each member cleans up its own test output when the test is done.
- Nothing is deleted outside an agent's own working files; old copies are set aside, never removed.
