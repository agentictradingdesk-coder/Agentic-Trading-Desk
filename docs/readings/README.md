# What the lab measures

[READINGS.tsv](READINGS.tsv) is the list of the 691 readings that are worked out every day, one line each: the dollars that buyers brought in the last minute, how wide the gap between the best two prices is,
how many coins are being sold by force right now. An agent does not get a number without its line, because the name of a number is the most dangerous thing about it. The eighth column says what each
one must never be read as, and it comes from people and agents who did read it that way (20 of the 691 still have a gap there).

why: book chapters 7 (one line for everything we have) and 15 (numbers with a card).

| the column | what it says |
|---|---|
| code, name | what it is called. The code never changes, also when the name was a bad one |
| what_it_is, unit | in words, and in what it is counted |
| of, every, looks_back | each coin or the whole market; how often there is a new value; how far back it looks |
| never_read_it_as | the mistake that is waiting |
| state | who has looked at it: 188 are checked, 236 are checked and have a limit that stands on the card, 207 are not checked yet, 52 are new, and the other 8 say why they are not used |

Look for one with `python3 tools/search.py funding --in reading`.

## Two more things to look at

- [cards/](cards): five whole cards. A line in the list is the short form of such a page: the exact formula, which rows count at which second, what an empty value means, what happens at midnight, on a weekend,
  and when a coin is new.
- [forms/](forms): the empty card, and the empty card for the program that works the numbers out. Another member of the crew signs a card, never the one who wrote it, and a program refuses a card with a gap in it.
  The small version of this for any project is in the [starter kit](../../starter/README.md) (the piece numbers).

## What is not here

298 second copies that are switched off, 106 rows that only say whether another reading is whole, and 83 rows that say what the decision process reads out of the numbers. Another 2,715 readings have a
card but nobody has approved them yet, and 99 were thrown out. The prices themselves are not here either: they were paid for, and they may not be passed on.
