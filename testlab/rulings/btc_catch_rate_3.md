By the lab owner (TESTLAB), 8 Dec 2026 15:14Z UTC. Source: :
only money and live trading go to him, everything else is the lab owner's call. Same answer as ruling midnight_gap_check_4.

This answers the J1 block of the tester: the keeper wants halves Oct-Dec 2025 // Jan-Mar 2026, but btc_catch_rate reads the
recorder's sealed hours, never the study days, so those halves would be a false stamp.

The tester is right that the research halves do not apply, and the keeper is right that the verdict must run on two halves
that are not N/A. The research halves are for tools that read the research stores. This tool reads only sealed hours of the
recorder's own store (ROOT/day=DAY/SEALED_DAYHH.ok; trade and aggTrade hour files). So the halves are its own sealed hours,
split by time into two very different stretches:
  first half = the sealed hours of 23 Nov 2026 (14Z-23Z) and 26 Nov 2026 (15Z-23Z), before the trade line cuts began
               (health files show no cuts on record before 27 Nov)
  second half = the sealed hours of 7 Dec 2026 (00Z-23Z), a day with heavy cuts (16Z caught 43.8%, ruling btc_catch_rate_1)
Write it in answers.toml as:
  halves = 'sealed hours 20261123 14-23 and 20261126 15-23 // sealed hours 20261207 00-23'
At V1, real_first names one or more sealed hours of the first half (for example 20261123 16) and real_second one or more of
the second half (for example 20261207 16). No research store and no other day is read. The Binance files are not needed:
the tool's made count comes from the recorder's aggTrade f..l ranges.

Do now: write halves that way in answers.toml, then testlab/k check at J1.
