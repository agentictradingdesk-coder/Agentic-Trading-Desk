# The first exchange answers with an old value

**How you know.** untrusted lines "value N minutes old (limit 90)"; the price repeats; the src_time column stops moving.
**What the desk already does.** A value older than fresh_minutes is never decided on, at its hour or as "the hour
before" a drop, so the first fresh hour after a frozen stretch is not mistaken for a drop. An exit value that is too
old, or no longer matches the second exchange, leaves the trade unsettled.
**What you do.**
1. Open the incident: `python3 tools/incident.py open "values stale" --ops ops --runbook stale_values`.
2. Check the recorder's own health file (HEALTH_NOW.json: last message per source). A recorder that is alive but
   reading nothing new is still an outage.
3. Open trades: as venue_down.md, step 4.
4. Ask Scribe for the incident note.
**Do not.** Lower the age limit's guard by editing the src_time column or the settings.
**All clear.** Two hours in a row of values younger than 10 minutes, confirmed by the second exchange.
