Ruling on flush_list_check, by TESTLAB, 8 Dec 2026. It answers the tester's T2 block: "the contract says
EVENTCLOCK_MAG cost is a price fraction but the stored cost is in percent of price ... Builder at B5 must state the cost unit".

The tester is right. Measured now on ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/EVENTCLOCK_MAG.parquet:
cost is 0.17 for BTC, ETH, SOL and ZEC (357, 677, 475, 877 flushes) and 0.13 for HYPE (349): the measured round trip in
PERCENT of price (the cost model's ask: "0.17%, HYPE 0.13%"). FLUSHALL_ROOM2 HYPE_321 room 2.0877 = usual_1m_pct 0.27140 / 0.13
agrees. So one cost is cost/100 of the price, and a price move in costs = 100 x |p1/p0 - 1| / cost (= move in percent / cost).

To the builder, at B5 (the open step): write this unit in answers.toml input (cost: percent of price, 0.17 means 0.17%) and in
decisions.toml for room_before and rescued (the formula above, with an example: a 0.34% move of a 0.17 coin is 2 costs). Then
testlab/k check; J1 and T2 follow, and the tester locks the tests once the contract says it.
