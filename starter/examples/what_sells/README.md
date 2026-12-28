# What sells umbrellas?

Try twenty things and one of them looks good. It is the one everybody remembers, and next week it is a fact. This example is about the other way: three umbrella stalls, six ideas about what makes
people buy, and a program that decides from the counted numbers alone what each idea may be called. **A guess, supported, confirmed or refuted**: nobody writes these words by hand, so nobody can
talk an idea up. The stalls are made up, and that has one great advantage: the truth is known. At the end you can lift the lid and look.

Take the stalls, and put the piece "known" into them. From the folder of this repository:

```sh
cp -r starter/examples/what_sells/stall ../what_sells
python3 starter/import_piece.py known --into ../what_sells --write
cp ../what_sells/KNOWN.toml ../what_sells/docs/KNOWN.toml
mkdir ../what_sells/stall/results
```

`docs/KNOWN.toml` is the owner's page, and it was filled in before anybody had seen a number: fewer than two umbrellas a day are not worth having; a number must be 2.5 times as large as what luck
alone moves; an idea is confirmed when it was seen at two stalls **and** in the last six months, which nobody may look at. Those six months are the locked drawer.

## 1. The first round, by hand

doc has an idea: when the rain begins between seven and nine, people are on their way to work and have no umbrella with them. A small program looks at the days, and what it says goes into a file:

```sh
cd ../what_sells
python3 stall/look.py first early_rain station > stall/results/R1.txt
cat stall/results/R1.txt
```

```text
early_rain, station, first: the rain begins between seven and nine
days from 2025-01-01 to 2026-06-30
over=4.1 luck=0.6 cases=101
```

101 such days, and 4.1 umbrellas more than on other rainy days. The number goes into the book, and the program looks it up in the file before it believes it:

```sh
python3 tools/known.py measured step=first round=R1 kind=station idea=early_rain over=4.1 luck=0.6 cases=101 from=stall/results/R1.txt --by doc --now 2026-07-01T09:00:00Z
```

```text
M1  early_rain, station, first: +4.10, 6.8 times luck, 101 cases. It is there
```

What does the number mean? That sentence is written by somebody who did not measure it:

```sh says-no
python3 tools/known.py finding "When the rain begins between seven and nine, more umbrellas are sold" --on M1 --by doc --now 2026-07-01T09:10:00Z
```

```text
known: doc has measured M1. Whoever tried does not say what it means: somebody else reads the numbers and writes the sentence
```

```sh
python3 tools/known.py finding "When the rain begins between seven and nine, more umbrellas are sold" --on M1 --next "the same at the market" --by archie --now 2026-07-01T09:10:00Z
```

```text
F1 is supported: seen in 1 set of cases (station); it takes 2
```

6.8 times luck, and still only "supported". One stall is one stall.

## 2. What is not taken

A number that does not stand in the file:

```sh says-no
python3 tools/known.py measured step=first round=R1 kind=market idea=early_rain over=5.1 luck=0.6 cases=101 from=stall/results/R1.txt --by doc --now 2026-07-01T09:20:00Z
```

```text
known: over=5.1 is not in stall/results/R1.txt. The number has to stand there as it stands here
```

A look into the locked drawer, because one would so much like to know:

```sh says-no
python3 tools/known.py measured step=first round=R1 kind=market idea=early_rain over=4.1 luck=0.6 cases=101 period=2026-06-01..2026-08-01 from=stall/results/R1.txt --by doc --now 2026-07-01T09:20:00Z
python3 tools/known.py drawer F1 yes --by owner --now 2026-07-01T09:20:00Z
```

```text
known: 2026-06-01..2026-08-01 reaches into the locked drawer. Everybody may look at 2025-01-01..2026-06-30. What lies outside is asked once, for a word and not for a number: python3 tools/known.py drawer
known: F1 is not that far: seen in 1 set of cases (station); it takes 2. The drawer is opened when everything else is there, because every look uses it up
```

## 3. The number that was chosen by looking

Is a little rain enough, or does it take more? doc tries every limit from 0 to 7 mm that leaves 60 days, and keeps the best one:

```sh
python3 stall/look.py tuned early_rain station > stall/results/R1_tuned.txt
cat stall/results/R1_tuned.txt
python3 tools/known.py measured step=tuned round=R1 kind=station idea=early_rain "version=from 3 mm on" over=6.3 luck=0.6 cases=67 about=F1 from=stall/results/R1_tuned.txt --by doc --now 2026-07-01T10:00:00Z
```

```text
early_rain, station, tuned: from 3 mm of rain on
over=6.3 luck=0.6 cases=67
M2  early_rain, station, tuned: +6.30, 10.5 times luck, 67 cases. A number in it was chosen by looking, and nobody has measured what the same choosing finds on shuffled cases
F1 is supported: seen in 1 set of cases (station); it takes 2
```

Whoever picks the best of several finds something every time, even where there is nothing. How much is that? The sales are dealt out anew like cards, 200 times, and the best limit is picked
each time. There is nothing to find in shuffled days, so whatever is found is the gift of choosing:

```sh
python3 stall/look.py shuffled early_rain station > stall/results/R1_shuffled.txt
cat stall/results/R1_shuffled.txt
python3 tools/known.py measured step=shuffled round=R1 kind=station idea=early_rain over=0.3 luck=0.8 cases=81 from=stall/results/R1_shuffled.txt --by doc --now 2026-07-01T10:10:00Z
python3 tools/known.py change "choose the limit by looking" --before M1 --after M2 --by archie --now 2026-07-01T10:20:00Z
python3 tools/known.py show F1
```

```text
over=0.3 luck=0.8 cases=81
M3  early_rain, station, shuffled: +0.30, 0.4 times luck, 81 cases. What the others are held against
choose the limit by looking: +1.90 this time. So far 1 time, better 1 time, +1.90 on average
F1 When the rain begins between seven and nine, more umbrellas are sold
     supported: seen in 1 set of cases (station); it takes 2
  M1   early_rain, station, first: +4.10, 6.8 times luck, 101 cases, R1, by doc, from stall/results/R1.txt
       for: it is there
  M2   early_rain, station, tuned, from 3 mm on: +6.00, 10.0 times luck, 67 cases, R1, by doc, from stall/results/R1_tuned.txt
       for: it is there. The same cases as M1, so it is counted once
```

Two things to see here. The 6.3 stands as 6.0 now: the gift was taken off. And M1 and M2 are two numbers but one voice, because they looked at the same days. Asking the same man twice does not
make two witnesses. That is why F1 is where it was.

## 4. The rounds go on

From here the helpers play by themselves. They are a few lines each and no AI: doc reads the page and does what it says, archie writes the sentences, and the owner has the key.

```sh
cd "$OLDPWD"
python3 starter/examples/what_sells/play.py ../what_sells rounds
```

```text
round 2: early_rain at the market, because F1 is only supported
  doc     M4  early_rain, market, first: +4.10, 8.2 times luck, 101 cases. It is there
          F1 is supported: seen in 2 sets of cases (station, market); now it waits for the locked drawer
  owner   opens the drawer: yes
          F1 was supported and is confirmed now: seen in 2 sets of cases (station, market), and in the locked drawer
round 3: match_day at the station, something new
round 4: match_day at the market, because F2 is only a guess
          F2 was a guess and is refuted now: looked for in 2 sets of cases (station, market): at the most +0.63, and less than 2 is not worth having
round 5: payday at the station, something new
  doc     M7  payday, station, first: +2.00, 2.9 times luck, 88 cases. It is there
round 6: payday at the market, because F3 is only supported
  doc     M8  payday, market, first: +2.80, 4.7 times luck, 88 cases. It is there
          F3 is supported: seen in 2 sets of cases (station, market); now it waits for the locked drawer
  owner   opens the drawer: no
          F3 was supported and is refuted now: seen in 2 sets of cases (station, market), and the locked drawer does not show it
round 7: weekend at the station, something new
          F4 is refuted: M9 says clearly the opposite
nothing is left to try: every idea is confirmed or refuted, or has been to all three stalls
```

Look at rounds 5 and 6. In the days when wages are paid, more umbrellas were sold, at two stalls, and one of them 4.7 times as clearly as luck. Everybody would have built on it. The drawer says no.

## 5. The page

This is what an agent reads before it tries anything. It is made by the program after every line in the book, so it is never old:

```sh
cd ../what_sells
python3 tools/known.py
```

```text
# What is known: what makes people buy an umbrella
## Build on this: confirmed
- F1 When the rain begins between seven and nine, more umbrellas are sold. +4.10, 10.7 times luck: seen in 2 sets of cases (station, market), and in the locked drawer.
## On the way: supported
- nothing yet
## Guesses, each with the test that would decide it
- nothing yet
## Not again, unless you can say what is new: refuted
- F2 When there is a match in the town, more umbrellas are sold. -0.14, 0.4 times luck: …
- F3 In the days when wages are paid, more umbrellas are sold. +2.46, 5.4 times luck: seen in 2 sets of cases (station, market), and the locked drawer does not show it.
- F4 On Saturdays and Sundays more umbrellas are sold. -2.50, 6.2 times luck: M9 says clearly the opposite.
## The best so far
To beat: as many as on any other day with this weather
- station: early_rain, from 3 mm on: +6.00, 10.0 times luck (M2)
- market: early_rain: +4.10, 8.2 times luck (M4)
- nothing that holds yet: beach
## What to expect, before you say how sure you are
- A new idea, as it was first thought, brought +1.05 on average, between -2.50 and +4.10. 4 of 11 went that way by more than luck
- The locked drawer was asked 2 times and said yes 1 time
```

The part in the middle is the most useful one. An agent that starts tomorrow has forgotten everything, and it would find payday within an hour. Now it reads that somebody was there before.

## 6. Lift the lid

```sh
cd "$OLDPWD"
python3 starter/examples/what_sells/play.py ../what_sells truth
```

```text
               planted in this town                                          what the book says
early_rain     true at the station and at the market, more so from 3 mm on   F1 confirmed
match_day      nothing at all                                                F2 refuted
payday         true until June, and over since                               F3 refuted
weekend        the opposite, at the station                                  F4 refuted
cold           nothing at all                                                F5 refuted
dry_yesterday  true, but one umbrella a day                                  F6 refuted
```

Six out of six. The last line deserves a second look: the idea is true, and the book calls it refuted. It is refuted for this stall, where one umbrella a day does not pay for carrying it there. That
line was drawn by the owner before the first try.

One town proves little. Here are fifty, each with its own dice, in a few seconds:

```sh
python3 starter/examples/what_sells/play.py towns 50
```

```text
50 towns       planted in each of them                                       looked true once   confirmed  refuted  still open
early_rain     true at the station and at the market, more so from 3 mm on                 50          49        1           0
match_day      nothing at all                                                               0           0       50           0
payday         true until June, and over since                                             50           0       50           0
weekend        the opposite, at the station                                                 0           0       50           0
```

In all fifty towns payday looked true, and in none of them did it get through. In one of the fifty a true idea was thrown out: that is the price, and it is good to know it.

## 7. Does the page help at all?

It should not be believed either. So let the same doc work for eleven rounds without the page, as if each evening were its first, and compare the two:

```sh
python3 starter/examples/what_sells/play.py ../what_sells fresh 11
cd ../what_sells
python3 tools/known.py compare
```

```text
with the page:    11 rounds, the best number of a round is +1.23 on average
without the page: 11 rounds, -0.01
The page is +1.24 ahead. Dealt out by luck, the rounds would fall like this or better in 5 of 100 deals: the page helps
```

With these helpers it does, and that says little about yours: they do what the page says because they were written that way. An agent may read it and do something else. That is why the command is
there. Run some rounds of your own work with `page=no` now and then. In our own lab two such trials said that it did not help yet, and it took the trials to know.

## 8. Nobody tidies up afterwards

The book is `ops/known/BOOK.jsonl`, one line for each thing that happened, and each line carries a mark made from the one before. Make payday a little larger, and see:

```sh says-no
python3 -c "
book = open('ops/known/BOOK.jsonl').read().replace('\"over\": 2.8', '\"over\": 5.8')
open('ops/known/BOOK.jsonl', 'w').write(book)"
python3 tools/known.py check
```

```text
FAIL  ops/known/BOOK.jsonl: line 14 is not as it was written. Get the file back from git
```

## Your own

Take something you try again and again: the subject line of a letter, a dose, a setting of a machine, a rule for buying. Write the owner's page first ([docs/KNOWN.toml](../../kit/docs/KNOWN.toml)): what
is counted, against which yardstick, how much is worth having, and which part of your cases goes into the drawer. That is an hour's work, and it is the hour that counts: whoever writes the bars after
the first result writes them around it. How the piece gets into a project: [the guide](../../GUIDE.md), part 3. Why it looks like this: chapters 12, 18 and 41 of the book.
