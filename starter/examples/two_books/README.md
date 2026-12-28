# Two books: what was tried, and what we have

An agent forgets everything when the night is over. On Monday it has the same good idea again, and it opens the file with the best name. Two books end that: one line for every
try, and one line for everything you have. Here a small brewery keeps them. The brewery and its beer are made up; the programs are the kit's own, and every answer below is what they say.

Take the brewery, and put the two books into it. From the folder of this repository:

```sh
cp -r starter/examples/two_books/brewery ../brewery
python3 starter/import_piece.py ledger index --into ../brewery --write
cd ../brewery
```

```text
PASS  ledger: …
PASS  index: …
```

## 1. The same idea on Monday

The brewer wants a beer that stays clear. Before the brewing begins, the ledger asks for one thing more: which result would be good?

```sh
python3 tools/ledger.py try "two degrees colder, so that the beer stays clear" --good "still clear after 8 weeks" --by brewer
python3 tools/ledger.py run T1 -- python3 brew/batch.py brew/settings.toml --colder 2 --write batches/march.txt
python3 tools/ledger.py came T1 "not good" "cloudy after 5 weeks" --by brewer --from batches/march.txt
python3 tools/ledger.py fact "colder does not keep the beer clear" --from T1 --by brewer
```

```text
T1 is written down. …
The thermometer says 2 degrees colder. The beer stays clear for 5 weeks
T1: not good. It said beforehand, good if: still clear after 8 weeks
F1 is written down, not checked. Until somebody else has checked it, it is a rumour
```

On Monday somebody else is at work. They have an idea, and they use other words for it:

```sh says-no
python3 tools/ledger.py try "make it colder by two degrees, the beer may stay clear" --good "clear for 8 weeks" --by new_brewer
```

```text
Not written down yet. This has been tried before, or something like it:
T1 … two degrees colder, so that the beer stays clear -> cloudy after 5 weeks  [not good]
Read them (show T1). If yours is still a new try, say in it what is different, and add: --seen T1
```

Nobody had to remember that there is a ledger, or to look into it. The old line came by itself, at the moment when it was needed.

## 2. A line that was wrong

In April the cellar hand finds out that the thermometer shows two degrees too few. The beer of March was never colder. The old line is not rubbed out; it gets a correction, and
the book says what was built on it:

```sh
python3 tools/ledger.py wrong T1 "the thermometer shows two degrees too few, so the beer was never colder" --by cellar_hand
python3 tools/search.py colder beer
```

```text
It is not over. 1 more line stands on T1, and every one is in doubt until somebody looks at it again:
F1 … colder does not keep the beer clear  [IN DOUBT]
fact      F1 … colder does not keep the beer clear  [IN DOUBT]
T1 is wrong: the thermometer shows two degrees too few, so the beer was never colder (found by cellar_hand, …
```

From now on nobody can say "colder does not help, we have tried that". They have not. So they try it once more, with a thermometer that is right:

```sh
sed -i.old 's/= 2.0 /= 0.0 /' brew/settings.toml
python3 tools/ledger.py try "two degrees colder, with a thermometer that has been put right" --good "still clear after 8 weeks" --by brewer --seen T1
python3 tools/ledger.py run T2 -- python3 brew/batch.py brew/settings.toml --colder 2 --write batches/april.txt
python3 tools/ledger.py came T2 good "clear for 9 weeks" --by brewer --from batches/april.txt
python3 tools/ledger.py wrong F1 "it does: 9 weeks, when it is really two degrees colder (T2)" --by brewer
python3 tools/ledger.py count colder
```

```text
T2: good. It said beforehand, good if: still clear after 8 weeks
2 tries about "colder": 1 good, 1 wrong
```

In the brewery, the page ops/ledger/NOW.md says what is true now. It is made from the lines, every time one is added. The lines themselves are in a small database that refuses every
change, and each carries a mark made from all the lines before it: `python3 tools/ledger.py check` sees it when somebody has changed an old one anyway.

## 3. What we have, and what is missing

The cellar hand writes down the temperature three times a day, one file for each day. Does anybody know that there is such a thing, and is it complete?

```sh
python3 tools/index.py stock
```

```text
FAIL  25 file(s) without a line in data/cellar/, for example 2027-03-01.csv: …
```

A program begins the page of the new thing, with what a program can see. What it cannot see, somebody has to say: what is one row, and what looks the same and is not? Here the
cellar hand has said it already:

```sh
python3 tools/index.py new cellar_temperatures --where "data/cellar/{day}.csv" --by cellar_hand
cp "$OLDPWD/starter/examples/two_books/cellar_temperatures.toml" docs/things/
python3 tools/index.py stock
```

```text
docs/things/cellar_temperatures.toml is begun. What a program sees: 25 file(s), 2027-03-01 to 2027-03-31. …
FAIL  cellar_temperatures: missing: 2027-03-09 to 2027-03-13, 2027-03-28. Get it, or say why: …
```

There is no hole in any file. The hole is in the calendar, and only a page that says "one for every day" can show it. Each hole gets a reason:

```sh
python3 tools/index.py hole cellar_temperatures 2027-03-28 closed "the brewery was closed, Easter Sunday" --by cellar_hand
python3 tools/index.py hole cellar_temperatures 2027-03-09..2027-03-13 gone "the thermometer was being repaired" --by cellar_hand
python3 tools/index.py put rack/from_the_repair_shop.csv cellar_temperatures --as 2027-03-10
python3 tools/index.py read cellar_temperatures --by brewer
python3 tools/index.py stock
```

```text
data/cellar/2027-03-10.csv has its place and its line. cellar_temperatures: 26 of 30 days; missing: 2027-03-09, 2027-03-11 to 2027-03-13 (gone for good: the thermometer was being repaired)
PASS  1 thing: every file has its line, and nothing is missing that has no reason
```

The repair shop had found one day in the thermometer's memory. No file gets its place without its line: the program does both in one step. And whoever asks in June gets an answer
that says what it is, what is missing and why, and what it must not be mistaken for:

```sh
python3 tools/search.py thermometer cellar
```

```text
thing     cellar_temperatures: how cold the cellar was. One row is one look at the thermometer, three times a day. 26 of 30 days; …
not to be mistaken for: the temperature of the tank, which has a thermometer of its own
```

## Your own

Begin with the folder that everybody uses. Count the files in it that are called "new", "final" or "final 2", and write one page for each thing that you really have. The ledger begins with the
next try. How both get into a project: [the guide](../../GUIDE.md), parts 3 and 5. Why they look like this: chapters 6 and 7 of the book.
