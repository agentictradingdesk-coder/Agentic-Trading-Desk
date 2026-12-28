# feed_fill_before_build_v1_1: scope

## Job
Keep edition 1.0's `fill` and `check` as they are and add two commands: `late <D>`, which on a filled day gives the "rows that reached the recorder late because the line was slow" (arrival more than --late-s after E) "the arrival time of a normal connection" (E plus the median lag of the on-time rows of that stream, coin and hour, never before the row in front of it), "so that a trade counts the same whether it was lost or only slow", with every changed row listed in LATE_ROWS and counted in LATE_<D>.parquet, and `union <D>`, which turns such a day "into the day files day_rebuild_seller reads", with their LATE_ and FILL_ receipts (the ask: Job, Output, design steps 1-7).

## Not its job
- Touching what others own: "It never touches the recorder's sealed files, the live layer, feed_union_y26 or lab days"; it writes only under its own --out-root and --union-root, and a root inside one of those folders is refused with exit 2 (the ask: Not its job; design step 1).
- Changing anything but the arrival: "It adds, drops and changes no row but its arrival time"; the order of the recorder stays, and the late_by parts are folded into their hour with each row once (the ask: Not its job; design steps 2 and 4).
- Changing edition 1.0: "fill and check stay as they are"; the ids Binance published, the fill and CAUGHT come from it and are never worked out again (the ask: Not its job; Never recompute).
- Stating the new arrival as a fact: it is "an estimate" and every receipt says so in its first line; a late row with no normal lag to take "keeps its arrival and is counted" (the ask: Meanings decided rows 4 and 7).
- Marking rows with a new column: changed rows are found in LATE_ROWS, "a side file, no new column" (the ask: Meanings decided row 6).
- Running the lab: "It does not swap parts, start a build or change the nightly job"; pointing the nightly job at late_<D>/feed is the seat's work after the tool passed (the ask: Not its job; After it passed).
- Using data seller: "It does not use data seller' files. Those are only for the proof of 10 Dec" (the ask: Not its job).
- Opening or unpacking a day tar: "The tool reads a folder, never a tar"; "Unpacking is the seat's step" (the ask: Where past days are read from).
- Making layer 0's packs again when a day file changed: if the packs of book_snapshot_25, quotes, liquidations and derivative_ticker are not made again, "it belongs to day_rebuild_seller, not here" (the ask: To look at before building).
- Other days: only sealed hours from 20261210 to today, and of 20261209 hour 23 only, for the proof of 20261210 (the ask: Data it reads; Rules that apply, R12).

## Who calls it
- The lab owner's seat (TESTLAB), first for three days of December, "which have no data seller copy", through `day_rebuild_seller --fu`, which takes the --union-root that `union` wrote (the ask: Who uses it and for which decision; Accepted when, 4).
- "then the build of every new day": the nightly job reads late_<D>/feed and waits for LATE_<D>.ok, once the seat has changed the job (the ask: Who uses it; After it passed).
- The decision it serves: whether a coin-minute of such a day can be trusted, because today a minute with late trades "is empty, or its number is too low with no reason on it" (the ask: Who uses it and for which decision).
- Layer 0's remake_aside_v1.py and day_rebuild_seller do not call it; they read the LATE_ and FILL_ receipts that `union` writes (the ask: Output).
