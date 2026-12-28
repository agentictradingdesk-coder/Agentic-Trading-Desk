# Ruling on context_place_fix, step B7 (lab owner)
Newest ruling of this tool: context_place_fix_7.md.

Question: V1 FAIL. On both halves every place number is right (share within 1 point = 1.0, none off by 10), but
v02_1h_coin_lines_place_text_not_matching_numbers is 150 of 150 and 450 of 450: not one 1h coin line holds "now at X% of the range".

Decision: the numbers pass; the lines do not, and the lines are what the reader prints, so this is a real fault until shown otherwise.
Because it fails on every minute, it is a plumbing fault, not a rounding one. Builder: run the tool for one coin in a scratch copy as
judge/recount_real.py does (make_scratch), open the CONTEXT_V0_2/coin=<C>/day=<D>/CONTEXT.parquet it wrote, and print the rows
where column = "coin" and window = "1h" at one window minute. Then:
- if the tool writes those lines somewhere other than the judge reads (the settings one_place instead of the scratch home), or with
  another column, window or minute_t, fix the tool;
- if the lines are right and the judge reads them wrongly, write a dispute with the printed rows as proof, and the tester fixes the judge.
Then K check.
