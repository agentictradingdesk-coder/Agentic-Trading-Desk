# Neither exchange publishes

**How you know.** Pages A10 for both sources; no new rows in prices_ or venueb_.
**What the desk already does.** Nothing to decide on, nothing filled. Open trades whose exit hour has no price are
written unsettled when a later hour arrives.
**What you do.**
1. Open the incident: `python3 tools/incident.py open "both exchanges down" --ops ops --runbook both_down`.
2. Check your own side first: the network, the machine's clock (A8), the disk (A9). Two exchanges failing at once is
   rarer than one machine failing.
3. Set HALT if the outage is on your side or you cannot tell (halt_and_resume.md): when prices return you want to look
   before the desk decides.
4. Open trades: as venue_down.md, step 4.
**Do not.** Use any third price source that is not in the feed; the paper record must stay what the desk could see.
**All clear.** Both exchanges publishing and trusted for two hours; HALT lifted by halt_and_resume.md.
