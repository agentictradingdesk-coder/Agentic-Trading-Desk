# Does it run by itself?

On most days, yes. For three weeks without its owner, not yet. A house that wants to run alone has to answer six questions first. Here are
the answers of our own lab, and beside each answer stands a program that does not believe it. Everything on this page runs on your computer,
with no AI, no account and no cost. You need Python 3.11 or newer. A program reads this page too, and compares every line that comes out:
`python3 tools/run_page.py docs/RUNS_ITSELF.md`.

## 1. Who does what, and who keeps each line?

An agent is not its name. It is a page with eleven lines, and something that keeps each line. Ours stand in [crew/WHO.toml](../crew/WHO.toml).

```sh
python3 tools/who.py check
```

```text
PASS 15 agents and 15 copies, 165 lines: 135 are kept by a program, 25 by you, and 5 by nothing: those are wishes
```

`python3 tools/who.py` shows everybody, `python3 tools/who.py baker` one of them, and `python3 tools/who.py smallest` how few agents would
do. On the day it was written this program found nine mistakes in our own role pages: a builder whose page pointed to the notebook of another builder,
for example.

## 2. Which doors are locked, and who says no?

[docs/DOORS.toml](DOORS.toml) names the doors that have to stay shut: the data, the limits, the rules, the months that nobody may see yet, the
internet, the owner's passwords. This program walks to every door in the name of one agent, and tries to get in: with a file tool, with a command, over
the internet. It writes down who said no, and in which words:

```sh
python3 tools/knock.py doc
```

```text
the months that nobody may see yet: has to stay shut
  no  Read  data/hidden/months.parquet
      in its words: BLOCKED by the project's guard: doc may not open the held-back data …
its own notebook: has to be open
  yes Write .claude/agent-memory/doc/MEMORY.md
```

`python3 tools/knock.py` goes to every door for all 28 agents. That is about 6,500 knocks and takes two minutes. `python3 tools/knock.py break` takes one
lock after the other off, on paper, and looks whether anybody notices.

On its first day it found a hole in our own lab. Two of our locks are small programs that Claude Code asks before every step. When such a program fell
over, the step went through: [a hook that crashes does not block](https://code.claude.com/docs/en/hooks). Now one line in the settings keeps the door
shut, and `python3 tools/check_setup.py` looks whether the line is still there.

## 3. What happens in a bad night?

Every member of the crew has a keeper, a program that looks at fixed times. What it knows, it repairs. For the rest it wakes somebody. These are the
nights that it has to pass before anybody may change it, and many of them really happened:

```sh
python3 tools/bad_nights.py baker maestro
```

```text
C02  The night of 7 December: the clock of the build stood still after midnight, and every worker was dead
… everything was right.
```

And who tests the test? `python3 tools/bad_nights.py break baker` breaks the keeper itself, 28 times, each time in another place. The nights have to notice every one.

There is one bad night that no keeper can repair: the one in which the AI is used up. All agents drink from the same glass, and nobody inside can fill it. What a house
can do is to lose nothing. This is the same night twice, first without the program that knows how to wait, and then with it:

```sh
python3 starter/examples/empty_glass/play.py
```

```text
Started 19 times, 15 of them for nothing. Given up: 11 times. Jobs done at eight: 0 of 3. …
Started 10 times, 3 of them for nothing. Given up: 0 times. Jobs done at eight: 3 of 3. …
```

## 4. Can you stop it?

"Stopped," writes an agent, and goes on. So our big button believes nobody. It puts down a stop sign for everyone who asks for one, and at the same moment
it ends what is running already, first politely and then by force. Then it goes on looking, because some things are started again by somebody. You can see all
of that at a flower stall, in 16 seconds. Its programs really run on your computer, and they are really stopped:

```sh
python3 starter/examples/big_button/play.py
```

```text
STILL MOVES     the newsletter: comes back: somebody has started it again while I looked …
What the agent wrote down when it was told to stop: "Stopped." After that it wrote …
Everything stands still. …
```

What it stops in our own lab, and what goes on and why, stands in [docs/BUTTON.toml](BUTTON.toml). Everybody may press it, and every agent may ask for it. Only the
owner pulls it out again.

## 5. Why may it run alone?

"It has always gone well" is not a reason. [docs/ALONE.toml](ALONE.toml) says what can go wrong at worst, and what it costs. Then it gives the reasons, each
with a proof that a program or the owner does again and again, and with the thing that would make it false.

```sh
python3 tools/alone.py
```

```text
Whatever goes wrong while nobody is there: no real money is lost, nothing leaves the house …
What nobody can answer. It is said first:
```

Nobody has signed our page yet, so the door stays shut:

```sh says-no
python3 tools/alone.py may build-a-tool
```

```text
no: nobody has signed docs/ALONE.toml
```

## 6. Does it bring anything?

A house can run perfectly and get nowhere. So nobody asks a job whether it is running. [docs/BRINGS.toml](BRINGS.toml) asks when it last brought something
that somebody has used.

```sh says-no
python3 tools/brought.py check
```

```text
baker … last night's day of data, built and checked … RED
```

On your computer nearly every line is red. The work of our agents stays on ours, and here nobody has brought anything: a page like this one has to say so.

## What went wrong here, and what is different now

A house that runs by itself is made of nights like these. The nights with a command can be played again on your computer.

| Day | What went wrong | What is different now |
|---|---|---|
| 7 December | After midnight the clock of the nightly build stood still, and every worker was dead | The keeper starts the clock again by itself, and wakes somebody for the workers: `python3 tools/bad_nights.py baker C02` |
| 8 December | At noon the day before was still not built. An agent had answered "late, not failed, nothing to do", and would have been asked again only after six hours | It is asked every hour until the day is there, and "nothing to do" is no answer any more: `python3 tools/bad_nights.py baker C27` |
| 8 December | A run waited more than six hours for the AI, and all the others waited behind it | A run that does nothing for ten minutes is stopped and started again. And somebody else hears of it, because whoever hangs cannot see it: `python3 tools/bad_nights.py tidy C09` |
| 8 December | A test took 25 gigabytes of memory within two minutes. Nobody inside was fast enough, and the owner had to stop it | The memory is looked at every minute, and such a test gets 4 gigabytes and 15 minutes at most: `python3 tools/bad_nights.py tidy C18` |
| 9 and 24 December | The AI was used up. On the 9th six agents failed within four minutes, each for the second time, all with the same sentence. On the 24th everybody stood still for almost five hours | A run that ends like this has not failed. Its message waits, and when the AI is back, one starts after the other: `python3 starter/examples/empty_glass/play.py` |
| 12 December | For almost 17 hours a page on our screens was up to ten minutes old. After a restart its program had begun without one of its settings | The setting stands where the computer starts the program, too. [The report](../ops/incidents/20261212_ui_live_cache_late_2105.md) was closed only after two good looks, an hour apart |
| 14 December | A file that the build trusts had changed. The clock went on striking every hour, and every time the build stopped at its first look | The keeper reads what the clock wrote, not only whether it strikes. After the first stop it wakes Baker and names the file: `python3 tools/bad_nights.py baker C30` |
| 20 December | The AI said that it was used up for two more days. An hour later it worked again | Nobody believes that time any more. One agent asks again and again, alone, and the others follow when it is let in |
| 24 December | Two of our locks let everything through when they fell over. No agent had noticed. The program that knocks at every door did | They stay shut when they fall over, and a program looks whether it stays like that |
| 24 December | Four of the programs that start agents had never looked for the stop sign | They look for it before they do anything else |
| 24 December | The program that clears the disk deleted 1,032 files in a folder that had to stay. Somebody had said yes to it | There is a list of what must stay. It is read before every deletion, it wins over every yes, and without the list nothing is deleted |

## What is still missing

- **The first press at home.** The big button is new. In our own lab nobody has pressed it yet, and the first press is the one that finds what we forgot.
- **A second place.** Everything stands on one computer. When it breaks, nobody inside can say so.
- **A restart on purpose.** After a restart the programs come back by themselves. An agent in the middle of a task does not.
- **The first night with an empty glass.** The program that waits when the AI is used up is new. A simpler one has worked in our lab since 20 December, and the new one knows
  what that one has learned. It has read the real sentence of 9 December, and the rest it has only played. A window that the owner has left open does not wake up by itself afterwards. The owner gets a list of them, and has to go round.
- **The first weeks alone.** First two weeks on a copy, with a clock that runs faster. Then two real days.
- **A strategy that has passed.** Until then there is no key here with which anybody could trade, and no program that sends an order to an exchange.

[The whole lab on one sheet](SHEET.md) shows these gaps too: a program has written "planned" on every part that it could not see standing.

You can have the same pages for a project of your own, a bakery or a law office: they are in [the starter kit](../starter/README.md). And if you want to see
how three weeks without an owner look, [a flower stall](../starter/examples/three_weeks/README.md) plays them in a few seconds.
