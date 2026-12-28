# A lab in which AI agents look for a trading strategy, and programs make sure that nobody fools themselves

<!-- made by tools/sheet.py from docs/SHEET.toml: change that page, and then: python3 tools/sheet.py build -->

The whole house on one sheet. A person has drawn it. A program has set the two words: "stands" means that a command has just shown it, and "planned" means that nothing has.

```mermaid
flowchart LR
  r0(["Prices come in<br/>planned"])
  r1["The data<br/>stands"]
  r2["The research<br/>stands"]
  r3(["The decisions<br/>planned"])
  r4(["The last door<br/>planned"])
  r5["What you see<br/>stands"]
  r6["The floor<br/>stands<br/>all the others use it"]
  r7["The workshop<br/>stands"]
  r8["The practice ground<br/>stands"]
  r9["The toolbox<br/>stands<br/>all the others use it"]
  r0 -->|"what the exchanges said, as they said it"| r1
  r1 -->|"a clean table with a stamp, a card for each source and a card for each number"| r2
  r8 -->|"a market or a night with a known answer"| r2
  r2 -->|"an answer, and usually it is a no"| r3
  r1 --> r3
  r3 -->|"an order, or nothing"| r4
  r1 --> r5
  r2 --> r5
  r3 --> r5
  r4 -->|"what was really bought and sold, and for how much"| r5
  r7 -->|"tools with a version that nobody changes afterwards"| r5
  r8 --> r5
  classDef planned stroke-dasharray: 5 5
  class r0,r3,r4 planned
```

## The rooms

| Room | What it does | What it hands on | Who thinks there | |
|---|---|---|---|---|
| Prices come in | Writes down every trade, the order book and the news of the exchanges, in the second in which they arrive | what the exchanges said, as they said it | nobody | **planned**. on a download nobody can see it. In our lab it runs day and night |
| The data | Makes one clean table of the day before out of everything that came in, and puts a stamp on it when it is whole | a clean table with a stamp, a card for each source and a card for each number | nobody | **stands** |
| The research | Puts one question to the table. An agent looks for the answer, a second one looks for what is wrong with it, and a program counts again | an answer, and usually it is a no | an AI, between a question that is sealed and a program that counts again | **stands** |
| The decisions | Turns an answer that has held into an order with a size and an end, or, much more often, into no order | an order, or nothing | nobody. An AI has worked on the rule before, and you said yes to it | **planned**. a rule that has passed. The costs, the size, the limits and the account on paper are here and tried |
| The last door | Sends an order to an exchange, or refuses it | what was really bought and sold, and for how much | nobody | **planned**. everything, on purpose. No program here can send an order to an exchange |
| What you see | Brings what really happened back on one page, each number with the place that it comes from | one page in the morning | an AI, only where something has to be put into words | **stands** |
| The floor | Carries the rest through the night: starts the work, watches it, repairs what it knows, and calls somebody for the rest | a night in which everything was done, or a page that says what was not | an AI, only for what no program knows how to repair | **stands** |
| The workshop | Builds, tries and releases the tools of all the other rooms | tools with a version that nobody changes afterwards | an AI writes them, and another one tries to break them | **stands** |
| The practice ground | Made-up markets and made-up nights whose answer the owner knows, to try everything before it touches something real | a market or a night with a known answer | nobody | **stands** |
| The toolbox | Small programs that every room uses: the settings, the way a check prints its lines, the owner's own way of counting |  | nobody | **stands** |

## The back of the sheet: what must never happen

| What must never happen | Who says no | |
|---|---|---|
| A number lies on the table, and nobody knows where it comes from | the card of the number (tools/number_card.py) | **stands** |
| An answer has seen the day that it is about | the leak check: it takes the future away and looks whether the answer changes (tools/check_leaks.py) | **stands** |
| An order goes out, and nothing says when it ends | the limits, before each order (tools/limits.py) | **stands** |
| A number stands on your page that is not in the books | the check of the report (tools/check_report.py) | **stands** |
| Something is changed, and there is no way back | the program that makes changes. It tries the way back first (tools/change.py) | **stands** |

## What we want, in sentences that can turn out to be wrong

1. After all costs we have more than somebody who bought on the first day and then did nothing: the same money, the same coins, the same time
2. We never lose more than the amount that is written down before the first order
3. For every order we can say why it should work, and who is on the other side
4. We get better from month to month, and we can show by what
5. When we stop is settled before we begin

## How others have done

Of the people in Brazil who bought and sold within the same day, and did so on at least 300 days, 97 of 100 lost money. Over ten years 83 of 100 funds with large American companies did worse than the plain list of 500 companies. We may well be one of them. So the most important thing here does not win. It finds out early, cheaply and honestly whether we do.

## What we are not building

- the fastest: we do not race anybody
- anything with borrowed money, or with other people's money
- advice for anybody
- a promise. When there is nothing to find, that is what the report says
