Lab owner ruling (TESTLAB seat, the lab owner, 8 Dec 2026 15:59Z UTC). Sources: 
(): "From today on, all the missing data should be downloaded at the end
of the day before building and then build"; 06:50Z: the abilities
"implement what the requester and the lab owner have defined step by step"; 11:11:35Z
(): only money and live trading go to him, everything else is the lab
owner's call. Same as rulings btc_catch_rate_2 and midnight_gap_check_3.

This answers the B6 block of the builder: the 8 meaning decisions rest on rulings feed_fill_before_build_1 and _3 and on
the design in ASK.md, which cite no owner message.

The builder is right that a source must lead to the owner's word, and right not to cite 13:27:03Z as the owner's yes (Y1).
Two different things: the 13:27:03Z message is the owner's own definition of what this tool is for (fill the missing
trades before the day is built, then build). The meanings below are how the tool does exactly that, defined by the lab
owner under the 06:50Z and 11:11:35Z words. The Y1 yes is separate and comes at Y1.

This ruling adopts as decided, word for word, under the three messages above: ruling feed_fill_before_build_1 (ids_binance,
ids_recorder, ids_after_fill and pct_after_fill, which ids the fill adds, one row per trade id), ruling
feed_fill_before_build_3, the ask's "Meanings decided" rows (7. the hour of a row) and the design's B0 check answers
(6. B0 check), and the WAIT, FILL_WAITING and DAY_LATE lines. These are the 8 decisions now in decisions.toml.

What to do: keep each decision as it is and end each source with
  ruling: testlab/rulings/feed_fill_before_build_<this ruling's number>.md
(the number is in the heading this ruling gets in ASK.md). Then testlab/k check at B6.
