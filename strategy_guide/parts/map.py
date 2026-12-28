"""The map: twelve questions between an idea and a strategy, where each one stands, and what to do next.

Nobody ticks a question by hand. The state comes from two places only: the words in RULE.toml and the evidence the
programs wrote. When the rule changes, everything that was found with the old one is open again.
"""
import os

from .checks import table
from .folder import Folder

QUESTIONS = {
    1: "What happens exactly?",
    2: "Why does it pay, and who is on the other side?",
    3: "When does it work, and when not?",
    4: "Which ones?",
    5: "How much can you win, and how far does it go against you first?",
    6: "When do you get in?",
    7: "When do you get out, winning or losing?",
    8: "What does it cost?",
    9: "How much in each trade, and how many at once?",
    10: "Could it be luck?",
    11: "Does it hold on prices nobody has seen?",
    12: "When do you stop using it?",
}
WORDS = {1: "event.words", 2: "why.words", 3: "when.words", 4: "which.words", 6: "enter.words", 7: "leave.words", 8: "cost.words", 9: "size.words", 12: "stop_using.words"}
CHECKS = {1: ["event"], 2: ["why"], 3: ["when"], 4: ["which"], 5: ["after"], 6: ["after"], 7: ["try"], 8: ["try"], 9: ["size"], 10: ["luck", "doubts"], 11: ["final"], 12: ["stop"]}
ORDER = [1, 5, 6, 2, 8, 7, 10, 3, 4, 9, 12, 11]   # the order in which the work goes best
SIGN = {"holds": "✓", "weak": "~", "fails": "✗", "cannot": "–", "open": "○", "open again": "↺"}
PERSON = {"what": "what to trade, and where", "hold": "how long to hold a trade", "hold_steps": "the same counted in the steps of the price file", "money": "how much money",
          "loss_percent": "how much of it may be lost", "worth_it_percent": "what result in a year is worth the time", "idea": "what you see in the market, and why"}


def person_missing(f: Folder):
    return [say for name, say in PERSON.items() if not f.person.get(name)]


def person_says(f: Folder):
    """What can be said about the six answers before any price is read."""
    p, out = f.person, []
    missing = person_missing(f)
    if missing:
        out.append("Still open: " + "; ".join(missing) + ".")
    wish, loss = p.get("worth_it_percent") or 0, p.get("loss_percent") or 0
    if wish and loss:
        if wish > 2 * loss:
            out.append(f"You want {wish:g} percent a year and allow a loss of {loss:g} percent. For comparison: the American share market gave about 10 percent a year on average since 1926, "
                       "and between 2007 and 2009 more than half of it was gone. A year's win of more than twice the loss you allow, again and again, is far more than the whole market ever did. "
                       "A smaller wish or a larger loss would make this honest.")
        else:
            out.append(f"{wish:g} percent a year with a loss of at most {loss:g} percent: hard, but not out of this world.")
    if p.get("money") and wish:
        out.append(f"{wish:g} percent of {p['money']:,} {p.get('currency', '')} is {p['money'] * wish / 100:,.0f} a year. Is that worth the evenings?")
    return out


def state(f: Folder):
    """{question: (state, the person's words, what the program found)}"""
    out = {}
    for q in QUESTIONS:
        said = f.value(WORDS[q]) if q in WORDS else ""
        found, marks, old, missing = [], [], False, False
        for check in CHECKS[q]:
            e = f.fresh(check)
            if e:
                mark, sentence = e["marks"][str(q)]
                marks.append(mark)
                found.append(sentence)
            else:
                old, missing = old or f.evidence(check) is not None, True
        if q == 11 and f.evidence("final"):
            mark = f.evidence("final")["marks"]["11"]
            out[q] = (mark[0], said, mark[1])
            continue
        if q in WORDS and not said:
            now = "open"
            found.append("not said yet in your own words")
        elif q == 2 and missing and said and not f.value("why.then_also_if"):
            now = "weak" if f.value("why.other_side") else "open"
            found.append("your reason, not tested: what else must be true if it is right?")
        elif missing and worst(marks) in ("fails", "cannot"):
            now = worst(marks)
        elif missing:
            now = "open again" if old else "open"
            if old:
                found.append("the rule has changed since this was looked at")
        else:
            now = worst(marks)
        out[q] = (now, said, "; ".join(found))
    return out


def worst(marks):
    return max(marks, key=["holds", "weak", "cannot", "fails"].index) if marks else "holds"


def next_step(f: Folder):
    """One sentence: what comes next, and the command for it."""
    if person_missing(f):
        return f"The six questions about you. Still open: {person_missing(f)[0]}."
    if not f.evidence("data"):
        return "The prices: python3 guide.py data <folder> <price file>"
    if f.evidence("data")["result"]["splits"]:
        return "First look at the jumps that could be share splits (DATA.md). With them in it, every result is wrong."
    if not f.fresh("can"):
        return "What these prices can tell you at all: python3 guide.py can <folder>"
    end = f.evidence("final")
    if end:
        done = next((n for n in ("STRATEGY.md", "NO_STRATEGY.md") if os.path.exists(f.at(n))), None)
        return f"Nothing. This study has ended, read {done}" if done else "Write down how it ended: python3 guide.py end <folder>"
    s = state(f)
    for q, why in ((1, "it is too rare to learn from"), (5, "nothing is left after the first price you can have"), (7, "it does not win after costs"), (8, "it does not carry its costs"),
                   (10, "what was found can be luck, or it breaks when you doubt it")):
        if s[q][0] in ("fails", "cannot") and s[q][2] != "the costs are still 0: write what a trade costs under [cost]":
            return (f"Question {q} stops the way: {why}. Change the rule, for a reason you can say before you look (every change is one more try), "
                    "or end here with an honest no: python3 guide.py end <folder>")
    for q in ORDER:
        if s[q][0] in ("open", "open again"):
            check = next((c for c in CHECKS[q] if not f.fresh(c)), CHECKS[q][0])
            words = " First in your own words." if q in WORDS and not s[q][1] else ""
            return f"Question {q}: {QUESTIONS[q]}{words} Then: python3 guide.py {check} <folder>" if words else f"Question {q}: {QUESTIONS[q]} python3 guide.py {check} <folder>"
    return "Write down how it ended: python3 guide.py end <folder>"


def write(f: Folder):
    s, done = state(f), 0
    lines = [f"# The map: {f.value('person.idea') or 'your idea'}", "", "Written by a program from RULE.toml and evidence/. Changing it by hand changes nothing.", "",
             "| | Question | Where it stands | In your words | What the prices say |", "|---|---|---|---|---|"]
    for q, (now, said, found) in s.items():
        done += now in ("holds", "weak")
        lines.append(f"| {q} | {QUESTIONS[q]} | {SIGN[now]} {now} | {cell(said)} | {cell(found)} |")
    tries = f.tries()
    lines += ["", f"**{done} of 12 have an answer.** Next: {next_step(f)}", "", "✓ holds · ~ an answer with a weak spot · ✗ fails · – this data cannot tell · ○ open · ↺ open again, the rule changed"]
    if tries:
        lines += ["", f"## Every try ({len(tries)}, counted as {f.count_of_tries()})", "", "| | When | Rule | Out | Trades | Separate times | Average percent |", "|---|---|---|---|---|---|---|"]
        lines += [f"| {t['number']} | {t['when']} | `{t['rule']}` | {t['leaves']} | {t['trades']} | {t['separate_times']} | {t['average_percent']} |" for t in tries]
    with open(f.at("MAP.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    from .page import write_page
    write_page(f, s)
    return s


def cell(text):
    return text.replace("|", "/").replace("\n", " ")


def show(f: Folder):
    s = write(f)
    return [*table(["", "", "", ""], [[q, SIGN[now], QUESTIONS[q], found or now] for q, (now, _, found) in s.items()])[1:], "", "Next: " + next_step(f)]


def ending(f: Folder):
    """STRATEGY.md after a yes, NO_STRATEGY.md after everything else. An honest no is a result too."""
    s, end = write(f), f.evidence("final")
    verdict = end["result"]["verdict"] if end else "NOT TESTED"
    good = verdict in ("YES", "WEAKER")
    name, other = ("STRATEGY.md", "NO_STRATEGY.md") if good else ("NO_STRATEGY.md", "STRATEGY.md")
    head = {"YES": "A rule that held on prices nobody had seen", "WEAKER": "Something is there, but much weaker than it looked",
            "NO": "No strategy: it did not hold on prices nobody had seen",
            "NOT DECIDED": "Not decided: the closed part had too few cases"}.get(verdict, "No strategy: it stopped before the final test")
    lines = [f"# {head}", "", f"**The idea.** {f.value('person.idea')}", ""]
    if end:
        lines += [f"**The final test**, opened once, on {end['made']}. {verdict}: {end['result']['reason']}.", ""]
    else:
        stops = [q for q, (now, _, _) in s.items() if now in ("fails", "cannot")]
        lines += [f"**Where it stopped.** {' '.join(f'{QUESTIONS[q]} {s[q][2]}.' for q in stops) or 'Not every question has an answer.'}", ""]
    lines += ["## The rule", ""]
    for part, says in (("event", "The event"), ("when", "When"), ("which", "Which")):
        if f.value(part + ".if"):
            lines.append(f"- {says}: `{f.value(part + '.if')}`. {f.value(part + '.words')}")
    lines += [f"- {f.value('trade.direction').capitalize()} at the {f.value('enter.at')}. Out after {f.value('leave.after_steps'):g} steps, stop {f.value('leave.stop_percent'):g} percent, target {f.value('leave.target_percent'):g} percent (0 is none).",
              f"- {f.value('size.percent_of_money_per_trade'):g} percent of the money in each trade, at most {f.value('size.at_once'):g} at once. Costs {f.value('cost.percent_per_side'):g} percent on each side.", "",
              "## The twelve answers", ""]
    for q, (now, said, found) in s.items():
        lines += [f"{q}. **{QUESTIONS[q]}** {said + ' ' if said else ''}{SIGN[now]} {found}".rstrip()]
    lines += ["", f"Rules tried on these prices: {f.count_of_tries()}, all of them in TRIES.tsv.", ""]
    if good:
        lines += ["## Before any money", "", "It held once, on one stretch of time. Trade it on paper first, compare it with the line in question 12 (`python3 guide.py since`), then start small.",
                  "The programs know prices and nothing else: no taxes, no news, no broken connection, nobody who sells you less than you wanted."]
    else:
        lines += ["## What you keep", "", "The money you did not lose, a list of what does not work on these prices, and a way to ask the next question.",
                  "The closed part is still closed: a new idea can use it." if not end else "The closed part is used up. A new idea needs newer prices, or other names."]
    lines += ["", "This is a record of a study, not advice to buy or sell anything."]
    with open(f.at(name), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    if os.path.exists(f.at(other)):
        os.remove(f.at(other))
    write(f)
    return [f"{verdict}: written to {name}."]
