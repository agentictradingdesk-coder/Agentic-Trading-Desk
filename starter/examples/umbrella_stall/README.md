# A hundred evenings at an umbrella stall

Anybody can say on Tuesday why it had to rain on Monday. This example is about saying it on Sunday. Three helpers of an umbrella stall make two calls every evening: will it rain
tomorrow, and how many umbrellas will be sold? They write the call down before it is decided, with a number that says how sure they are. A program looks up every single one, and
in the end there is a page on which nobody can boast. The stall and its weather are made up; the program is the kit's own, and every answer below is what it says.

Take the stall, and put the piece "calls" into it. From the folder of this repository:

```sh
cp -r starter/examples/umbrella_stall/stall ../umbrella_stall
python3 starter/import_piece.py calls --into ../umbrella_stall --write
cp ../umbrella_stall/CALLS.toml ../umbrella_stall/docs/CALLS.toml
python3 starter/examples/umbrella_stall/season.py ../umbrella_stall before
```

```text
365 days of last year: it rained on 162 of them
```

## 1. The question comes first

`docs/CALLS.toml` is the owner's page. For each question it says which price, which rain, which day; what counts when it falls exactly on the line; until when it has to be said;
and which program looks it up. Nobody can argue about it afterwards, because there is nothing left to argue about. The helper gets it as a card:

```sh
cd ../umbrella_stall
python3 tools/calls.py card rain 2027-03-01 --by careful --now 2027-02-28T19:00:00Z
```

```text
Question        Will it rain at the stall on 2027-03-01: 0.2 mm or more between 08:00 and 18:00 UTC?
If it is equal  exactly 0.2 mm is a yes
The mug         44 in 100 (yes for 162 of 365 days before)
Say it before   2027-02-28 20:00 UTC
Looked up by    a program, after 2027-03-01 18:10 UTC
Your own list   empty: none of your calls has been looked up yet
To hand it in   python3 tools/calls.py say rain 2027-03-01 <1 to 99> --by careful
                or the word mug in place of the number: "I know no more than the mug"
```

The mug is the opponent. A mug on the shelf knows nothing about clouds, but it can say how often it usually rains, and it has never been embarrassed. Whoever cannot beat it has
not said anything. (`--now` is there because these days are made up. In your project the clock on the wall counts, and the program refuses any other.)

## 2. What is not taken

```sh says-no
python3 tools/calls.py say rain 2027-03-01 probably --by careful --now 2027-02-28T19:00:00Z
```

```text
calls: how sure? A number from 1 to 99, and not 'probably': how many times in 100 would the answer be yes?
```

```sh says-no
python3 tools/calls.py say umbrellas 2027-03-01 12 --by careful --now 2027-02-28T19:00:00Z
```

```text
calls: a size needs its width: <low>..<high>, and not '12'. It should lie inside 80 times in 100
```

It also refuses a second call for the same day, a call that comes after eight in the evening, and a call about something that can be looked up already.

## 3. The season

`careful` and `loud` can both read the sky, and they read it equally well. `careful` says what it believes. `loud` wants to be taken seriously: when it thinks 60, it says 99.
`copycat` cannot read the sky at all, and says so by handing in the mug. This plays a hundred evenings, 600 calls, in about twenty seconds:

```sh
cd "$OLDPWD"
python3 starter/examples/umbrella_stall/season.py ../umbrella_stall play
cd ../umbrella_stall
python3 tools/calls.py
```

```text
100 evenings, 3 helpers, 2 questions: 600 calls. The last day was 2027-06-08
rain: Will it rain at the stall on {day}: 0.2 mm or more between 08:00 and 18:00 UTC?
  yes for 45 of 99 days looked up, 1 could not be answered
  careful        99 calls  score 0.183, the mug 0.248: better than the mug (26 in 100)
  copycat        99 calls  score 0.248, the mug 0.248: the same as the mug
  loud           99 calls  score 0.287, the mug 0.248: no more than luck could make
umbrellas: How many umbrellas does the stall sell on {day}?
  100 days looked up
  careful       100 calls  score 32.8, the mug 36.06: no more than luck could make
  copycat       100 calls  score 36.06, the mug 36.06: the same as the mug
  loud          100 calls  score 84.53, the mug 36.06: worse than the mug (134 in 100)
```

A small score is a good score. `loud` knows exactly as much as `careful`, and it did no better than somebody who knows nothing. It threw its knowledge away by shouting. On one day the
rain gauge was broken: that day counts for nobody, and it is on the page all the same.

Look at the umbrellas too: there `careful` is ahead of the mug, and the program does not say "better". After a hundred calls so small a lead can still be luck.

## 4. When it said 99, how often did it come?

```sh
python3 tools/calls.py list loud
```

```text
rain: 100 calls by loud, 99 of them looked up
  it said    it came    how often
     1         28         57  too sure
    99         69         42  too sure
  score 0.287, the mug on the same days 0.248: no more than luck could make
umbrellas: 100 calls by loud, 100 of them looked up
  22 in 100 answers lay inside; it should be 80. On average it was 2.43 wide
  score 84.530, the mug on the same days 36.060: worse than the mug
```

This list stands on the card the next time `loud` asks for one. Nobody has to tell it to be more modest. It reads that its 99 came 69 times, and it reads it before it writes down the next number.

## 5. Nobody tidies up afterwards

The calls and the answers are two books in `ops/calls/`, one line for each. Each line carries a mark that was made from the line before it. For 4 March `loud` had said 99, and it stayed dry. Turn the 99 into a 1, and see what happens:

```sh says-no
python3 -c "
book = open('ops/calls/CALLS.tsv').read().replace('loud\train\t2027-03-04\t99', 'loud\train\t2027-03-04\t1')
open('ops/calls/CALLS.tsv', 'w').write(book)"
python3 tools/calls.py check
```

```text
FAIL  ops/calls/CALLS.tsv: line 21 is not as it was written. Get the file back from git
```

## Your own

Look for something that somebody in your project says every day, or for every piece of work: this parcel will be there on Friday, this release will not have to be taken back, this patient
can go home tomorrow. Make one question of it in [docs/CALLS.toml](../../kit/docs/CALLS.toml): what exactly, by when, what if it is equal, and which small program looks it up. A question can be about a
day, or about a case with a name. Let the agents say their number for a month before you believe any of them, and before you ask for more questions: among forty who know nothing, one looks good by
luck. How the piece gets into a project: [the guide](../../GUIDE.md), part 3. Why it looks like this: chapter 35 of the book.
