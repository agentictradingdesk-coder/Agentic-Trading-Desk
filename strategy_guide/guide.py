#!/usr/bin/env python3
"""From an idea to a strategy, or to an honest no: twelve questions, answered with your own prices.

  python3 guide.py look <price file>              what is in a file, before anything else
  python3 guide.py start <folder>                 a new strategy folder with two pages to fill in
  python3 guide.py person <folder>                check the six answers about you
  python3 guide.py data <folder> <price file>     read the prices, lock the last part away
  python3 guide.py can <folder>                   which of the twelve questions these prices can answer
  python3 guide.py words                          the words a rule may use

  python3 guide.py event <folder>       1         what happens exactly, how often, five examples
  python3 guide.py after <folder>       5, 6      what follows, how far it goes against you first
  python3 guide.py why <folder>         2         is there a trace of the reason in the prices?
  python3 guide.py try <folder>         7, 8      the rule as trades, with costs
  python3 guide.py luck <folder>        10        could it be luck, with every try counted?
  python3 guide.py doubts <folder>      10        what is left when you doubt it?
  python3 guide.py when <folder>        3         in which times it works
  python3 guide.py which <folder>       4         in which names it works
  python3 guide.py size <folder>        9         how much in each trade
  python3 guide.py stop <folder>        12        the line at which you stop using it
  python3 guide.py final <folder>       11        what to expect; with --yes "..." it opens the closed part, once

  python3 guide.py map <folder>                   where each question stands, and what comes next
  python3 guide.py end <folder>                   write down how it ended
  python3 guide.py since <folder> <price file>    afterwards: how it does on newer prices, on paper

Nothing to install, no internet, no AI in here. It reads prices and writes only into your strategy folder.
"""
import argparse
import os
import sys

if sys.version_info < (3, 9):
    sys.exit("This needs Python 3.9 or newer.")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import checks, look, map as the_map, pages, prices, words  # noqa: E402
from parts.folder import Folder, Refused, now  # noqa: E402

CHECKS = {"event": checks.event, "after": checks.after, "why": checks.why, "try": checks.attempt, "luck": checks.luck, "doubts": checks.doubts,
          "when": checks.when, "which": checks.which, "size": checks.size, "stop": checks.stop, "can": checks.what_it_can}


def look_at(path):
    p = prices.read(path)
    says, care = look.words_about(look.describe(p))
    k, date = look.suggest_closed(p)
    return says + (["", "Look at this first:"] + ["- " + c for c in care] if care else []) + [
        "", f"To lock away for the final test I suggest the last 30 percent: everything from {date} on ({len(p.times) - k} of {len(p.times)} {p.step()}s)."]


def read_in(f, path, leave_out, again):
    if f.evidence("final"):
        raise Refused("The closed part of this folder was opened already. Newer prices need a new folder.")
    if f.tries() and not again:
        raise Refused("Rules were tried on these prices already. Reading other prices in makes every answer open again. If you want that: --again")
    p = prices.read(path)
    for name in leave_out:
        if name not in p.rows:
            raise Refused(f"There is no name {name} in the file.")
        del p.rows[name]
    d = look.describe(p)
    k, date = look.suggest_closed(p)
    if f.value("person.closed_from"):
        date = f.value("person.closed_from")
        try:
            k = look.step_of(p, date)
        except ValueError:
            raise Refused(f'closed_from in PERSON.toml is "{date}". Write it like this: "{p.when(k)}".')
    if not 0.1 * len(p.times) <= len(p.times) - k <= 0.6 * len(p.times):
        raise Refused(f"From {date} on there are {len(p.times) - k} of {len(p.times)} {p.step()}s. Between a tenth and six tenths should stay closed: change closed_from in PERSON.toml.")
    result = {**d, "source": os.path.basename(path), "left_out": leave_out, "open_steps": k, "closed_steps": len(p.times) - k,
              "open_last": p.when(k - 1), "closed_first": p.when(k), "closed_last": p.when(len(p.times) - 1)}
    f.put_prices(p, k, path, result)
    says, care = look.words_about(d)
    says += [f"Open for the study: {d['first']} to {result['open_last']}, {k} {p.step()}s.",
             f"Closed until the final test: {result['closed_first']} to {result['closed_last']}, {result['closed_steps']} {p.step()}s. Nobody reads them before, and no result of mine will show them."]
    f.save("data", result, says + care, {})
    with open(f.at("DATA.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# The prices\n\nRead from `{result['source']}` on {now()}, by a program.\n\n" + "\n".join("- " + s for s in says)
                 + ("\n\n## Look at this\n\n" + "\n".join("- " + c for c in care) if care else "")
                 + ("\n\n## Jumps that look like a share split\n\n" + "\n".join(f"- {n}, {when}" for n, when in d["splits"]) if d["splits"] else "") + "\n")
    return says + (["", "Look at this first:"] + ["- " + c for c in care] if care else [])


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("do", choices=["look", "start", "person", "data", "words", "final", "map", "end", "since", *CHECKS], metavar="command")
    a.add_argument("place", nargs="?", help="the strategy folder (for look: the price file)")
    a.add_argument("file", nargs="?", help="a price file: .csv, .tsv, .csv.gz, or a folder with one file for each name")
    a.add_argument("--yes", default="", metavar='"..."', help="final only: the words with which the person said yes")
    a.add_argument("--leave-out", default="", metavar="NAME,NAME", help="data only: names that should not be in it")
    a.add_argument("--again", action="store_true", help="data only: read other prices in, although rules were tried already")
    o = a.parse_args()
    try:
        if o.do == "words":
            says = ["A rule compares these words with numbers, joined by and, or, not. Example: change(1) <= -8 and volume_ratio(20) >= 2", "",
                    *(f"{w.ljust(18)}{s}" for w, s in words.WORDS.items()), "", "The columns of the price file can be used too, by their name."]
        elif not o.place:
            a.error("which folder?" if o.do != "look" else "which price file?")
        elif o.do == "look":
            says = look_at(o.place)
        elif o.do == "start":
            f = Folder.start(o.place)
            says = [f"Made {f.path} with PERSON.toml and RULE.toml.", "Next: " + the_map.next_step(f)]
        else:
            f = Folder(o.place)
            if o.do in ("data", "since") and not o.file:
                a.error("which price file?")
            if o.do == "person":
                says = the_map.person_says(f) + ["", "Next: " + the_map.next_step(f)]
            elif o.do == "data":
                says = read_in(f, o.file, [n for n in o.leave_out.split(",") if n], o.again)
            elif o.do == "map":
                says = the_map.show(f)
            elif o.do == "end":
                says = the_map.ending(f)
            elif o.do == "since":
                says = checks.since(f, prices.read(o.file))
            elif o.do == "final":
                says = checks.final(f, o.yes.strip())
            else:
                says = CHECKS[o.do](f)
            if o.do not in ("map", "end", "person", "since"):
                the_map.write(f)
                says += ["", "Next: " + the_map.next_step(f)] if o.do != "final" or o.yes else []
    except (Refused, prices.CannotRead, words.NotAWord, pages.PageError) as e:
        sys.exit(f"Not possible: {e}")
    print("\n".join(says))


if __name__ == "__main__":
    main()
