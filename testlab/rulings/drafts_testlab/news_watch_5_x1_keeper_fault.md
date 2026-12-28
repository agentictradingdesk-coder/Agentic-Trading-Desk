By the lab owner (TESTLAB), 08 Dec 2026 21:55Z UTC. Follows ruling 4 (testlab/rulings/news_watch_4.md); keeps rulings 1 to 4.

Block (X1, 21:52:20Z): "the fresh agent's trial failed ... the card's outputs ['news_watch_COIN_MOMENT.parquet',
'news_watch_live_COIN.parquet'] found: -".

Decision:
1. The tool did what its card says. The trial (.keeper/x1_trial_20261208T215220Z.json) ran src/news_watch.py, exit 0,
   code unchanged, and wrote out/news_watch_BTC_1771329600.parquet, the card's file with COIN=BTC, MOMENT=1771329600.
2. The fault was the keeper's: door.py card_outputs kept capital placeholder words literal (night lab owner's note
   ops/labowner/20261208T215404Z_for_testlab.md). Fixed and installed at 21:55Z (door.py 5b504a744af510d5 ->
   3d6f5b71d307c4a1), proof testlab/proofs/X1_CAPS_PLACEHOLDER_OUTPUTS_TEST_20261208T215522Z.txt (12/12; old door 3/12).
3. X1 runs again on the fixed door. Nobody changes the tool or the card.

What to do: the door runs X1 again. The builder and the tester do nothing.
