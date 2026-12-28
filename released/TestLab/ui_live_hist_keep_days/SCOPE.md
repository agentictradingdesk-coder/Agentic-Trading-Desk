# Scope: ui_live_hist_keep_days
Written by BUILDER8 at B1, 2026-12-12, from ASK.md (scribe's request and the lab owner's design; no ruling yet).

Details the job sentence stands on (from ASK.md):
- The new setting is U2_HIST_KEEP_DAYS in settings/ui2_settings.json: a whole number of day folders kept, counting today, at least 2. Missing, wrong or below 2: 2 is used.
- Example: trim on 2026-12-13 with 2: day=20261213 and day=20261212 stay, day=20261211 is deleted and does not appear in _old. Days are UTC days.
- The delete takes the place of the move to _old, only when live_keeper_only allows it, and only for a folder named day=YYYYMMDD directly under the history folder.
- A keeper that is not allowed to delete does what today's does, and deletes nothing more than today.
- hist_moves.log keeps one line a day with the deleted day and its size in GB.
- Days already in _old when the edition starts are not deleted by the new setting: asked to do so, it refuses. They stay under trim_once and U2_TRIM_KEEP_DAYS, unchanged.
- The number of days and the history folder both come from the settings file.
- It is built as a new file of the next UI2 edition; the released UI2_V2_119 is never changed.
- Speed: reads folder names only (sizes for the log line); one day's trim under 5 s.
- The real history folder is read only for names and sizes in the proof; no test deletes anything in it. The proof checks for one day that the export folders still hold it.

## Job
Gives the UI's live metric history its own keep setting, 2 days (today and yesterday), so a history day is deleted when it would otherwise move to _old, while the Live page's cache keeps its 7 days.

## Not its job
- It does not change U2_TRIM_KEEP_DAYS ("7"): the Live page's day picker and cache stay as they are.
- It does not delete the day folders already in _old: they stay under the present 7 day rule until it has emptied them, or Tidy takes them by its own dry run, receipt and hold.
- It does not touch the export folders the history is made from.
- It does not change what any page shows, and never recomputes the history's values.
- It does not install itself: Scribe installs the tested edition by the release procedure.

## Who calls it
The UI2 server's history trim (u2_livehist.py, u2_readers/live_hist.py), once a day at the UTC day change. Scribe decides from it that the history stops growing past two days.
