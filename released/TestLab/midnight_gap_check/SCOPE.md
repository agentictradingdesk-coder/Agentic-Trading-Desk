# SCOPE: midnight_gap_check

## Job
For one built day D, write one parquet that says whether D starts with a midnight gap (book 'start' rows in D's feed-day gap files, and on such a day D-1's hour-23 trade and bookTicker rows received at or after D 00:00Z), one row per coin and feed group, each marked NO_GAP, KNOWN, NEW or NOT_CHECKED against the known-gaps parquet list.

## Not its job
- It does not repair, rebuild, re-seal or refile anything, and it does not touch D's state, go marker or lab day (ASK.md "Not its job").
- It does not list or read the lab days (${HOME_DIR}/volat_store/lab_days); a call that would is refused (ASK.md example 3).
- It does not run on a day that is not built: no BUILT_<D>.ok means REFUSED "D not built: no BUILT_D.ok; its midnight gaps are not checked yet" (ASK.md design step 1).
- It does not decide that a new gap is acceptable or mark a day known: a gap whose (day, feed_group) or (day, ALL) is not on the known list is written NEW; marking it known is the owner's choice, raised by Baker (ASK.md "Meanings decided", 27 Nov).
- It does not re-measure the book's cold start from the live book files (the old tool's fallback that wrote 85 false gaps): a coin with no 'start' row gets no depth row (ASK.md "Never recompute").
- It does not guess the feed-day job from folder dates: the job comes from the last "feedday J<n> OK" line of D's build LOG.txt, else the job folder whose book0 holds feedbook_D_gaps.tsv, else REFUSED "no feed-day job found for D" (ASK.md design step 2).
- It does not count mid-day breaks or any gap kind other than 'start' (ASK.md example 1).
- It does not keep or edit the known-gaps list (Baker keeps ops/baker/known_gaps.parquet); it only reads it, given as an argument.
- It does not write text as output: one parquet per day (R3); the printed summary line is for a person only.
- It does not keep extracted tar members: the hour-23 scratch is removed after the read (R16).
- It does not decide who runs it daily beyond the design (the build's tick is not changed).

## Who calls it
- The procedure keeper, Baker's P3 Q1 (daily 09:30Z once D is built; docs/procedures/BAKER_PROCEDURES.md), as a released tool, with the day D and the paths (build notes, built markers, feed-day job folders, tar folder, known-gaps list, output folder) as arguments.
- Baker's morning duty reads its parquet to write the "midnight gaps" fact for each of the last seven days ("no midnight gap", known, or NEW, which opens a case under P5).
