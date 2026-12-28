# They will ask

If agents work with other people's money, investors, auditors and regulators ask questions. These are the ones they ask today, taken from their own papers (the list is at the end). Under each one: where your desk has the answer,
and what is still yours to do, because no program can do it for you.

This is no legal advice. Which rules hold for your firm is a question for your lawyer. Take this page along: it saves you both the first hour.

## Who decides

**1. Where does a person decide, and where an agent?** <sub>FINRA, CFA Institute, Cambridge Associates</sub>
- *At the desk:* it stands on one page, `DESK.toml`. An agent can work, ask and take things down. It can never say yes. `proof.html` shows, for each decision, who took it.
- *Yours:* that people read before they sign. The desk can prove that somebody signed. It cannot prove that they thought about it.

**2. Who is responsible when an agent is wrong?** <sub>CFA Institute, Mercer, EU and UK rules (article 1)</sub>
- *At the desk:* every agent has a boss, by name. Every yes is signed with a key that opens only with the passphrase of that person.
- *Yours:* the people on the page know what they answer for, and it stands in their job description too.

**3. Can one person alone bring money in motion?** <sub>EU and UK rules (article 1), FCA</sub>
- *At the desk:* money for an idea takes two signatures. Whoever answers for the agent that had the idea cannot give the only one. Whoever had the idea cannot count its test. Limits, orders and going on after a stop can each belong to somebody else.
- *Yours:* if you are only two people, say so before they ask.

**4. How do you keep an agent from doing more than it was asked to?** <sub>FINRA, CFA Institute</sub>
- *At the desk:* an agent has the tools that the page gives it, and no others: no files, no terminal, no broker, and the internet only if the page says so. `desk.py agent <name>` prints the list. What it is told to do is signed as well.
- *Yours:* the AI that people in your firm use outside of the desk. And if an agent has a terminal on the same computer, give the desk a user of its own.

## What has to be true before money goes in

**5. How was this idea tested, and who counted?** <sub>EU and UK rules (article 5), Mercer</sub>
- *At the desk:* `desk.py proof <idea>`. A second agent counts every trade again from the prices of the desk: enough trades, something left after costs, better than any other day, more than luck, not only a few lucky ones, there in both halves of the time.
- *Yours:* past prices that also have the companies that are gone by now. With only today's winners every rule looks good.

**6. How many things did you try before this one looked good?** <sub>everybody who has bought a backtest before</sub>
- *At the desk:* the desk counts. Every setting of every rule that was ever tried here makes the bar higher for the next one, also the ones nobody wrote down.
- *Yours:* what was tried somewhere else. There the desk only knows what people tell it.

**7. How long did it run without money, and what would have made you say no?** <sub>CFA Institute</sub>
- *At the desk:* both stand on the page before the idea does: so many trading days on paper, then five questions about whether it keeps what its test had promised. The ideas that failed are in the record too.
- *Yours:* not to shorten the road because this one looks so good.

**8. Who has argued against it?** <sub>US guidance on models, FCA</sub>
- *At the desk:* one agent looks for the strongest reasons against it, a second one says how strong they are. Whoever signs sees them in the question, also strong ones from an earlier try that are missing now.
- *Yours:* somebody who knows this market. A person like that finds what no agent finds. Their reasons can go into the same list.

**9. What happens when it stops working?** <sub>Mercer, FINRA</sub>
- *At the desk:* every idea says beforehand how much it may lose. After that it stops by itself. It also has to be proven again and again, or it goes back down.
- *Yours:* to let it go.

## Limits

**10. What does an order have to pass before it goes out?** <sub>EU and UK rules (article 15), SEC rule 15c3-5, ESMA</sub>
- *At the desk:* the agent may give orders, the idea may trade, its rule wants exactly this tonight, the size, the price beside the last one, the money of the idea, one name, all together, orders a day, the same order twice. One no is enough. The numbers stand on the page, and every no is in the record.
- *Yours:* the same limits once more at your broker. The desk cannot stop an order that somebody types in there by hand.

**11. Can you stop everything at once? When did you last try?** <sub>EU and UK rules (articles 12 and 14), FINRA</sub>
- *At the desk:* `desk.py stop`. Anybody may press it, only people let it go on. It also stops by itself after a loss that is too big. Every sixty days somebody has to try it for real, or nothing goes up any more.
- *Yours:* a stop at the desk takes the orders out of `orders/to_send.csv`. Your own program has to take them back at the broker too. Try that as well, and settle who is awake.

**12. Who can change a limit?** <sub>EU and UK rules (articles 11 and 15), ESMA</sub>
- *At the desk:* nobody alone. The question that people sign shows the old line and the new one. The page also covers the programs, every ability with its settings and what each agent is told: change one letter, and it does not count until it is signed.
- *Yours:* look at all changes of a year together. Many small ones can be a big one, and a regulator adds them up.

**13. How would you notice a trade that nobody ordered?** <sub>EU and UK rules (article 17), FINRA</sub>
- *At the desk:* every evening each trade that your broker reports is laid beside the order that was allowed. More than ordered, a price that never was, an order nobody gave: the desk stops.
- *Yours:* compare what you hold with your broker's own list too, at least once a month.

## The record

**14. Can you show what happened on that day, and why?** <sub>FINRA, Cambridge Associates</sub>
- *At the desk:* `record/` has every step in the order in which it happened, `runs/` every piece of work with all its tries, `proof.html` the same for people.
- *Yours:* the desk keeps what an agent did and what reason it gave, not what it was thinking. If you want the whole conversation, keep the log of your AI program as well.

**15. How do we know that nobody changed it afterwards?** <sub>FINRA, auditors</sub>
- *At the desk:* every line carries the fingerprint of the line before it, and every signature covers everything that stood there before. `desk.py check` reads it all again. They can run it themselves.
- *Yours:* it prints a number. Send it to somebody outside, your auditor for example, once a month. Whoever has it can prove that the lines before it are still the same.

**16. How long do you keep it?** <sub>EU and UK rules (article 28)</sub>
- *At the desk:* plain text files, one a month. You can read them in thirty years without us.
- *Yours:* the number of years. For very fast trading the rule above says five. Ask which one is yours.

## The AI itself

**17. Which AI do you use, for what, and who sees our data?** <sub>Cambridge Associates, FINRA, AIMA</sub>
- *At the desk:* the page lists every agent and what it is for, and can name the model. The programs of the desk send nothing anywhere.
- *Yours:* what an agent reads goes to the company whose AI it is. Read in its contract how long it stays there and whether they learn from it. Names of clients have no place at the desk.

**18. How do you know that it does not make numbers up?** <sub>FINRA, AIMA</sub>
- *At the desk:* the keeper looks at each number an agent writes: does it stand in the table that a program counted, or in the sentence of the report that it names? If not, the step is not done. A second agent reads the report again without knowing the first answer.
- *Yours:* a right number can be understood wrongly. That is what questions 1 and 8 are for.

**19. What if the maker changes the model, or it is down tomorrow?** <sub>CFA Institute, Mercer, FINRA</sub>
- *At the desk:* if the page names a model, another one needs a signature. The limits, the count of the day, the stop and the orders of rules that a program can follow need no AI at all: `desk.py tonight`.
- *Yours:* one evening a quarter without AI, for practice. And before you sign for a new model: let it do ten old pieces of work again, and compare.

**20. What if somebody hides an order to your agent in a mail or a report?** <sub>FINRA</sub>
- *At the desk:* whoever gives orders never sees the internet: the page does not let you give both to one agent. The one that reads reports cannot give orders. And whatever a text talks an agent into: only a signed idea can trade, and only inside of its limits.
- *Yours:* keep it like that when you change the page.

## Once a year

**21. Do you look at all of it again?** <sub>EU and UK rules (article 9), FCA, SEC rule 15c3-5</sub>
- *At the desk:* `desk.py check`, the whole record, and every page that ever counted.
- *Yours:* the look itself. Do the limits still fit? What did the desk refuse most often, and what does that tell you? Was the button tried? Who has left, and does their key still count? Write the answers down, and let the people at the top sign.

**22. What do you tell your investors about it?** <sub>CFA Institute, Cambridge Associates</sub>
- *At the desk:* `proof.html` was made for them. Give them the page, and offer the folder.
- *Yours:* say what is true and nothing more. Regulators have gone after firms that talked about more AI than they had.

## What this desk does not cover

- **Fast trading.** In the EU and the UK whoever trades by program during the day also needs alarms within seconds, tests under double load and more. This desk decides once a day.
- **Market abuse.** Nobody here looks for orders that push a price. Your broker does some of it, the duty stays yours.
- **Clients.** Whether something fits a client, what it may cost them, what they have to be told: not here.

It may still count as trading by program. As ESMA reads the rule, it is enough that a program decides a single thing about an order.

## Where the questions come from

Read on 28 December 2026.

| | |
|---|---|
| FINRA, the watchdog of US brokers | [AI, in its report for 2027](https://www.finra.org/rules-guidance/guidance/reports/2027-finra-annual-regulatory-oversight-report/ai), and [orders that go straight to the market, SEC rule 15c3-5](https://www.finra.org/rules-guidance/guidance/reports/2026-finra-annual-regulatory-oversight-report/market-access-rule) |
| FCA, the UK regulator | [What it saw at firms that trade by program](https://www.fca.org.uk/publications/multi-firm-reviews/algorithmic-trading-controls-high-level-observations) |
| EU and UK rules for trading by program | Regulation 2017/589, "RTS 6": [EU](https://eur-lex.europa.eu/eli/reg/2017/589/oj), [UK](https://www.legislation.gov.uk/eur/2017/589) |
| ESMA, the EU regulator | Its paper of 26 February 2026, [as Deloitte explains it](https://www.deloitte.com/uk/en/blogs/ecrs/mind-the-gaps-why-esma-s-algorithmic-trading-supervisory-briefing-is-a-turning-point-for-firms.html) |
| US guidance on models at banks | April 2026, [as KPMG explains it](https://kpmg.com/us/en/articles/2026/model-risk-management-revised-interagency-guidance-reg-alert.html). It leaves AI agents out for now, and asks banks for their usual care |
| CFA Institute | [Ten questions to a manager who uses AI](https://rpc.cfainstitute.org/blogs/enterprising-investor/2026/ai-hype-meets-gatekeepers) |
| Cambridge Associates, who choose funds for investors | [What they look for](https://publishedresearch.cambridgeassociates.com/wp-content/uploads/2026/03/2026-03-ODD-in-Focus-AI-Usage-Governance-and-Compliance.pdf), March 2026 |
| Mercer, who do the same | [Their five questions](https://www.mercer.com/en-us/insights/investments/ai-in-operational-due-diligence/) |
| AIMA, the association of hedge funds | [What holds its members back](https://www.aima.org/article/press-release-gen-ai-moves-deeper-into-the-front-office-but-not-beyond-human-accountability.html), November 2026: that it is wrong (58%) and that data gets out (51%), long before the price (8%) |
