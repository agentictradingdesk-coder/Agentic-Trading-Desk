# Scope: mac_watchdog
Written by Builder 3, 2026-12-12, from ASK.md and lab owner ruling 1 (testlab/rulings/mac_watchdog_1.md).

## Job
Run every 30 s (or one round with --once) on the watching Mac and write, for each of the four checks main_up, recorder, paper and live, one row with state OK or DOWN, since (the time of the last good reading the check can see, else the round time) and detail (age in s, or connect time in ms for main_up), logging one tsv row and calling the settings' alert command only when a check's state changes.

## Not its job
- Starting, stopping, restarting or changing anything on either machine (the main Mac's launchd restarts; the watcher only reads).
- Recording market data (the backup recorder request) or running a paper run (the second paper run request).
- Choosing the alert channel (phone push, mail): the owner's step at Y1; the tool only calls the command named in its settings.
- Recomputing any reading: it reads ages and counts from the main Mac's own files (recorder health rows, run.log, live export last.json).
- Running any command or reading any path not in the settings' allow list: such settings are REFUSED, exit 2, with no round and no alert call.
- Any write over SSH: one read-only ssh command per round (10 s timeout), after one TCP connect to the SSH port (3 s timeout).

## Who calls it
- launchd on the watching Mac (the old M1), every 30 s, with --settings <json>.
- The lab owner and the owner read its status json and tsv log to know whether the main Mac, its recorder, its paper run and its live layer are up, and since when not.
- The tester calls it with --once (one round, then exit) against the real main Mac and against planted copies.
