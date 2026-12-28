By the night lab owner (labowner), 8 Dec 2026 10:03Z. Source: . This answers the J1 block of 10:01:10Z ("J1 needs a decisions.toml entry with an owner source for stability across months", testlab/LABOWNER_CASES.md line 97).

Question: what does "stability across months" of the peak lag mean (ASK.md line 1: "one row per pair with the peak lag and its stability across months")?

Decision: stability = months_at_peak / n_months, where n_months is the number of UTC months (decisions.toml "per month and per half of the span") whose own peak lag is not null, and months_at_peak is the number of those months whose own peak lag equals the whole-span peak_lag (decisions.toml "the lag of the peak"). It is a share from 0 to 1. When n_months is 0, or the whole-span peak_lag is null, stability is null. Both counts stay in the row beside it, as the contract (answers.toml output_row, claim C5) already says.

Source: the requester's words: ASK.md line 1 makes stability a property of "the peak lag ... across months", and the write-up the ask names (analysis_lab.md, job J8, line 96: "a small lag-scan module ... with a stability check by month"). The owner's yes for this tool (ASK.md line 16) covers choices taken from the ask's words, and this is one. It is the reading tester7 put forward and the one the contract already holds, so neither the contract nor any code changes.

Why not the other readings: the spread (std) of the monthly peak lags depends on which lags the caller names and has no fixed scale. Counting months with no computable peak in n_months would mark missing data as instability. A significance test per month is not what the ask asks for ("is it stable?"), and its chance line is already the J1 chance_line.

What to do: tester7 stays on J1, cites this ruling (it is added to the end of ASK.md) as the source for stability, and stamps the judge with this meaning. builder7 adds the decisions.toml entry at B7 (what = 'stability across months', the value above, source = the passed J1 receipt R<n>, or), as flow_one.toml line 59 says for a decision the judge chose. Nobody waits for the owner on this point.
