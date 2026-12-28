Ruling 2 on part_census, by TESTLAB, 8 Dec 2026. It answers the B6 block.

Why the lab owner decides these: The tool itself comes from Baker's
procedures, which the owner took on 8 Dec 07:52:52Z (
of those"). He did not choose the meanings below; the lab owner does, and they can be reopened by the lab owner.

The meanings, each a decision with source 'ruling: testlab/rulings/part_census_2.md':
1. Usual spread: a part is OFF_SPREAD when its rows or bytes on D are below the window's minimum or above its maximum for
   the same part (ruling 1 stands).
2. One status per row, in this order: SHA_DIFFERS (the part's index.json sha16 is not the one D's marker names: the numbers
   are not the marked day's), then NO_FILE, then NEW_PART, then OFF_SPREAD, else IN_SPREAD. A part some window day has and
   D's marker does not: one GONE_PART row. Rows and bytes stay filled wherever they can be read.
3. The window: walk back from D-1 one calendar day at a time, at most 2 x window calendar days (14 for the default 7),
   taking each day with a BUILT marker, until window days are found. Fewer is no failure; days_in_window says how many.
4. A set-aside and rebuilt day counts as built when its BUILT marker exists; .aside_ folders are never read.
5. Rows of a part come from its index, never from a block: BIN the index rows; TABLE the sum of each table's rows; BAND
   the sum over bands of the product of the band shape; readings the sum over readings of the product of the recorded shape.
6. Bytes of a part: the sum of os.stat sizes of each data file its index.json names, by name; index.json not counted
   (ruling 1 stands).
7. The median of an even number of window days is the lower of the two middle values (stays one of the window's own
   numbers, int64).
8. A window day already counted: its stored census is read back and not counted again ONLY when the sha16s it stored equal
   the ones in that day's marker now. A day rebuilt since (different sha16) is counted again and written as a new file
   beside the old one; the old one is never overwritten. (Added by this ruling: a stored count of a day that was later
   rebuilt would be wrong.)
9. A day with no marker: exit 2, nothing written, stderr "<D> not built: no BUILT_<D>.ok; parts are read only for a built
   day, by the names in its marker" (the request's Example 3).
10. The tool reads only the build's own records (markers, index.json, the data files they name, REASONS.txt) and its own
    store; it never writes outside OUT_DIR and its store.

To the builder: set every decision's source to 'ruling: testlab/rulings/part_census_2.md', add decision 8's new half
(sha16 check before reading back) and decision 10 to decisions.toml and ARCHITECTURE.md, then run the B6 check again.
