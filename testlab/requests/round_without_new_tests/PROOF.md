1200a1201,1204
>                 return []
>             if str(s.get("round", 1)) in ruled_lines(h, "no new tests in round"):   # a lab owner ruling: this round changes no
>                 receipt(h, s, "T2", "the locked tests stand (a ruling: no new tests this round)", True, 0.0,   # contract (renames,
>                         f"{len(old)} locked files, round {s.get('round')}")                                    # withdrawals, judge)

live: testlab/keeper/keeper.py. A later round whose only changes are renamed/withdrawn tests and a judge fix had no way through T2 (swings_order_fix round 8). A lab owner ruling line "no new tests in round: N" now lets it pass with a receipt. Test fails on live, passes staged.
