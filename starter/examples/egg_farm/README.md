# Five nights on an egg farm

Some work has to be done every night, whether anybody is watching or not. In the morning it is either right, or it says that it is not. Here a small egg farm does it with
one program and one page: how many eggs were laid, how many were sold, how many lie in the store, and how many boxes to order. The farm is made up; the program is the
kit's own, and every answer below is what it says.

Take the farm, and put the piece "night" into it. From the folder of this repository:

```sh
cp -r starter/examples/egg_farm/farm ../egg_farm
python3 starter/import_piece.py night --into ../egg_farm --write
cd ../egg_farm
cp NIGHT.toml docs/NIGHT.toml
python3 farm/last_days.py
```

```text
PASS  night: …
```

The third line puts the farmer's page in the place of the empty form. It names five pieces for each day, `eggs`, `sales`, `weather`, `store` and `boxes`, and says for each which
program makes it, where it lies, and what it needs. The last line makes up what the henhouse, the till and the weather station have sent in the last five days.

## 1. The first night

On a real farm a clock starts this line every hour. It looks along the shelf, finds the oldest day that is not finished, and makes what is missing there:

```sh
python3 tools/night.py tick
```

```text
…  eggs: made in …
…  has its stamp: 5 of 5 pieces are there
…  sales: failed: the check says no: line 7 is not whole: …
…  sales: failed: the check says no: line 7 is not whole: …
…  THE CORD: sales: it failed twice: …
```

Two days have their stamp. On the third evening somebody had pulled the plug of the till in the middle of a line. The program tried once more, and then it pulled the cord:
nothing goes on with this day, and the days after it wait. Why should they? Because tomorrow's store counts on from today's. If today is wrong, every day after it is wrong too, and
it looks better and better.

In the morning the farmer reads two lines:

```sh
python3 tools/night.py
```

```text
1. The oldest day that is not finished is …. The cord was pulled: sales: it failed twice: … 2 later days wait behind it.
2. From yesterday, …, 4 of 5 pieces are missing: sales, weather, store, boxes.
```

The eggs of the two later days are there all the same. The counter in the henhouse remembers three days and no more, so the page calls them `gone_soon`: they are fetched even while
the line stands still.

## 2. Whoever wants to read a day asks first

A table that is half finished looks exactly like one that is finished. So nobody opens a day before the program has said that it may be read:

```sh says-no
python3 tools/night.py need yesterday
```

```text
… is not finished. Missing: sales, weather, store, boxes. It has to wait for …
If you really need what there is of it, ask for it by its real name: python3 tools/night.py need part of …
```

## 3. The till is put right

```sh
python3 farm/last_days.py repair
python3 tools/night.py go $(python3 farm/last_days.py day 3) "somebody had pulled the plug of the till, its file is whole now" --by farmer
python3 tools/night.py tick
```

```text
…: the next tick tries again. …
…  has its stamp: 5 of 5 pieces are there
…  weather: failed: outside/weather/… is not there
…  goes on without weather: rule R1, the station is silent now and then, and everything else agrees
…  has its stamp: 4 of 5 pieces are there; without weather …
…  has its stamp: 5 of 5 pieces are there
```

The line has caught up. On the fourth day the weather station was silent, and nobody had to get up for it: the farmer had written a rule beforehand. The stamp of that day says
that something is missing, and which rule let it pass. If the station is silent for two days in a row, the rule no longer holds, and the cord is pulled.

## 4. A mistake that is found later

Days later the farmer finds out that one basket of eggs was counted twice. The wrong number is in the store of that day, and of every day since:

```sh
python3 farm/last_days.py recount
python3 tools/night.py again $(python3 farm/last_days.py day 2) eggs "one basket was counted twice" --by farmer
python3 tools/night.py tick
python3 tools/night.py check
```

```text
The next tick makes eggs of … again, and the 4 pieces that were made from it, up to …. The old ones are in ops/night/old/…
Not done again, because it has left the house: boxes of …. It was made from the old one. Whoever got it has to hear it from you
…  store: made in …
PASS  5 finished days: every stamp agrees with the shelf; 1 piece was let pass
```

The program knows what was made from what. It makes all of it again, but the orders for boxes it does not send twice: they have left the house. If a tick is cut off in the middle of an order,
the same order does go out once more, with the same number, and the box factory sees that it has it already.

## 5. The light goes out

Every piece is made on a rack and gets its place in one step, so at any moment it is either there or not there. How much is that worth? This run stops the program dead at 40
random moments, and looks at the shelf after each one. Then it does the same with a copy that writes straight onto the shelf, and takes what lies there as done, the way everybody writes it at first:

```sh
cd "$OLDPWD"
python3 starter/examples/egg_farm/power_cuts.py 40
```

```text
40 power cuts. After … of them a raw piece lay on the rack, and after 0 of them one on the shelf
… pieces were finished and stamped, and 0 of them are raw
```

```sh says-no
python3 starter/examples/egg_farm/power_cuts.py 40 straight
```

```text
40 power cuts. After … of them a raw piece lay on the rack, and after … of them one on the shelf
```

When we tried it four times, the second one left a raw piece on the shelf after about two cuts in three. Each time between 7 and 12 raw pieces out of 144 had got a stamp as well, and nobody would ever
have looked at them again.

## Your own

Write down what has to be there every morning, one line for each piece, and who makes it today. Those are the blocks of [docs/NIGHT.toml](../../kit/docs/NIGHT.toml). Your programs stay what they are; each one writes
to the place it is told, ends with exit 0 when all is well, and says in its last line why not. Before a changed program takes over, let it work beside the old one:
`python3 tools/night.py beside <piece>` makes the last seven days again on the rack and compares them. How the piece gets into a project: [the guide](../../GUIDE.md), parts 3 and 6. Why it looks like this:
chapter 33 of the book.
