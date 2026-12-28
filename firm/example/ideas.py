"""The ideas of the scout: what it says about each one, and the rule with the numbers that it tries.

(name, what it sees, why it would pay, who is on the other side, the rule)
"""
import re

IDEAS = [
    ("new-highs-go-on", "A share at its highest price for weeks goes on rising for some days.",
     "Many people only notice a share when it is in the news with a new high, and they come late.", "Holders who are glad to take their profit and sell too early.",
     "Buy when it closed at its highest of 20 / 40 / 60 days. Hold it for 3 / 5 / 8 days."),
    ("falls-come-back", "A share that falls much harder than it usually moves comes back a little in the next days.",
     "Some have to sell today, whatever the price. Whoever waits with them is paid for it.", "Funds that have to give money back today, and people whose loss limit was reached.",
     "Buy when it fell at least 2.2 / 2.6 / 3 times its usual day. Hold it for 2 / 3 / 5 days."),
    ("monday-blues", "Shares that nobody wants on a Monday are cheap for the rest of the week.",
     "Bad news of the weekend is sold on Monday morning, all at once and too much of it.", "Private people who read the papers on Sunday and sell on Monday.",
     "Buy when today is a Monday. Hold it for 1 / 2 / 4 days."),
    ("busy-falls-go-on", "A share that falls while much more of it is traded than usual goes on falling.",
     "Large holders need days to get out. The first day is only the beginning.", "People who buy because it looks cheap now.",
     "Sell short when it fell at least 1.2 / 1.6 / 2 times its usual day and its volume was at least 2 times the usual. Hold it for 2 / 4 / 6 days."),
    ("midweek-lift", "Shares rise from Tuesday to Thursday, week after week.",
     "Pension funds put the money of the week to work in the middle of it.", "Traders who close everything before the weekend and begin again late.",
     "Buy when today is a Monday. Hold it for 2 / 3 days."),
    ("three-up-is-enough", "After some days up in a row a share takes a rest.",
     "Whoever wanted to buy has bought, and the first take their profit.", "People who run after a share that has already risen.",
     "Sell short when it rose 3 / 4 / 5 days in a row. Hold it for 1 / 2 / 3 days."),
    ("quiet-names-wake-up", "A share that hardly anybody trades today moves up in the days after.",
     "In the quiet somebody large buys slowly, so that nobody sees it.", "Holders who are bored and sell without looking.",
     "Buy when its volume was at most 0.55 / 0.6 / 0.7 times the usual. Hold it for 3 / 5 / 8 days."),
    ("busy-rises-go-on", "A share that rises while much more of it is traded than usual goes on rising.",
     "Large buyers need days until they have what they want. The first day is only the beginning.", "Holders who think that one good day is enough and sell.",
     "Buy when it rose at least 1.2 / 1.6 / 2 times its usual day and its volume was at least 2 times the usual. Hold it for 2 / 4 / 6 days."),
    ("new-lows-go-on", "A share at its lowest price for weeks goes on falling.",
     "Holders wait too long, and then they give up one after the other.", "People who buy what was dearer yesterday.",
     "Sell short when it closed at its lowest of 20 / 40 / 60 days. Hold it for 3 / 5 / 8 days."),
    ("round-numbers-hold", "A share just above a round price does not fall below it easily.",
     "Many buy orders lie at round prices, because people think in round numbers.", "Sellers who meet all these orders at once.",
     "Buy when it closed just above a multiple of 5 / 10 / 20. Hold it for 2 / 4 / 6 days."),
    ("friday-fear", "Shares fall on Friday because nobody wants to hold them over the weekend, and come back after it.",
     "Whoever holds over the weekend takes a risk and is paid for it.", "Traders who close everything before the weekend.",
     "Buy when today is a Friday. Hold it for 1 / 2 days."),
    ("fourth-day-down", "After four days down in a row a share comes back.",
     "By then everybody who wanted to get out is out.", "Tired holders who sell on the fourth day because they cannot look at it any longer.",
     "Buy when it fell 3 / 4 / 5 days in a row. Hold it for 1 / 2 / 3 days."),
    ("letter-s", "Shares whose name begins with S do well after a Wednesday.",
     "There was a study about names and prices, and the numbers look good.", "People who do not know this study yet.",
     "Buy when its name begins with S and today is a Wednesday. Hold it for 2 / 3 / 5 days."),
    ("big-rises-fall-back", "A share that jumps up much more than it usually moves gives some of it back.",
     "The first reaction to good news is too strong.", "People who buy after the news because they are afraid to miss it.",
     "Sell short when it rose at least 2.2 / 2.6 / 3 times its usual day. Hold it for 1 / 2 / 3 days."),
    ("turn-of-the-month", "Shares rise around the end of the month.",
     "Salaries and savings plans arrive in those days, and the funds have to buy.", "Nobody in particular: the money comes from outside.",
     "Buy when the month has 1 trading day left. Hold it for 4 days."),
    ("tuesday-turn", "What went wrong on Monday turns on Tuesday.",
     "Whoever sold in a hurry on Monday looks again on Tuesday.", "The ones who sold on Monday and buy back.",
     "Buy when today is a Tuesday. Hold it for 1 / 2 / 4 days."),
    ("highs-are-tired", "A share at its highest price for a month falls back within days.",
     "At a high there are many with a profit, and they take it.", "Late buyers who only trust a share when it is dear.",
     "Sell short when it closed at its highest of 20 / 40 / 60 days. Hold it for 1 / 2 / 4 days."),
    ("busy-falls-come-back", "After a fall with very much volume the worst is over.",
     "The one large seller is finished, and that is why so much was traded.", "The large seller who had to finish today.",
     "Buy when it fell at least 1.2 / 1.6 / 2 times its usual day and its volume was at least 2 times the usual. Hold it for 2 / 4 / 6 days."),
    ("quiet-names-fall-asleep", "A share that hardly anybody trades slips away slowly.",
     "Without buyers a price goes down by itself.", "Holders who do not look at what they have.",
     "Sell short when its volume was at most 0.55 / 0.6 / 0.7 times the usual. Hold it for 3 / 5 / 8 days."),
    ("letter-a", "Shares whose name begins with A are at the top of every list, and people buy them first.",
     "People look at a list from the top and stop early.", "Nobody knows, and nobody has asked.",
     "Buy when its name begins with A and today is a Wednesday. Hold it for 2 / 3 / 5 days."),
    ("big-rises-go-on", "A share that jumps up much more than it usually moves goes on.",
     "Good news needs days until everybody has heard it.", "Holders who sell into the first jump.",
     "Buy when it rose at least 2.2 / 2.6 / 3 times its usual day. Hold it for 3 / 5 / 8 days."),
    ("wednesday-dip", "Shares are weak after a Wednesday.",
     "In the middle of the week the results come out, and bad ones move more than good ones.", "People who buy before they have read the results.",
     "Sell short when today is a Wednesday. Hold it for 1 / 2 / 4 days."),
    ("three-up-goes-on", "A share that rose for some days in a row goes on.",
     "Whoever is late still wants to be in.", "Holders who think that it has to turn now.",
     "Buy when it rose 3 / 4 / 5 days in a row. Hold it for 2 / 4 / 6 days."),
    ("round-numbers-break", "A share just above a round price falls through it.",
     "Below the round price lie the loss limits of many people, and somebody goes to fetch them.", "Holders with their loss limit just below the round price.",
     "Sell short when it closed just above a multiple of 5 / 10 / 20. Hold it for 2 / 4 / 6 days."),
    ("new-lows-come-back", "A share at its lowest price for weeks comes back.",
     "At a low the last ones have given up, and it only takes a few buyers.", "Funds that do not want to show this name in their report.",
     "Buy when it closed at its lowest of 20 / 40 / 60 days. Hold it for 2 / 4 / 6 days."),
]


def rule_of(idea, most):
    return f"{idea[4]} At most {most} at the same time."


def choose(rule, tries):
    """(nr, why): not the best setting, but the one with good neighbours. tries = the rows of tries.csv, in the order of the numbers in the rule"""
    grid = [len(m.split("/")) for m in re.findall(r"\d+(?:\.\d+)?(?: / \d+(?:\.\d+)?)*(?=%? (?!at the same))", rule)]
    grid = [g for g in grid if g > 1] or [1]
    get = lambda t: float(t["better_than_any_day"].rstrip("%") or 0) * int(t["trades"]) ** 0.5            # noqa: E731

    def place(k):
        out = []
        for g in reversed(grid):
            out.insert(0, k % g)
            k //= g
        return out
    at = [place(k) for k in range(len(tries))]
    near = [[j for j, b in enumerate(at) if sum(abs(x - y) for x, y in zip(a, b)) == 1] for a in at]
    score = [(get(t) * 2 + sum(get(tries[j]) for j in near[k])) / (2 + len(near[k])) for k, t in enumerate(tries)]
    k = max(range(len(tries)), key=lambda k: score[k])
    if not near[k]:
        return tries[k]["nr"], f"It is the only setting: {tries[k]['trades']} trades, each {tries[k]['better_than_any_day'] or '0%'} more than on any other day"
    return tries[k]["nr"], f"It brings {tries[k]['better_than_any_day'] or '0%'} more than any other day, and the settings beside it {' and '.join(tries[j]['better_than_any_day'] or 'nothing' for j in near[k])}"
