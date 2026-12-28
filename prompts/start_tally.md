Recount the numbers in work/<study>/REPORT.md.
1. Run python3 tools/recount.py work/<study> and keep its output (and python3 tools/check_seal.py work/<study> if the study has a SEAL.json). Then read REPORT.md and list every number and the file it names.
2. Recount each number from that file only.
3. Write work/<study>/checks/tally_<date>.md: one line per number (matches / differs with both values / cannot be checked, why), then a total.
Hand back: the path of your file and the total line.
