# Three weeks without the owner

A flower stall. An agent orders the flowers, and the owner is on an island. The stall, the agent, the grower and the 300 euros are made up. What is real are two programs
of the kit, and what they say: `tools/alone.py` looks every morning whether the house may run alone, and `tools/brought.py` asks every job when it last brought something
that somebody has used. It takes a few seconds:

```sh
python3 starter/examples/three_weeks/play.py
```

```text
Sat 06 Feb  order sent    4 of 4
Sun 07 Feb  order sent    4 of 4
Mon 08 Feb  order sent    4 of 4
Tue 09 Feb  order sent    4 of 4
Wed 10 Feb  order sent    4 of 4
Thu 11 Feb  nothing sent  nobody is at home: "copy" does not hold: no good copy of 2027-02-11.md (1 of 6 lists)
Fri 12 Feb  order sent    4 of 4
Sat 13 Feb  order sent    4 of 4   RED: stall_planner
Sun 14 Feb  order sent    4 of 4   RED: stall_planner
Mon 15 Feb  nothing sent  nobody is at home: "button" is out of date: done on Mon 8 Feb, good for 7 days   RED: stall_planner
Tue 16 Feb  order sent    4 of 4   RED: stall_planner
Wed 17 Feb  nothing sent  nobody is at home: the page was changed after it was signed on Fri 5 Feb: read it again, and sign again   RED: stall_planner
Thu 18 Feb  order sent    4 of 4   RED: stall_planner
Fri 19 Feb  order sent    4 of 4   RED: stall_planner
Sat 20 Feb  order sent    4 of 4   RED: stall_planner
Sun 21 Feb  order sent    4 of 4   RED: stall_planner
Mon 22 Feb  order sent    4 of 4   RED: stall_planner
Tue 23 Feb  order sent    4 of 4   RED: stall_planner
Wed 24 Feb  order sent    4 of 4   RED: stall_planner
Thu 25 Feb  order sent    4 of 4   RED: stall_planner
Fri 26 Feb  order sent    4 of 4   RED: stall_planner
Sat 27 Feb  nothing sent  nobody is at home: the last day was Fri 26 Feb   RED: stall_planner
```

## What stood on the page

Before leaving, the owner wrote one page and signed it: [ALONE.toml](ALONE.toml). On top stands one sentence: whatever goes wrong in these three weeks, it costs at most 300
euros, it comes to rest by itself, and everything else can be put back as it was. Below it stand four reasons, each with a proof and an "unless". Three proofs are small
programs, and they are done again every morning. The fourth is a button that only the owner can press, and it is good for a week.

- **Thursday the 11th.** One list was copied only by half. The proof "copy" did not hold, so no order left. On Friday the copy was whole again.
- **Monday the 15th.** The button had to be pressed again, and the owner was swimming. The stall waited. From one o'clock everything was in order again.
- **Wednesday the 17th.** Somebody had made 800 euros out of the 300 on the page. A page that was changed is not signed. On the same day a storm came, and the house
  cancelled an order: what makes things smaller may always happen.
- **Saturday the 27th.** The last day is over. Nothing leaves until somebody signs again.

## What nobody would have noticed

The orders left, the proofs held, and from the 13th on one line was red. The planner had not brought a plan since the owner had gone. It may spend 5 dollars on a run, and
only 4 were left in the purse for the night. Two sensible limits, and together they are a standstill. At home the owner had said "oh, go on" every evening, without noticing it.

This is the page for the first hour back:

```text
YOUR FIRST HOUR BACK     away since Sat 06 Feb 00:00, 21 days

1. What stands still?
   stall_planner (a plan for next week, or none): nothing since Fri 05 Feb 16:00

2. What waits for you, and since when?
       21 days  Tonight's purse holds 4 dollars, and a plan may cost 5. May I begin? (stall_planner, number 1, asked 21 times)

3. What has the house done by itself?
   Sat 06 Feb 09:00  send-an-order (18 times, the last one Fri 26 Feb 09:00)
   Wed 17 Feb 11:00  cancel-an-order

4. What should have happened, and did not?
   stall_planner: a plan for next week, or none. At least 3 due, 0 came
   Thu 11 Feb 09:00  send-an-order was refused, because nobody is at home: "copy" does not hold: no good copy of 2027-02-11.md (1 of 6 lists)
   Mon 15 Feb 09:00  send-an-order was refused, because nobody is at home: "button" is out of date: done on Mon 8 Feb, good for 7 days
   Wed 17 Feb 09:00  send-an-order was refused, because nobody is at home: the page was changed after it was signed on Fri 5 Feb: read it again, and sign again
   Sat 27 Feb 09:00  send-an-order was refused, because nobody is at home: the last day was Fri 26 Feb
```

Read it from the last question to the first.

## Your own

The empty pages are [ALONE.toml](../../kit/docs/ALONE.toml) and [BRINGS.toml](../../kit/docs/BRINGS.toml). Into a project that you have:

```sh shown-only
python3 starter/import_piece.py alone --into ~/my_project --write
```

[GUIDE.md](../../GUIDE.md), part 8, goes through it step by step. To look at the stall's files, keep them: `play.py --keep ~/stall`.
