# Four made-up markets, and you know the answer

Would the lab have said yes if there were nothing to find? In a real market nobody can tell you. So here are four markets that a program makes up. In two of them
one kind of sharp drop comes back more often than the others, and in two of them nothing does. The answers lie in a folder of their own, next to the markets.

```sh
python3 examples/four_markets/example.py ../four_markets
```

```text
A  a planted kind, found
best: book_thin=no & weekend=yes, uplift 14.74 points … proposal: yes
on the held-back months: 288 of 1377 cases, uplift_pct 13.83 … -> PASS
planted book_thin=no & weekend=yes; right answer: yes
B  nothing to find: luck
best: us_session=yes & weekend=yes, uplift 5.60 points … proposal: yes
does not stand on the working months once luck is counted
planted nothing; right answer: yes
C  nothing to find, and the trap
taker_signal=yes would show +19.0 points
planted nothing; right answer: yes
D  a planted kind, a rarer cousin found
80 of 1366 cases, fewer than min_drops 100: not measured
planted book_thin=no & weekend=yes; right answer: no
ALL DONE
```

It takes about half a minute and needs only Python and git. No AI runs: in the agent's place sits [a plain program](analyst.py) that does the least an honest
analyst has to do. The rest is the lab itself: [the simulator](../../tools/models/simulator.py) makes the markets, [the leak check](../../tools/data/check_readings.py)
looks for readings that are too good, and [the referee](../../tools/research/referee.py) opens the held-back months once.

What each of them shows:

| Market | What is in it | What happens | In the book |
|---|---|---|---|
| A | one kind of drop comes back 20 points more often | It is found, and it holds in months that nobody had seen. | chapter 42 |
| B | nothing | The best of 72 kinds clears the bar all the same. That is luck, and the referee counts how many were tried. | chapter 39 |
| C | nothing, and one reading that secretly knows the next hour | It would have shown 19 points. It is thrown out before anybody looks. | chapter 38 |
| D | one kind comes back 20 points more often | The best one found is a rarer cousin of it. Too few cases to be sure, so the answer is no. That is a miss. | chapter 42 |

**D is the price.** A referee that never says a wrong yes will sometimes miss a right one. This one does, and the page says so.

## Limits

- Made up: hourly prices of five coins and a handful of yes-or-no readings. Nothing here was ever measured in a market.
- One market of each sort tells a story, not a rate. For a rate, make many: `python3 tools/simulator.py setup <folder> --worlds 40 --planted 20 --effect 20
  --keys <another folder> --subjects BTC,ETH,SOL,HYPE,ZEC`.
- With a real agent in the analyst's place, `python3 tools/simulator.py run <folder>` gives it one night in each market. That costs money, and this page starts none.

The table of this run is [here](example/SCORE.tsv); [the test](test_four_markets.py) plays the four again and compares byte for byte. How the markets are made is in
the book of this lab, chapter 36.
