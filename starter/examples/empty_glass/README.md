# The empty glass

A bakery, eight agents, and one AI for all of them. They drink from the same glass, and at a quarter past two in the night it is empty. "Until ten to seven," says the AI.
In truth it is full again at ten to five, but nobody knows that.

Both of it happens. On 9 December 2026 six agents of our own lab failed within four minutes, every one of them for the second time, and all with the same sentence.
[Our book of cases](../../../testlab/LABOWNER_CASES.md) still has it, word for word. On 20 December the sentence named a time that lay two days away, and an hour later the
agents worked again. Here is such a night, played twice in a few seconds. No AI runs: in its place stands a small program with a glass. The mail and its clock are the real
ones of the kit.

```sh
python3 starter/examples/empty_glass/play.py
```

```text
02:15  the glass is empty
02:20  mail for doc: count the rolls of December
02:20  doc started: ended at once, a failure
02:22  doc started: ended at once, a failure
02:23  given up, and passed on to maestro
02:23  maestro started: ended at once, a failure
04:50  the glass is full again
Started 19 times, 15 of them for nothing. Given up: 11 times. Jobs done at eight: 0 of 3. Your mail:
02:15  the glass is empty
02:20  doc started: ended at once, and nobody calls it a failure
03:21  caretaker started: ended at once, and nobody calls it a failure
04:22  caretaker started: ended at once, and nobody calls it a failure
04:50  the glass is full again
05:23  caretaker started: done
05:28  maestro started: done
05:33  doc started: done
05:38  nitpick started: done
Started 10 times, 3 of them for nothing. Given up: 0 times. Jobs done at eight: 3 of 3. Your mail:
02:21  The AI is used up since 02:21
02:30  while the AI is away: the copy of last night is not there
```

## The first night

Nothing in this house is broken, and every program does what it should. A run that fails twice hands its message on to maestro, because maestro knows what to do. But
maestro drinks from the same glass, and fails too. So the message goes on to you. At a quarter to four all three jobs of the night lie on your desk, and you are asleep.

At ten to five the glass is full again. Nobody lifts a finger. Everybody has handed the job on, and nobody has it.

## The second night

The same mail, and one more program that knows four things:

- **The last sentence counts.** A run that ends with "You've hit your session limit" has not failed. Its message goes back into the box, and nobody counts a try.
- **Whoever is thirsty can wait.** Asking does not fill a glass. But the time that the sentence names is not always true, so once an hour one of them asks, alone. At 05:23 it
  gets a drink, almost an hour and a half before that time.
- **One after the other.** When it is full again, the first one drinks alone, and the next one five minutes later. Eight at once, and it may be empty again before one
  single job is done. You say who comes first. Here it is the caretaker, who has to look after the house.
- **What needs no AI goes on:** the clock, the checks, the repairs, the big button. And if a program finds something in such a night, it tells you. There is nobody else
  who could look at it.

If the AI does not say anything at all, the program waits ten minutes and lets one member ask again. It treats that like a glass, too, only that nobody knows how long
it will take.

## What it cannot do

It cannot fill the glass, and it does not look for a way around the limit. It also cannot wake a window that you have left open yourself. Write these windows on the
list `by_hand`, and when the AI is back you get the list as a message.

For your own project: [the settings](../../kit/team.toml), part `[ai_away]`, [the program](../../kit/tools/ai_away.py), and the piece `ai-away` in
[the guide](../../GUIDE.md), part 6, point 7. `python3 tools/ai_away.py read "<a sentence>"` says what it makes of the sentence that your own AI has for this. In the book of this
lab it is in chapters 3 and 24.
