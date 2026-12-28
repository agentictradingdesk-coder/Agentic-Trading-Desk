# DATA_LAYOUT_V1: where UI2's data lives, and where new data goes (UI seat, 28 Oct 2026)
The row-by-row map is DATA_MAP_V2.tsv (V2.31; each place's machine contract in contracts/); the one place each path is written is settings/ui2_settings.json.

## The four places
| What | Where | Rule |
|---|---|---|
| UI code, settings tables, tests, tools, docs | team/UI2 (the repo, this folder) | nothing else lives here; no data, no caches, no receipts |
| UI-owned runtime data (the live snapshot, the request log) | ${HOME_DIR}/volat_store/ui2/<name>/ | written only by UI2; the Mac mini's own disk (never WDBLACK: it can disconnect) |
| Data the UI reads from other seats | ${HOME_DIR}/volat_store/<name>_days/day=<YYYYMMDD>/<NAME>_<YYYYMMDD>.<ext> + RECEIPT_<NAME>_<YYYYMMDD>.json | THE RULE for every new source (below) |
| Running-process state the UI reads (recorder, news, live layer) | the process's own state folder (DATA_MAP rows) | written whole (tmp + replace) by its owner; the UI only reads |

## THE RULE for a new source the UI shows (model: QUANT's intel_days)
1. One folder per day: `<store>/day=<YYYYMMDD>/` on ${HOME_DIR}/volat_store (the Mac mini, not WDBLACK).
2. One data file per day and a receipt beside it: `<NAME>_<YYYYMMDD>.<json|lab3 part>` and `RECEIPT_<NAME>_<YYYYMMDD>.json` with at least
   `status` (COMPLETE, PARTIAL or FAILED), the data file's sha16, the code sha16s and the input sha16s.
3. Files written whole (tmp + os.replace); a rebuilt day moves the old folder aside (`day=<D>.aside_<UTC>`), never deletes it.
4. The UI shows the newest day whose receipt is COMPLETE or PARTIAL and whose sha16 matches; anything else is named on Run health.
5. A contract document (keys, units, how to print, reason words) beside the writer's code, named in DATA_MAP_V2.tsv, and a machine contract in contracts/ that bash ui2.sh contracts checks (V2.31).
6. A new source = a new settings key + a new DATA_MAP row + a reader in UI2 with planted tests, in one landing.

Example of the rule in use (28 Oct 2026): QUANT's ${HOME_DIR}/volat_store/intel_days_v3/day=<D>/INTEL_<D>.json + RECEIPT, rebuilt
days moved aside as day=<D>.aside_<UTC> (the UI ignores them).

## Known exceptions (kept, not to grow)
- news state (`_feed_ssd/news_class_v1/state`, LIVE5): two whole files of a live process; fine as a process state.
- the recorder (`_feed_ssd/feed_v2`, LIVE4): segments and health lines of a live process.
- the legacy root (`U2_FORENSICS_ROOT`): the chain badge and the retired tabs; frozen.
