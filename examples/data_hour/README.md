# One hour of data, and you see every step of it

A recorder that runs all night is hard to believe in. Who was watching? So here is one hour of it on your own computer. A made-up exchange plays the hour, and four
of the lab's real programs do with it what they do at home every night.

```sh shown-only
python3 -m pip install pyarrow pandas numpy
```

```sh
python3 examples/data_hour/example.py ../one_hour
```

```text
0. market …
1. record … done
00:00 to 01:05 … hour 00 SEALED
2. refill … done
rows 2 of 2 ids … open 0 gaps
3. day files … done
DAY FILES 18, Hyperliquid 3
BTCUSDT the same; ETHUSDT the same; SOLUSDT the same
4. price … done
PRICE rows 357
5. can build … done
CAN BUILD: 3 programs, 15 readings; NOT YET: 7 programs, 50 readings; UNKNOWN: 1 programs, 12 readings
ALL DONE
```

It takes a minute and a half. Most of that the recorder spends waiting, as it does in the lab: an hour is sealed only when nothing can arrive any more.

| Step | The program | What you find in the folder | In the book |
|---|---|---|---|
| 1. record | [the recorder](../../released/Live/feed) | `1_record/recorder_root/marks`: every hole and every silence, with its time | chapter 28 |
| 2. refill | [the refill](../../released/Live/feed_refill) | `2_refill`: the two trades that were missing | chapter 31 |
| 3. day files | [the program for the day](../../released/Daily_Build/feed_day) | `3_day_files`: one file per coin and kind | chapter 33 |
| 4. price | [the price program](../../released/Metric_Production/price) | `4_price`: the price of every three seconds | chapter 32 |
| 5. can build | [can_build.py](can_build.py) | `5_CAN_BUILD.tsv`: what the data is enough for, and why not the rest | chapter 33 |

Four things in this hour are planted. One trade is sent twice, and the recorder keeps one. One price jumps by four percent and comes back. Three bundled trades of Bitcoin
are missing: the recorder sees it by their numbers, asks for them and writes both down, the hole and the answer. And two single trades of Ethereum are missing, for which
nobody can be asked at once. The recorder writes down the hole and leaves it open. The refill closes it the day after.

## And now something breaks

Play it again with one more thing going wrong, and don't look at the answer. It lies next to the folder, not in it.

```sh
python3 examples/data_hour/example.py ../a_bad_hour --fault outage
grep -c GAP ../a_bad_hour/1_record/recorder_root/marks/marks_2026-01-01.tsv
```

```text
rows 38 of 38 ids
PRICE rows 321
what went wrong stands in … a_bad_hour.answer.json
11
```

The refill says that all 38 trades are back, and the price still has 36 rows less than before. Why? Open `marks_2026-01-01.tsv`, look for the minutes in which every coin has
a hole, and say what happened and what is still missing. Then open the answer. The other three are `silent_coin`, `not_published` and `bad_checksum`. The first of
them is the nastiest: everything runs through, every program says OK, and the last price of one coin is wrong. One line of the output tells you.

## Limits

- Everything is made up, the prices too. It is one hour and not a day, so whatever needs a whole day or the days before it says NOT YET.
- The programs run as they are, with one exception. The price program asks a table which days it may read, and the lab's own table stays at home. So the example works with a copy
  of the program that gets a table with this one day.
- `NEEDS.tsv` is made up as well. The lab's own has the same shape.

[The test](test_data_hour.py) plays all five hours and looks at every step. The market of this hour is market A of [the four made-up markets](../four_markets/README.md).
