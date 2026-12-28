# Whose numbers? What came into a bakery from outside

A bakery with three shops. What it knows about itself, somebody else has written down: the tills, the bank, the mill. It all lies in [data/](data/), eight small
files. Look at them first. Four things in there are wrong, and none of them looks wrong.

```sh
python3 starter/examples/whose_numbers/play.py
```

```text
NO  1 file without a card: nobody has said where it comes from
data/in/free_download/visitors.csv
NO  Old Town stood on the list of 2026-03-02 and stands there no more. …
NO  flour: 0.62 on 2026-09-01 and 15.5 on 2026-10-01, 25 times as much. …
NO  sales, 2026-10-07: 2 of 9 lines are not from till. In bank 2 stand like this: a mixed day
Station 09: 371.10 in the table, nothing in till
NO  mill: show others what we have worked out from it? no
PASS: 3 sources, 5 files, and every one has its card
yes sales, 2026-10-07: till and bank do not agree. Settled: a school class paid at one minute to ten, and the bank counted it after ten
Station 09: 388.20 in till, 371.10 in bank
```

It takes less than a second, and no AI runs. One after the other:

- **A file without a card.** Doc has found a website with visitors for every town, free of charge. Nobody knows who has counted them, or how. So the file is not used.
  It is not deleted either. If somebody can answer five questions about it, it gets [a card](docs/ORIGIN.toml), like the others.
- **A shop that has gone from the list.** Old Town closed in August. Somebody took it off the list, because it was only in the way. Since then the average shop
  has been doing much better, and nobody has sold one roll more. Now it is back, with its last day beside it.
- **A sack of flour that used to be a kilo.** In October the mill began to write the price of a sack into the same line. Read without its card, flour has become 25 times as
  expensive over night.
- **A day from two sources.** On 7 October the till at the station had no connection for two hours. Baker filled the hole with the numbers of the bank, so that nobody had to
  wait. It meant well. Next day the till sent what it had kept, and one of the two hours was 17 euros higher, the other 17 lower: a school class had paid at one minute to ten, and
  the bank counted it after ten. Whoever looks for a pattern in such a table finds the seam.

And one question that nobody likes to ask before the report is printed: may we show this to others? About the mill's prices the answer is no, and the program says in whose words.

What the program cannot see: whether the answers on a card are true. An agent may propose them. What you are allowed to do, somebody has to have read who can be asked about it later.

For your own project: [the page](../../kit/docs/ORIGIN.toml), [the program](../../kit/tools/origin.py), and the piece `origin` in [the guide](../../GUIDE.md), part 5, point 10. With the piece
`doors` the card comes by itself: when an agent opens a file, the card of its source stands beside the first number. In the book of this lab it is chapter 27.
