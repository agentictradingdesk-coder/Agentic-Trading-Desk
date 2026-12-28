# Scope: feed_avail_from_archive
Written by BUILDER5 at B1, 2026-12-12, from ASK.md (the lab owner's request and design, 12 Dec 2026 19:52Z; no tool ruling yet).

Details the job sentence stands on (from ASK.md):
- It is the next edition of feed_v17_3_avail.py (release LIVE_FEED_V1_10_6). Everything that computes is copied from that edition; the released files are never changed.
- Hours wanted: every hour of the last "back hours" (int64, example 240) whose five streams do not all have a row with data in AVAIL.tsv. A NO_LIVE_PARTS row does not count as done. Rows with data, and their files, are never made again.
- Where the parts come from: live/ when the hour is complete there; else the hour's tar in the archive folder (.tar or .tar.zst, live/ members only) into a work folder of its own on the Mac; else the hour stays unknown.
- Each tar member is checked against its sha256 in the tar's .sha256.tsv before use. A member that differs: that hour is refused with the file's name, no row with data is written, and the next hour goes on.
- Order: one hour a run; the newest live hour first when it would leave the Mac within the hour, else the oldest first.
- The work folder is cleared when the hour ends, also after a failure. At the start, what a killed run left is cleared, never the folder of a run that is going.
- No load pause: a run with the load above 100 neither pauses nor fails. One run at a time, by a lock.
- Output format unchanged: one <stream>/hour=<HH>.avail.parquet and one AVAIL.tsv row per stream and hour. One log line "BEHIND <n> hours" when the oldest hour without arrival times ended more than 2 hours ago.
- An old NO_LIVE_PARTS line: every reader of AVAIL.tsv is checked and named first. If one takes the first line of a stream-hour, the NO_LIVE_PARTS line is replaced; if none does, the row with data is added after it.
- Streams, folders, back hours and the hour budget come from arguments or the settings; no date in the code.
- Speed: one hour from the tar (five streams, about 3 GB of live parts, read once) under 10 minutes, memory under 6 GB, limit 900 s. To be measured first.
- Accepted when: all 272 stream-hours marked NO_LIVE_PARTS on 26 Oct, 24 Nov, 5 to 10 Dec and 12 Dec 2026 have rows with data, or the reason the tar cannot give them; and an hour read both ways is byte for byte the same.

## Job
It writes the arrival times of every recorded hour in the present edition's format, one hour a run, from the live parts on the Mac or, when those have already left it, from the hour's sha256-checked tar in the archive folder, and it never waits because the Mac is busy.

## Not its job
- It does not change how an arrival time is computed, nor any sealed file, nor any row already written with data.
- It does not change the cleaner (live parts leave the Mac after 3 hours, once a checked tar is on SEAGATE8), and it only reads the archive.
- It never guesses an arrival time: an hour with neither live parts nor a good tar stays unknown.
- It does not install itself or switch the live job: the lab owner seat does that by the release procedure, under the standing rule on live switches.

## Who calls it
The live feed's scheduled arrival-time job calls it with --auto (ProcessType Interactive, no Nice, no LowPriorityIO), once the lab owner seat has installed it; a person or a seat can call it for named hours. Its output is read by the layer builds that read feed_avail and by the checks of what was known at a given second.
