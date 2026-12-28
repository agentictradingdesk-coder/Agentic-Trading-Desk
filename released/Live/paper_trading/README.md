# The paper-trade referee

Chapter 45 of the book: on paper first. A trader hands in a file with its decisions. Each line says when it decided and when it knew
what it used. The referee works out what each decision would have earned, after costs, and refuses everything that needed the future.

## Try it

```
python3 example/try_referee.py
```

It needs Python 3.11 with `numpy` and `pyarrow`, and takes about ten seconds. Four traders bring their decisions on made-up prices:

| Trader | What it does | What the referee says |
|---|---|---|
| coin toss | buys and sells by chance | loses the costs |
| two o'clock | found the one pattern in the prices | earns a little, and wins two times out of three |
| hindsight | takes the best minute of the day, and admits it | all its decisions are refused |
| liar | does the same, and writes that it knew at the time | wins every trade, until the referee asks again |

The last one is the reason for this program. A stamp in a file is only a word. So the referee asks a trader again with the prices cut
off at many moments. A fair trader gives the same answers. The liar had chosen something else 48 times out of 71.

## What to read

1. `SCOPE.md`: the question, every rule in one table, and what it does not do.
2. `ARCHITECTURE.md`: how the parts hang together.
3. `code/pt_l5_referee_v2.py`: the referee. `code/pt_l3_units_v2.py`: the trade itself, 60 lines.
4. `KNOWN_GAPS_REFEREE_V2.md`: what we know that it cannot do.

`paper_trading.sh` is the one command of the lab. It reads the lab's own stores of prices, which are not here.

## What was changed for this copy

- The fill (`fill/fill_rule.py`) and the reader of the cost table (`tree/tools/costs/cost_table.py`) were written again from their
  descriptions, because the lab's own two files live in a folder that stays at home. The referee's tests pass with them.
- The lab also lets a second engine, NautilusTrader, make the same trades and compares them one by one. That part is not here.
- Names and paths are neutral. Check sums were made again.

It trades nothing, it asks for no key, and its numbers are not advice.
