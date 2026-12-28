# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_17.md.

Question: V1 again FAIL, now real_first 26 of 30: BTC 2025-12-28 05:01Z, ETH 2025-10-21 00:01Z, ZEC 2025-10-15 10:32Z and ZEC 2025-11-28 00:01Z, points that are not the extreme of their span (ZEC 15 Oct: span extreme nan). Before rulings 15-16 the first half passed 30 of 30.

Decision: the changes of rulings 15 and 16 broke days that were right. On all four the days before are ALLOWED (BTC 27 Dec, ETH 20 Oct, ZEC 14 Oct, ZEC 27 Nov), so nothing there may change. ZEC 13 Oct is not allowed: a span reaching into it is judged over its allowed bars only, and a span with no allowed bar at all has its point not known.
Builder: compare your code with the version that passed the first half (before ruling 15). The ONLY change allowed is: a point whose own minute is on a refused day is not known. Every other point is placed exactly as before, reading the bars of allowed neighbour days as before. Run the judge-equivalent check on these four coin-days, HYPE 2026-01-25 and the locked BTC example before K check. V1 then runs again.
