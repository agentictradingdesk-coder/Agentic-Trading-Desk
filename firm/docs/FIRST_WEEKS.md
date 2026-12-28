# The first weeks

What to do from the first day until the first money goes in, and what to expect. Two people with half an hour a day are enough. No money moves before the third month, and that is on purpose.

You need: a computer that is on in the evening, past prices of what you trade (two years or more), one idea, and somebody who is allowed to say no.

## Week 1: the page

| Day | What | Done when |
|---|---|---|
| Monday | `desk.py start my-desk`, and answer the eight questions with the guide ("Set up a desk for us"). Read the page aloud to each other, once, from top to bottom | nobody has to ask what a line means |
| Tuesday | Each person who signs makes a key, in a terminal of their own. The page is signed | `desk.py check` says that it counts |
| Wednesday | Past prices into `data/prices.csv`. Let the watcher look at them before anybody tests an idea on them | every strange price has a reason, or is gone |
| Thursday | The first evening: new prices into `data/in/`, then `desk.py day` and `desk.py show` | `desk.html` shows today |
| Friday | Press the stop button: `desk.py drill <name>`. Then try three things that must not work: an order without an idea, a step up without a test, an order while everything is stopped | you have heard the desk say no three times |

**If you argue about a limit, you are doing it right.** It is the first time that it stands anywhere.

## Week 2: the first idea

**A trading firm.** Take an idea that you believe in. The scout writes its rule in a sentence and tries it on the past. The tester counts again, the skeptic argues against it, and the people decide whether it goes on paper.

**An investing firm.** Take one company that you know well. The reader takes the numbers out of its last report, the analyst writes the case and what would prove it wrong, the skeptic argues against it.

Expect a no. In our made-up year 25 ideas were written down, and two had money at the end. A no in the first week means that the desk works. Read the reason, and do not repair the rule until it passes: every try is counted.

If the idea trades somewhere already, it begins on paper all the same. Nobody at this desk has counted it yet.

## Week 3: the evenings go by themselves

Put the evening into your daily plan (cron, launchd). `desk.py agent <name>` gives you the line for each agent. For a market that closes at 22:00:

```
05 22 * * 1-5   your own program: the new prices into data/in/prices.csv, what was traded into orders/fills.csv
15 22 * * 1-5   the watcher checks the prices
45 22 * * 1-5   cd ~/my-desk && python3 ~/firm/desk.py day && python3 ~/firm/desk.py tonight --as trader ; python3 ~/firm/desk.py show
00 23 * * 1-5   scout, tester and skeptic, one after the other
30 08 * * 1-5   people: desk.py todo, sign or refuse, ten minutes
45 08 * * 1-5   your own program: orders/to_send.csv to the broker
```

This week look every morning, also when nothing waits. You will find two or three things that you want otherwise. Change the page, and sign it again.

## Week 4: look back

Sit down for an hour, with everybody who signs.

1. **What did the desk refuse, and was it right?** The record has every no with its reason. A limit that says no every evening is too tight, or somebody is trying something.
2. **Show `proof.html` to somebody who has never seen the desk.** Can they say who decided what, and why? If not, it is the reasons people give when they sign: write better ones.
3. **Let the second eyes look at an agent's work.** Take five old pieces and do them yourself. Do you come to the same?
4. **`desk.py check`**, and send its last number to somebody outside.
5. **Read the 22 questions** in [They will ask](THEY_WILL_ASK.md), the lines with "Yours". Who does each of them, and until when?

## Month 2 and 3: paper

Sixty trading days are long. Use them:

- **Your own abilities.** What does your firm do in its own way? Each one becomes a page, a program and a keeper: [how](../abilities/README.md).
- **The way to the broker**, with paper orders first. Your program reads `orders/to_send.csv` and writes `orders/fills.csv`. When an order disappears from the first file, it has to be taken back at the broker too. Test exactly that.
- **A second copy of the record** on another disk: one line on the page, `copy = "/where/it/goes"`.
- **More ideas.** Most of them will stay where they are. That is what the stage is for.
- **The stop button again**, after sixty days. The desk will remind you.

## The first money

It is small on purpose: 2% of all the money for one idea, unless your page says otherwise. Two people sign. Now watch what paper could not show: the price that you really get, and how it feels to lose.

If it keeps its promise for another sixty days, it can go up. If it loses more than it was allowed to, it goes down by itself, and nobody has to be brave.

## When something is wrong

| It says | What happened | What you do |
|---|---|---|
| `NO. ...` | a rule on your page stands in the way | read the reason. It is the whole one |
| `NOT YET. ...` | the keeper found a fault in a piece of work | the agent repairs it. After three tries it asks you |
| `STOPPED: ...` | too much was lost, something was traded that nobody ordered, a program was changed, or somebody pressed the button | find the reason first, write it down, then `desk.py go`, and somebody signs |
| `THE DESK STANDS STILL. ...` | the record itself was changed | touch nothing. Look for the second copy, and find out who was at the computer |
| `The passphrase was not right` | it was not | nobody can help with a lost passphrase. Move the old key away and make a new one: somebody else has to say that it is really yours |
| you took a newer version of these programs | the desk stops, because they are not the ones that were signed | `desk.py page`, and sign it. Best before the next evening, then nothing stops |
| somebody leaves the firm | their key must not count any more | take them off the page. The others sign it |
