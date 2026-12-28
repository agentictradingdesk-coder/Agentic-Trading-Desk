# SCOPE: UI2, the owner's UI (V2.0, UI seat, 30 Oct 2026)
Owner seat: UI. Reviews: paused by the owner (27 Oct 08:20Z): NOT REVIEWED. Earlier scope: docs/SCOPE_UI2_V1.md (28 Oct).

## Purpose and user
UI2 is the owner's window on the program, a local web page (http://127.0.0.1:<port>/). Four tabs, each a question:
- **Dashboard**: what changed in the market and the coins on the closed UTC day, and is everything running (run health)?
- **Day**: what did a built day look like, every metric of every coin, read from the lab days (lab3 format)?
- **Live**: the same charts for the open day, from the live layer.
- **News**: what is happening now (P1/P2 stories) and what is scheduled (the calendar)?

## In scope (V2.0)
- The 4 menu tabs above (faces dashboard, dayone, live, livelayer, news, calendar).
- Reading the data stores in the settings file through their owners' readers (lab3, the feed reader) or contract files; printing them.
- Two UI runtime stores, outside the home: the Live snapshot cache (U2_LIVE_CACHE) and the /api/ ask log (U2_API_LOG_DIR).
- A self-contained, portable home: everything it runs is inside it; one settings file per machine; proven by check, units, smoke and the
  isolation log (research-tool-design V4.15, H1-H21).

## Out of scope
- The 26 retired faces (Models, Cockpit, Gates, E1-E4, ...): their code stays in the dev home, the release does not serve them
  (their addresses answer 'no such face'). They read the old tree everywhere and are not proven.
- Computing any market value, band, signal or result (producers, QUANT and the lab do; the page prints). Writing any store another seat
  owns; running any producer. Research reads of /api/ pages (LAB1 ruling 22 Oct). Trading (PAPER F258). Remote access (127.0.0.1 only).

## Meaning of success
- Every tab answers on the real stores with no crash (ui2.sh smoke), the unit tests pass (ui2.sh units), ISOLATION OK (no file opened in
  the dev tree outside the home and the settings' data), nothing written in the home.
- A missing or late input is said in words (Unavailable, STALE_INPUT, not built), never drawn as zero; one stale table greys its own
  cells, never the page (DAYSTALE V1/V2, 30 Oct).
- Moving the tool to another machine changes one settings file only (settings/ui2_settings.json).
