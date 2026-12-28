# receipt: status (2026-12-07T20:39:01Z)

Step list: flow.toml. All steps passed: the tool may be used.

| step | part | what | who | passed | when | receipt |
|---|---|---|---|---|---|---|
| B1 |  | what the tool must do: SCOPE.md | builder | yes | 2026-12-07T13:03:36Z | none |
| B2 |  | coding rules and lessons | builder | yes | 2026-12-07T13:03:47Z | none |
| B3 |  | look up before building | builder | yes | 2026-12-07T13:04:19Z | none |
| B4 |  | build on top of what exists | builder | yes | 2026-12-07T13:04:24Z | none |
| B5 |  | the contract, generic | builder | yes | 2026-12-07T13:04:43Z | none |
| B6 |  | ARCHITECTURE.md, before any code | builder | yes | 2026-12-07T13:05:42Z | none |
| T1 |  | what must be tested | tester | yes | 2026-12-07T13:06:22Z | none |
| T2 |  | the tests before the code | tester | yes | 2026-12-07T13:18:05Z | receipts/receipts.parquet row 3: reopened test tests/test_receipt.py runs, ok, 2026-12-07T13:18:05Z |
| B7 |  | build | builder | yes | 2026-12-07T13:36:51Z | receipts/receipts.parquet row 27: level 1 pyright, ok, 2026-12-07T13:36:51Z |
| T3 |  | run every level | tester | yes | 2026-12-07T14:01:45Z | receipts/receipts.parquet row 74: level 5 planted faults in the code, ok, 2026-12-07T14:01:45Z |
| X1 |  | trial by a fresh agent | door | yes | 2026-12-07T14:03:55Z | receipts/receipts.parquet row 76: trial by a fresh agent (rechecked: the door compared PASS with pass case by case, its own fault; every value is in the receipt, code unchanged), ok, 2026-12-07T14:03:55Z |
| B8 |  | register | builder | yes | 2026-12-07T14:05:12Z | none |
