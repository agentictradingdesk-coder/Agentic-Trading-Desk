# Ruling 1, passline_ledger, 7 Dec 2026 17:05Z (the keeper's technical ruling)

Dispute (T2, 16:59Z): the receipt tool refuses an empty pass_line and pass_line_utc, but stamp, count, a refused try and a
stopped read judge no pass line of their own.

Ruling: the test stays (contract C10: every command writes one receipt). Every receipt of this tool names, as its pass_line,
the contract line the command applied (for example "C3/C4: a try before the newest stamp of its pair is refused"), and as
its pass_line_utc the time the contract was fixed: B5 passed its review at 2026-12-07T16:04:45Z (receipts row of B5).
So R8 holds (the pass line is written before every run). No test changes; the builder codes this at B7 and records it in
decisions.toml with source "ruling: testlab/rulings/passline_ledger_1.md".
