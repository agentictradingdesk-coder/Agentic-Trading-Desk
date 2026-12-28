# cost_model: scope

## Job
Given a parquet table of trades (time, coin, side, size), write a parquet table with one row per trade holding each part of its cost (taker fee, half the spread, impact read from the table's own book lines "cost to buy / sell $10k at that minute", or the measured fixed round trip "0.17%, HYPE 0.13%" when the book is not known; maker legs at 0.015%) and the total, plus one summary row per coin, and one receipt in the lab's shape (testlab/tools/receipt), answering the ask's question "does an edge survive the cost of trading?".

## Not its job
- Finding or choosing trades: the trades come in as a table ("Input: a table of trades (time, coin, side, size)").
- Choosing coins, readings or days itself: the ask says "Generic: any coins, any readings named by the caller".
- Reading any day outside the guard: the ask says "only the 116 allowed coin-days Oct 2025 - Mar 2026" and "nothing from 1 Jun 2026 on; a disallowed day stops the run with an error".
- Re-implementing what an existing package already does: the ask says "Wrap the package thinly: never re-implement what it already does".
- Writing a text document as output: the ask says "Output in parquet, plus one receipt in the lab's shape".
- Making its own receipt shape: it uses the lab's receipt tool ("testlab/tools/receipt").
- Growing beyond the ask: "Keep it small."

## Who calls it
- Any lab member or study asking "does an edge survive the cost of trading?" (the ask's question), with its own trades table and the coins and readings it names ("any readings named by the caller").
- A study that needs a return after costs, worked out on read: "the sum of the next minutes' one-minute moves minus the cost" (the ask).
- The tester's tests, on tables of trades.
