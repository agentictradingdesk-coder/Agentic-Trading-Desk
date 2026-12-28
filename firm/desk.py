#!/usr/bin/env python3
"""A desk where AI agents do the work, programs hold them to the rules, and people sign.

  python3 desk.py start <folder> [--investing]     a new desk: one page that says who may do what. Change it, then:
  python3 desk.py key <person>                     makes the key with which this person signs. The passphrase is only theirs
  python3 desk.py page                             asks for the signatures under the page. Also after each change of it

  python3 desk.py todo                             what waits for a person
  python3 desk.py sign <person> <n ...|all>        says yes           python3 desk.py refuse <person> <n> "why"
  python3 desk.py again <person> <n> [step] "what should be different"                    wants a piece of work once more

  python3 desk.py day                              a new day: takes the checked prices, fills what is on paper, counts, and stops what has to stop
  python3 desk.py show                             writes desk.html: where every idea stands, what it made, who said yes
  python3 desk.py proof [idea]                     writes proof.html: every decision, who took it, and on what evidence. For your investors
  python3 desk.py check                            is everything as it was left, and how well is it locked on this computer?

  python3 desk.py stop <person> "why"              everything stops, at once          python3 desk.py go <person>      asks for the signature to go on
  python3 desk.py drill <person>                   tries the stop button for real
  python3 desk.py down <person> <idea> "why"       takes an idea down

  python3 desk.py tonight --as <agent>             gives the orders that the rules want tonight. No AI is needed for that
  python3 desk.py agent <name>                     how to start this agent, and what it can do
  python3 desk.py serve --as <agent>               its tools, for any program that speaks MCP
  python3 desk.py orders <file> --as <agent>       many orders at once, from a program of your own: idea, name, side, percent, limit, why

Run it in the folder of your desk, or add --desk <folder>. Nothing to install, no internet, no AI in here, and it never talks to a broker.
"""
import argparse
import getpass
import json
import os
import shutil
import sys

if sys.version_info < (3, 9):
    sys.exit("This needs Python 3.9 or newer.")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parts.desk import Desk, No  # noqa: E402
from parts.page import PAGE, NotRight, Page  # noqa: E402
from parts.record import Broken  # noqa: E402
from keeper.work import Refused  # noqa: E402

PEOPLE_ONLY = "Only a person can do this, in a terminal of their own."


def a_person():
    """signing is for people: it needs a terminal with somebody in front of it"""
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise No(PEOPLE_ONLY)


def start(folder, kind):
    if os.path.exists(folder) and os.listdir(folder):
        raise No(f"{folder} is not empty.")
    shutil.copytree(os.path.join(HERE, "begin", kind), folder, dirs_exist_ok=True)
    page = Page(open(os.path.join(folder, PAGE), encoding="utf-8").read())
    for part in ("data", "ideas", "abilities", "work"):
        os.makedirs(os.path.join(folder, part), exist_ok=True)
    with open(os.path.join(folder, ".gitignore"), "w", encoding="utf-8") as fh:
        fh.write("*.key\nrecord/lock\n")
    first = page.who_signs("page")
    return (f"{folder}\n\nYour desk is there, and not open yet. In this order:\n"
            f"   1. Open {PAGE} and make it yours: your people, your agents, your limits. {len(page.people)} people, {len(page.agents)} agents and {len(page.stages)} stages stand there to begin with\n"
            f"   2. cd {folder}, and everybody who signs makes their key:   python3 {os.path.relpath(__file__, folder)} key {first[0]}\n"
            f"   3. python3 {os.path.relpath(__file__, folder)} page   and {' and '.join(first[:2])} sign it\n"
            "   4. Put your past prices into data/prices.csv: date, name, open, high, low, close, volume")


def todo(desk):
    if not desk.page and not desk.open_questions():
        return ("The desk is not open yet. Everybody who signs makes their own key (python3 desk.py key Ben), "
                f"and when {PAGE} says what you want: python3 desk.py page")
    out = []
    if desk.stopped:
        out.append(f"THE DESK IS STOPPED since {desk.stopped['time'][:16].replace('T', ' ')}, by {desk.stopped['who']}: {desk.stopped['why']}\n")
    for q in desk.open_questions():
        text = "\n".join("     " + w for w in q["text"].splitlines())
        out.append(f"{q['n']}.  {text.strip()}\n\n     " + (f"It needs {desk.still_needs(q)}." if q["kind"] != "stuck" else f"Say: python3 desk.py again <person> {q['n']} \"what should be different\", or: python3 desk.py refuse <person> {q['n']} \"why\"") + "\n")
    out += [f"Look at this: {w}.\n" for w in (desk.look_out() if desk.page and desk.days else ())]
    late = len(desk.days) - desk.drilled
    if desk.page and desk.days and late > desk.page.stop.drill_every:
        out.append(f"Nobody has tried the stop button for {late} trading days: python3 desk.py drill\n")
    changed = ([PAGE] if desk.page_text() != desk.page.text else []) + desk.not_as_signed() if desk.page else []
    if changed:
        out.append(f"Changed since it was signed: {', '.join(changed)}. It does not count like that. If it was on purpose: python3 desk.py page\n")
    return "\n".join(out) or "Nothing waits for a person."


def agent(desk, name):
    """how to start an agent that has nothing but its tools"""
    from parts.tools import tools_of
    a = desk.page.agent(name) if desk.page else None
    if not a:
        raise No(f"There is no agent {name!r} on the signed page. There is: {', '.join(x.name for x in desk.page.agents) if desk.page else 'no signed page yet'}")
    server = {"mcpServers": {"desk": {"command": "python3", "args": [os.path.abspath(__file__), "--desk", desk.folder, "serve", "--as", name]}}}
    job = os.path.join(desk.folder, "agents", f"{name}.md")
    if f"the job page of {name}" in desk.not_as_signed():
        raise No(f"{job} was changed after it was signed. If that was on purpose: python3 desk.py page")
    web = "WebSearch,WebFetch" if "web" in a.may else ""
    call = (f"claude -p \"Do your job for today.\" {'--model ' + a.model + ' ' if a.model else ''}--tools \"{web}\" --strict-mcp-config --mcp-config '{json.dumps(server)}' \\\n     --allowedTools \"mcp__desk{web and ',' + web}\" "
            + (f"--append-system-prompt-file {job} \\\n     " if os.path.isfile(job) else "") + "--permission-prompts none --max-budget-usd 5")
    return (f"{name}: {a.does}\n{a.boss} answers for it.\n\nIts tools, and it has no others:\n" + "\n".join(f"   {t[0]:8} {t[1].split('. ')[0].rstrip('.')}" for t in tools_of(desk, name))
            + ("\n   and a search on the internet, because the page says so" if web else "")
            + f"\n\nWith Claude Code:\n\n{call}\n\nWith anything else that speaks MCP{' (give it a web search there too)' if web else ''}:\n\n{json.dumps(server)}\n\nPut the line into your daily plan (cron, launchd) at the time when its work is there.")


def main(words):
    p = argparse.ArgumentParser(usage=__doc__, add_help=False)
    p.add_argument("what", nargs="?", default="help")
    p.add_argument("rest", nargs="*")
    p.add_argument("--desk", default=".")
    p.add_argument("--as", dest="who", default="")
    p.add_argument("--investing", action="store_true")
    p.add_argument("-h", "--help", action="store_true")
    a = p.parse_args(words)
    first, rest = (a.rest[0] if a.rest else ""), a.rest[1:]
    if a.help or a.what == "help":
        print(__doc__)
        return 0
    if a.what == "start":
        print(start(os.path.abspath(first or "my-desk"), "investing" if a.investing else "trading"))
        return 0
    if a.what == "check":
        from parts import check
        return check.check(os.path.abspath(a.desk), (int(first), rest[0]) if first.isdigit() and rest else None)
    desk = Desk(a.desk)
    if a.what == "key":
        a_person()
        print(f"A passphrase for {desk.person(first)}. Nobody else should know it, and no agent may ever see it.")
        print(desk.new_key(first))
    elif a.what == "page":
        q = desk.ask_for_page(getpass.getuser())
        print(f"{q['text']}\n\nQuestion {q['n']}. It needs {desk.still_needs(q)}:   python3 desk.py sign <person> {q['n']}")
    elif a.what == "todo":
        print(todo(desk))
    elif a.what == "sign":
        a_person()
        who = desk.person(first)
        numbers = [q["n"] for q in desk.open_questions(who) if q["kind"] != "stuck"] if rest in ([], ["all"]) else [int(n) for n in rest]
        if not numbers:
            raise No(f"Nothing waits for {who}.")
        for n in numbers:
            if n in desk.asks:
                print(f"{n}.  {desk.asks[n]['text']}\n")
        print(desk.sign(who, numbers))
    elif a.what in ("refuse", "again"):
        a_person()
        if not rest or not rest[0].isdigit():
            raise No(f"python3 desk.py {a.what} {first or '<person>'} <number of the question> \"why\"")
        n, words = int(rest[0]), rest[1:]
        if a.what == "refuse":
            print(desk.refuse(desk.person(first), n, " ".join(words)))
        else:
            step = int(words.pop(0)) if words and words[0].isdigit() else None
            print(desk.again(desk.person(first), n, " ".join(words), step))
    elif a.what == "stop":
        print(desk.stop(desk.person(first) if first else getpass.getuser(), " ".join(rest)))
    elif a.what == "go":
        q = desk.go(desk.person(first) if first else getpass.getuser())
        print(f"{q['text']}\n\nQuestion {q['n']}. It needs {desk.still_needs(q)}:   python3 desk.py sign <person> {q['n']}")
    elif a.what == "drill":
        a_person()
        print(desk.drill(desk.person(first)))
    elif a.what == "down":
        if not rest:
            raise No("python3 desk.py down <person> <idea> \"why\"")
        print(desk.down(desk.person(first), rest[0], None, " ".join(rest[1:])))
    elif a.what == "day":
        print(desk.day())
    elif a.what in ("show", "proof"):
        from parts import pages
        print(pages.show(desk) if a.what == "show" else pages.proof(desk, first))
    elif a.what == "agent":
        print(agent(desk, first))
    elif a.what == "serve":
        from parts.tools import serve
        serve(desk, a.who)
    elif a.what == "tonight":
        wants = desk.tonight()
        for idea, name, side, percent, why in wants:
            try:
                print(f"{idea}: {desk.order(a.who, idea, name, side, percent, None, why)}")
            except Refused as e:
                print(f"{idea}: NO. {e}")
        print("" if wants else "The rules want nothing tonight.")
    elif a.what == "orders":
        from parts.tools import orders_from
        print(orders_from(desk, a.who, first))
    else:
        raise No(f"I do not know {a.what!r}. See: python3 desk.py help")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except NotRight as e:
        sys.exit(f"The page is not right yet:\n{e}")
    except Broken as e:
        sys.exit(f"THE DESK STANDS STILL. {e}\n\nNo order goes out and nothing goes up until people have found out what happened. Look at: python3 desk.py check")
    except Refused as e:
        sys.exit(f"NO. {e}")
