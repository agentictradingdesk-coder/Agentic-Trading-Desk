# Scope: live_job_alarm
Written by BUILDER4 at B1, 2026-12-12, from ASK.md (scribe's request, the lab owner's design, rulings 1 and 2).

Details the job sentence stands on (from ASK.md):
- Jobs come only from rows of JOBS.parquet (job, kind, path, cadence_s, usual_publish_s, warmup_s); no job name in src.
- The newest output time is the MINUTE the output is about (end of that minute), read by kind: health_jsonl (last line's time), health_parquet (last row's minute), tick_log (newest tick minute in the log's tail), file_mtime. A fresh file with an old minute is late.
- late = age_s > cadence_s + usual_publish_s + 10, with age_s = now - newest output time (float64 seconds).
- No output found (no tick line in the last 1 MB, or the file missing): late = yes, newest_output_time and age_s null (never 0), reason NO_OUTPUT, alarm text "no output found" (ruling 1).
- A path that does not exist or cannot be read: late = yes, reason NOT_READABLE (ruling 1). A warm-up after a restart is still late, said as "late, warming up since HH:MMZ".
- Sends only on a change of state (on time to late, late to on time) and again each 10 minutes while late: one inbox message to scribe and one to testlab (tools/inbox.py), one macOS notification, and the screens' state file (JSON, the named R3 exception) that is the top line and the phone's notice. Each send within 20 s of the check (ruling 2).
- Writes AGES_<day>.parquet (every check, written once a minute), SENT.parquet (every send with its time and result), its own heartbeat row, and the state file each check.
- An alert log (ALERTS.tsv) given as a job's output is REFUSED with exit 2: a job's age is read from its output, not from a log of alerts.
- Speed: one check of 9 jobs under 0.5 s wall clock and 0.1 s processor, memory under 150 MB; reads the last 64 KB of a log or health file and the last row group of HEALTH.parquet, once a check.

## Job
Every 20 s or less, for each live job in JOBS.parquet, it judges whether the job's newest output minute is older than its cadence plus usual publish time plus 10 s (or missing or unreadable), writes the ages to parquet, and on a change of state (and each 10 minutes while late) sends the alarm within 20 s to the scribe and testlab inboxes, a macOS notification and the screens' top line, keeping every send in SENT.parquet.

## Not its job
- It does not restart, stop or signal any job (the guard and the owner's pastes do that).
- It does not judge data quality (cells, lag of values) and never recomputes the jobs' own delay numbers: it computes only the age of the newest output.
- It does not replace the fast monitor's tables (FAST_<D>.tsv); it adds the push. It does not read FAST_<D>.tsv or ALERTS.tsv as proof of life.
- It does not install its launchd job: the lab owner does that after the owner's yes for a new live service.
- It does not send to a phone by any other channel: there is no phone sender in the lab today.
- It does not watch itself: the crew's one-minute tick reads its heartbeat row.

## Who calls it
A launchd job (ProcessType Interactive, KeepAlive), installed by the lab owner, starts it as one process that checks every 20 s. Its readers: scribe and testlab (inbox messages), the owner (screens' top line and macOS notification), and the crew's one-minute tick (tools/inbox.py tick), which reads its heartbeat and sends one message when it is older than 90 s.
