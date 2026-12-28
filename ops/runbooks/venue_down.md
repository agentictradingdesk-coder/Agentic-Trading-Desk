# The first exchange is down

**How you know.** A page: A10 (a source silent), or hours missing from prices_<month>.csv while venueb_ goes on.
**What the desk already does.** paper.py decides nothing at an hour with no price and never fills one: the move from
"the hour before" does not exist, so no drop is seen. A trade whose exit hour has no price is written unsettled, never
settled at a later price.
**What you do.**
1. Open the incident: `python3 tools/incident.py open "exchange down" --ops ops --runbook venue_down`.
2. Check the second exchange's table is still growing. If it is not, this is both_down.md.
3. Do not set HALT for this alone: there is nothing to decide on, and HALT would hide the hours as halted, not missing.
4. Open trades: leave them unsettled in the ledger. When prices come back, run `python3 tools/incident.py gap <study>
   --feed <feed>` and note the result in the incident (`incident.py note ... --flag money` if any trade was caught).
5. Ask Scribe for the incident note (times from the logs, to the second; cause only with a log line behind it).
**Do not.** Fill the gap from the second exchange; settle at the first price after the gap; restart the recorder twice.
**All clear.** Two hours in a row with prices from both exchanges, trusted. Close: `incident.py close <id>`.
