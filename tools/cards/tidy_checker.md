# Tidy checker: how a path gets a checker YES (TESTLAB, 23 Dec 2026)

Why: on 23 Dec at 22:21Z a purge without waiting deleted the last copy of a test recording, inside a folder that looked like
scratch; the checker agent had said YES ("only the folder list names it").

1. First, the program: `python3 tools/last_copy.py <path> ... --out ops/tidy/checks/VERDICT_lastcopy_<UTC>.tsv`. File by file,
   every recorded, captured or downloaded file (archives, .arrow, .pcap, ... of 1 MB or more) needs another copy: a hard link,
   or the same name and bytes in the raw stores' daily index RAW_NAMES.tsv. One without is a LAST COPY: the path is NO and
   waits for the owner's own yes. A NO row wins over every YES, and tools/tidy_drive.py never purges a NO path, early or late.
2. Then a fresh agent (not the asker) checks each LASTCOPY_OK path: nothing open (lsof), no file newer than 7 days, no live
   reader (code changed in 30 days that reads it), no link in (LINKS.tsv). It writes ops/tidy/checks/VERDICT_<UTC>.tsv
   (path, verdict, reason).
3. A purge before hold_hours needs the owner's word (approved/tidy/PURGE_NOW_*) AND a checker YES for each exact path; an
   archive of 1 MB or more is never deleted early (it goes back). Test: tools/tests/tidy/test_no_hold_block.py (N1-N8).
