# The first exchange is up and wrong

**How you know.** untrusted lines in the paper ledger: "contradicted: price below its own low", or "second exchange
N% away". Often one coin only; the price may look like a sharp drop.
**What the desk already does.** paper.py checks every drop it would decide: the price at its hour and the hour before,
each not below its own low and within venue_gap_pct of the second exchange. A drop that fails gets an untrusted line,
never a decision. A trade whose exit value fails the same check is written unsettled.
**What you do.**
1. Open the incident: `python3 tools/incident.py open "exchange wrong" --ops ops --runbook venue_wrong`.
2. Look at both exchanges' rows for the coin: which one moved? If the second exchange is the odd one, the check is
   refusing good values: set HALT (halt_and_resume.md), because the desk cannot tell which one to believe.
3. Open trades: leave them unsettled; when both agree again, run `incident.py gap` and note it (`--flag money`).
4. Ask Scribe for the incident note.
**Do not.** Raise venue_gap_pct during the incident to let decisions through (a change made in panic; change.py refuses a looser setting anyway). Do not delete the wrong rows: they are the evidence.
**All clear.** Two hours in a row where the coin's price is above its low and within the limit of the second exchange.
