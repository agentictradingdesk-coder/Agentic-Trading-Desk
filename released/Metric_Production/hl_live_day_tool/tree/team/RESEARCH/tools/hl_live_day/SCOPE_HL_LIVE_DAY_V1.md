# SCOPE hl_live_day V1 (QUANT, 2026-10-28). NOT REVIEWED.

## Why (the owner, verbatim, 28 Oct)
- "The dashboard should never be blind to anything" (on the HL parts refused for Jun to Oct 2026).
- "You can create the tool to build and layers incorporates it to the daily intelligence dashboard routine" (~11:30Z).

## The question it answers
What did Hyperliquid's own accounts do on the last complete UTC day: liquidations, taker flow by account size, positions opened and
closed, open interest, long and short accounts, top 100 positioning, price. The same five parts the research builds make (X1.HLPX,
X1.HLLIQX, X1.HLFLOWX, X1.HLPOSM, X1.HLPOSX), for days the research tools refuse by design (Jun 2026 on is BLIND for research).

## In scope
| Area | What |
|---|---|
| Input | the node files LIVE4's hl_node_sync_v1 copies (SEAGATE8 hl_node_data: D, and D+1 hour 0 for D's last blocks) |
| Conversion | the team's ONE reader hl_node_read.convert_many, unchanged, into a LIVE columns root (SEAGATE8 hl_live_cols) |
| Build | the team's HL producers build_hl_period_v2.execute, unchanged, full validation, into the LIVE store ${HOME_DIR}/volat_store/live_hl/days (lab_days format) |
| Gates | the research gates (A45 date window, BLIND law, MAC_STORE, isolated-output rule) are swapped for live ones only inside the process, then restored; the HL release identity is recorded, not a stop |
| Proof | equality gate: rebuild a day that lab_days already holds and compare every array (A: build only, 10 Feb 2026; B: convert + build, 22 Oct 2026) |
| Daily | LAYERS' hourly tick runs it for D after the HL sync of D and D+1 hour 0, before intel_day_v3 |
| Reader side | intel_day_v3 reads X1.HL* from the live store first, lab_days otherwise (settings v3.live_overlay) |

## Out of scope
Research use of the live store (the research tools never read it; it is not lab_days). Today so far (intraday). Mar to May 2026 (LOCKED,
refused). Editing any released HL file. Re-pinning the HL release after the lab3 changes (LAB1's).

## Open
Review (paused). LAB1: the HL release pins vs today's lab3 (drift found 28 Oct, J20263229). DSK: the live store grows about 245 MB a day on the Mac.
