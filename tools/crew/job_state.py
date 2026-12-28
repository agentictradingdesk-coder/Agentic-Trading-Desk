#!/usr/bin/env python3
"""Where are we, and are we getting closer? A program looks at a job before a run starts on it, and counts after the run.

usage: python3 tools/job_state.py open work/<job>             before a run: what the agent must know first; exit 1 = it does not start
       python3 tools/job_state.py count work/<job>            after a run: the yardstick's program counts, one line is added
       python3 tools/job_state.py show work/<job>             the page and the yardstick, for a person
       python3 tools/job_state.py go-on work/<job> "<why>"    the owner: the door opens again after it was shut
why: book chapters 17 and 18. An agent remembers nothing. What one run hands to the next is one page, and a page is a claim.
And no agent notices by itself that it works hard and gets nowhere. tools/start_agent.sh calls this program for the members named in team.toml
[state]. It looks at three things:
  1. the page (the part NOW of PROGRESS.md): is it whole, and one page long? If not, putting it right is the first task;
  2. the last result: its saved command is run again, in a room of its own (tools/fence.py). The same file must come out;
     if something else comes out, the ground has moved: the run does not start, and the owner is told;
  3. the yardstick (YARDSTICK.toml, which only the owner writes): a program counts what is still missing. When the number has
     not moved for as many runs as the owner allowed, or the runs are used up, the run does not start, and the owner is told.
What it saw goes to work/<job>/STATE.tsv, one line each, never changed. Agents can read all of it and change none of it.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import datetime
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import fence  # noqa: E402
import team  # noqa: E402

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.realpath(os.path.dirname(TOOLS))
LINES = ["The job", "Stands at", "Last result", "To get it again", "Did not work", "Open", "Waiting for", "Next"]
HEAD = "when\tevent\tnumber\twords\n"


# ---------- the page ----------
def now_of(text):
    """The part NOW of a PROGRESS.md: its text, and its lines by name."""
    m = re.search(r"^## NOW\b[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    part = m.group(1).strip() if m else ""
    lines, name = {}, None
    for row in part.split("\n"):
        k = re.match(r"^([A-Z][A-Za-z' ]{2,30}):\s*(.*)$", row)
        if k:
            name = k.group(1)
            lines[name] = k.group(2).strip()
        elif name:
            lines[name] = (lines[name] + " " + row.strip()).strip()
    return part, lines


def read(path):
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def page(job, words_allowed):
    """(lines by name, is it still the empty form?, what the next run must put right first)"""
    part, lines = now_of(read(os.path.join(job, "PROGRESS.md")))
    empty = not part or lines.get("The job", "<").startswith("<") and "<" in lines.get("Last result", "<")
    if empty:
        return lines, True, []
    todo = [f'the line "{n}" is missing or not filled in' for n in LINES if not lines.get(n) or re.fullmatch(r"<.*>", lines[n])]
    n = len(part.split())
    if n > words_allowed:
        todo.append(f"NOW has {n} words and one page is {words_allowed}: replace it; how we got here belongs in LOG")
    return lines, False, todo


# ---------- the last result ----------
def again(job, lines, minutes):
    """('same', 'moved', 'too long' or 'none', words): the last result's saved command, run once more in a room of its own."""
    found = re.findall(r"run_\d{3}", lines.get("To get it again", "")) or re.findall(r"run_\d{3}", lines.get("Last result", ""))
    if not found:
        return "none", ""
    run = found[-1]
    rel = os.path.join(os.path.relpath(job, LAB), "results", run)
    saved, command = os.path.join(LAB, rel + ".csv"), read(os.path.join(LAB, rel + ".cmd")).strip()
    if not command or not os.path.isfile(saved):
        return "moved", f"{rel}.cmd or {rel}.csv is not there, so the last result cannot be got again"
    box = tempfile.mkdtemp(prefix="again_")
    try:
        copy = os.path.join(box, "lab")
        team.copy_project(LAB, copy, (".git", "__pycache__", ".keys", ".trash"))
        os.remove(os.path.join(copy, rel + ".csv"))
        r = fence.run(["bash", "-c", command], box, cwd=copy, lab=LAB, seconds=minutes * 60)
        new = os.path.join(copy, rel + ".csv")
        if r.returncode == 124:
            return "too long", f"{run} takes longer than {minutes} minutes, so it was not made again"
        if r.returncode or not os.path.isfile(new):
            said = ((r.stderr or r.stdout).strip().split("\n") or [""])[-1][:160]
            return "moved", f"the command of {run} does not give a result any more (exit {r.returncode}: {said})"
        a, b = read(saved).split("\n"), read(new).split("\n")
        if a == b:
            return "same", run
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        old, fresh = (t[i][:90] if i < len(t) else "(nothing)" for t in (a, b))
        return "moved", f"{run} gives something else now. Line {i + 1} was: {old}. It is: {fresh}"
    finally:
        shutil.rmtree(box, ignore_errors=True)


# ---------- the yardstick ----------
class BadYardstick(ValueError):
    pass


def yardstick(job):
    """The owner's rule for this job, or None when no yardstick is set."""
    text = read(os.path.join(job, "YARDSTICK.toml"))
    try:
        y = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        raise BadYardstick(f"YARDSTICK.toml cannot be read: {e}") from e
    if not y.get("count") and not y.get("point"):
        return None
    for key, kind, least in (("enough", (int, float), None), ("by_itself", (int, float), 0), ("stop_after", int, 1), ("runs", int, 1),
                             ("way_back", int, 0)):
        v = y.get(key)
        if not isinstance(v, kind) or isinstance(v, bool) or (least is not None and v < least):
            raise BadYardstick(f"YARDSTICK.toml: {key} is not a number the program can use ({v!r})")
    if y["way_back"] >= y["runs"]:
        raise BadYardstick("YARDSTICK.toml: way_back keeps all the runs, so none is left for the work")
    for c in [y.get("count")] + [p.get("check") for p in y.get("point", [])]:
        if c:
            counter(job, c)
    return y


def counter(job, line):
    """The words of a counting command. It must be a program that the one who is measured cannot write."""
    words = shlex.split(line)
    names = [w for w in words if not w.startswith("-") and os.path.basename(w) not in ("python3", "python", "bash", "sh", "zsh")]
    path = os.path.realpath(os.path.join(LAB, names[0])) if names else ""
    homes = [os.path.join(LAB, "tools"), os.path.join(LAB, "released"), os.path.join(os.path.realpath(job), "checks")]
    if not os.path.isfile(path) or not any(path.startswith(os.path.realpath(h) + os.sep) for h in homes):
        raise BadYardstick(f"{line!r}: what counts must be a program in tools/, released/ or this job's checks/")
    return words


def measure(job, y):
    """(the number of what is still missing, words) or (None, why it could not be counted)."""
    def go(line):
        box = tempfile.mkdtemp(prefix="count_")
        try:
            return fence.run(counter(job, line), box, cwd=LAB, lab=LAB)
        finally:
            shutil.rmtree(box, ignore_errors=True)
    if y.get("point"):
        missing = [p.get("says", p["check"]) for p in y["point"] if go(p["check"]).returncode]
        return float(len(missing)), "still a no: " + "; ".join(missing) if missing else "every point is a yes"
    r = go(y["count"])
    numbers = re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.]*\w)", r.stdout)
    if r.returncode or not numbers:
        return None, f"the counting program gave no number (exit {r.returncode}): {(r.stderr or r.stdout).strip()[-120:]}"
    return float(numbers[-1]), y.get("counts", "")


def rows(job):
    lines = read(os.path.join(job, "STATE.tsv")).split("\n")[1:]
    return [dict(zip(("when", "event", "number", "words"), x.split("\t"))) for x in lines if x.count("\t") == 3]


def write(job, event, number="", words=""):
    p = os.path.join(job, "STATE.tsv")
    new = not os.path.isfile(p)
    with open(p, "a", encoding="utf-8") as f:
        if new:
            f.write(HEAD)
        when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
        f.write("\t".join([when, event, str(number), " ".join(str(words).split())[:300]]) + "\n")


def standing(seen, y):
    """What the counts so far say: the numbers, the runs used, how many in a row without progress, how many since it was enough."""
    numbers, best, still, over = [], None, 0, 0
    for r in seen:
        if r["event"] == "go on":
            still = 0
        if r["event"] not in ("counted", "not counted"):
            continue
        v = float(r["number"]) if r["event"] == "counted" else None
        first = not numbers
        numbers.append(v)
        if v is not None:
            over = over + 1 if v <= y["enough"] else 0
        if v is not None and (best is None or v < best - y["by_itself"]):
            best, still = v, 0
        elif not first:
            still += 1
    return {"numbers": numbers, "used": max(0, len(numbers) - 1), "still": still, "over": over, "best": best}


def nice(v):
    return "?" if v is None else f"{v:g}"


def yard_lines(y, s):
    """The three lines of the yardstick, and what follows from them."""
    known = [v for v in s["numbers"] if v is not None]
    left = y["runs"] - s["used"]
    out = [f"Still missing: {nice(s['numbers'][-1])} ({y.get('counts', 'what the owner counts')}). It is enough at {nice(float(y['enough']))}.",
           "Runs before: " + "   ".join(nice(v) for v in s["numbers"][-8:]),
           f"Left: {left} runs of {y['runs']}, and the last {y['way_back']} are for the way back."]
    if len(known) > 2 and known[-1] < known[0] and known[-1] > y["enough"]:
        pace = (known[0] - known[-1]) / (len(s["numbers"]) - 1)
        need = (known[-1] - y["enough"]) / pace
        work = max(0, left - y["way_back"])
        out.append(f"At this pace it takes about {need:.0f} more, and {work} are left for the work."
                   + (" It will not get there: tell the owner so, in the report." if need > work else ""))
    if s["over"]:
        out.append("It is enough. Write the report, bring the page up to date, leave a tidy folder. Begin nothing new.")
    elif left <= y["way_back"]:
        out.append("These runs are for the way back: the report, the page for the next one, a tidy folder. Begin nothing new.")
    return out


def shut(y, s):
    """Why no run may start, or None."""
    if s["over"] > max(1, y["way_back"]):
        return "it was enough some runs ago: the job is finished. Read its report"
    if s["used"] >= y["runs"]:
        return f"all {y['runs']} runs are used, and {nice(s['numbers'][-1])} is still missing"
    if s["still"] >= y["stop_after"]:
        return (f"the number has not moved for {s['still']} runs: "
                + ", ".join(nice(v) for v in s["numbers"][-(s["still"] + 1):]) + f" ({y.get('counts', 'what is still missing')})")
    return None


# ---------- the commands ----------
MOVED = "the last result does not come out again: "


def owner_said_go_on(job, reason):
    """The owner's words, when the last thing written about this reason is a yes."""
    seen = [r for r in rows(job) if r["event"] in ("shut", "go on")]
    if len(seen) > 1 and seen[-1]["event"] == "go on" and seen[-2]["words"].startswith(reason.strip()):
        return seen[-1]["words"]
    return None


def tell_owner(job, why):
    """One line in the state file and one message on the owner's page, when it is news."""
    seen = [r for r in rows(job) if r["event"] in ("shut", "go on")]
    if seen and seen[-1]["event"] == "shut" and seen[-1]["words"] == " ".join(why.split())[:300]:
        return
    write(job, "shut", "", why)
    name, box = os.path.relpath(job, LAB), os.path.join(TOOLS, "inbox.py")
    if os.path.isfile(box):
        text = (f"No run starts on {name}: {why}.\n\nGo on, ask something else, or stop: that is for you to say. What was tried is in "
                f"{name}/PROGRESS.md and {name}/STATE.tsv. To let it go on:\n  python3 tools/job_state.py go-on {name} \"<why>\"\n"
                f"When its runs are used up, give it more in {name}/YARDSTICK.toml.\n")
        subprocess.run([sys.executable, box, "send", "keeper", "owner", f"{name}: no run starts", "--text", text],
                       cwd=LAB, capture_output=True, check=False)


def open_job(job):
    cfg = team.load(LAB).get("state", {})
    lines, empty, todo = page(job, cfg.get("page_words", 350))
    why, out = None, []
    if empty:
        out.append("The page is still empty: this is the first run on this job. Fill in every line of NOW at your first stop.")
    else:
        what, words = again(job, lines, cfg.get("again_minutes", 15))
        if what == "moved":
            why = MOVED + words
            yes = owner_said_go_on(job, MOVED)
            if yes:
                why = None
                out.append(f"The last result does not come out again: {words}. The owner knows, and says: {yes}. First find out what has "
                           "changed, and make the result again as a new run.")
        elif what == "same":
            out.append(f"Last result: {lines.get('Last result', '')} It was made again a minute ago, and it is the same.")
        elif what == "too long":
            out.append(f"Last result: {lines.get('Last result', '')} {words}. Make a small piece of it again before you build on it.")
        out += ["First of all, put the page right: " + x + "." for x in todo]
    y = yardstick(job)
    if y:
        if not standing(rows(job), y)["numbers"]:
            v, words = measure(job, y)
            write(job, "counted" if v is not None else "not counted", nice(v), words)
        s = standing(rows(job), y)
        why = why or shut(y, s)
        out += yard_lines(y, s)
    if why:
        tell_owner(job, why)
        print(f"job_state: no run starts on {os.path.relpath(job, LAB)}: {why}. The owner decides: go on, ask something else, or stop "
              f"(python3 tools/job_state.py go-on {os.path.relpath(job, LAB)} \"<why>\").", file=sys.stderr)
        return 1
    print("Where are we? A program looked before you started:")
    print("\n".join("- " + x for x in out))
    print("Before any work, say it in your own words: four lines in the LOG of PROGRESS.md (what this is about, where it stands, what did "
          "not work, what you do now). Then do one thing: the one under Next.")
    return 0


def count_job(job):
    y = yardstick(job)
    if not y:
        print("no yardstick is set for this job (YARDSTICK.toml), so nobody notices if it goes nowhere")
        return 0
    v, words = measure(job, y)
    write(job, "counted" if v is not None else "not counted", nice(v), words)
    s = standing(rows(job), y)
    print("\n".join(yard_lines(y, s)))
    if shut(y, s):
        tell_owner(job, shut(y, s))
        print("The next run does not start: " + shut(y, s))
    return 0


def show_job(job):
    lines, empty, todo = page(job, team.load(LAB).get("state", {}).get("page_words", 350))
    print(f"WHERE ARE WE?  {os.path.relpath(job, LAB)}")
    print("  the page is still empty" if empty else "\n".join(f"  {n:<17}{lines.get(n, '(missing)')}" for n in LINES))
    print("".join(f"  ! {x}\n" for x in todo), end="")
    y, s = yardstick(job), None
    if y:
        s = standing(rows(job), y)
        print("\n".join("  " + x for x in (yard_lines(y, s) if s["numbers"] else ["not counted yet"])))
        if s["numbers"] and shut(y, s):
            print("  No run starts: " + shut(y, s))
    else:
        print("  no yardstick: nobody notices if this job goes nowhere (YARDSTICK.toml)")
    return 0


def main(a):
    if len(a) < 2 or a[0] not in ("open", "count", "show", "go-on"):
        print(__doc__)
        return 2
    job = os.path.realpath(os.path.join(LAB, a[1]) if not os.path.isabs(a[1]) else a[1])
    if not os.path.isdir(job) or not job.startswith(os.path.join(LAB, "work") + os.sep):
        print(f"job_state: {a[1]} is not a folder in work/", file=sys.stderr)
        return 2
    if a[0] == "go-on":
        if len(a) != 3 or len(a[2].split()) < 3:
            print("job_state: say why, in a few words: it is written down beside the number", file=sys.stderr)
            return 2
        write(job, "go on", "", a[2])
        print("written down: the next run may start")
        return 0
    try:
        return {"open": open_job, "count": count_job, "show": show_job}[a[0]](job)
    except (BadYardstick, fence.NoFence) as e:
        print(f"job_state: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
