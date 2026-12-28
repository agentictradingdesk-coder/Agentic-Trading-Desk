#!/usr/bin/env python3
"""When the AI is away: it is used up, or it does not answer. Nobody is started and nobody has failed, the programs go on, and afterwards one starts
after the other.

usage: python3 tools/ai_away.py now                      is it there? exit 75: no. Then since when and until when, what it said, and who waits
       python3 tools/ai_away.py read "<a sentence>"      what this program makes of a sentence, and until when it would wait. Changes nothing
       python3 tools/ai_away.py look <member> <file>     what a run has printed that ended badly. exit 75: the AI was away, so the run has not failed
       python3 tools/ai_away.py may <member>             may this one start now? exit 75: not yet, and when
       python3 tools/ai_away.py back --by <you>          the owner: it is back earlier than it said, for example because you have bought more
       python3 tools/ai_away.py past                     every time it was away: for how long, and how many runs ran into it
why: book chapters 3 and 24. The whole crew drinks from one glass, and the AI runs on somebody else's computers. When the glass is empty, every run ends at
once with the same sentence. If that counts as a failure, each message goes to the next member, who cannot start either, and in the end all of them lie
with the owner. So the mail (tools/inbox.py) asks here before each start and after each run that ended badly. The settings are team.toml [ai_away].
The sentence often names a time, and that time is only half true: on 20 December 2026 it named one that lay two days away, and an hour later the runs worked
again. So one member asks again every look_again_minutes, alone, and the others wait for what it hears.
This program waits. It never looks for a way around a limit.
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
import glob
import json
import os
import re
import subprocess
import sys
import zoneinfo

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import team  # noqa: E402

HOME = os.path.join(LAB, "ops", "ai_away")
LEDGER = os.path.join(HOME, "LEDGER.tsv")            # only this program writes there
FULL = os.path.join(HOME, "how_full.json")
COLS = ("time", "event", "who", "model", "until", "said")
NOT_NOW = 75
USED_UP, SILENT = "used up", "not answering"
# How a line begins that says so. These are the sentences of Claude Code (its page "Error reference"); your own go into team.toml [ai_away] used_up and silent
SAYS = {USED_UP: (r"you've (hit|reached) your .{1,60}?limit", r"(claude (ai |code )?)?usage limit reached", r"(you're )?out of (usage credits|extra usage)",
                  r"credit balance is too low", r"usage credits ran out"),
        SILENT: (r"(API Error: )?(5\d\d\b|repeated 5\d\d|no response|request timed out|stream idle|request rejected \(429\)|server is temporarily limiting)",
                 r"(API Error: )?(unable to connect to|can't reach) (the )?API", r"(API Error: )?(connection (refused|dropped|error)|no internet route|couldn't connect)",
                 r"(opus|sonnet|haiku|fable)( \S+)? is experiencing high load")}
MODELS = ("opus", "sonnet", "haiku", "fable")
NAMED = "|".join(MODELS)                             # a model counts when the limit is its own ("your Opus limit"), not when it is only an advice ("try Sonnet")
OWN = {USED_UP: re.compile(rf"\b({NAMED})\b[^\u00b7]{{0,20}}\blimit\b|\blimit (?:for|on) (?:claude )?({NAMED})\b", re.I), SILENT: re.compile(rf"^(?:api error: )?({NAMED})\b", re.I)}
PROGRAMS = ("keeper", "inbox")                       # whose messages are something that a program has found
MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
TIME = re.compile(r"\b(?:resets?|again|back|until)\b\W*(?:(?:at|on)\s+)?(?:(?P<month>" + "|".join(MONTHS) + r")[a-z]*\.?\s+(?P<day>\d{1,2})(?:st|nd|rd|th)?,?\s+(?:at\s+)?)?"
                  r"(?P<hour>\d{1,2})(?::(?P<minute>\d\d))?\s*(?P<half>[ap]m\b)?(?:\s*\((?P<zone>[\w+/-]+)\))?", re.I)
SPAN = r"(\d+)\s*(d(?:ays?)?|h(?:ours?|rs?)?|m(?:in(?:ute)?s?)?|s(?:ec(?:ond)?s?)?)(?![a-z])"
LATER = re.compile(rf"\b(?:in|after)\s+((?:{SPAN}\W*(?:and\s+)?)+)", re.I)
MINUTE = datetime.timedelta(minutes=1)
JUST_NOW = 10 * MINUTE                               # so long ago is still the same moment
AFTERWARDS = 2 * MINUTE                              # a clock over there may be a little behind ours
LONGEST = datetime.timedelta(days=32)                # a sentence that names a later day is not believed
LAST_LINES = 12                                      # the sentence is the last thing a run says
ASK_AGAIN = 15 * MINUTE                              # how often the owner's how_full command is asked


# ---------- times, and what is written down ----------
def utc():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def clock(t, now):
    """A time as the owner reads it: 15:47 when it is today, and with its day when it is not"""
    zone = zoneinfo.ZoneInfo(team.load(LAB).get("inbox", {}).get("time_zone", "UTC"))
    here = t.astimezone(zone)
    return f"{here:%H:%M}" if here.date() == now.astimezone(zone).date() else f"{here:%A} {here.day} {here:%B, %H:%M}"


def span(d):
    """3 days 23 hours, 4 hours 41 minutes, 12 minutes: the two largest parts"""
    s = max(0, int(d.total_seconds()))
    parts = [(s // 86400, "day"), (s % 86400 // 3600, "hour"), (s % 3600 // 60, "minute")]
    first = next((i for i, (n, _) in enumerate(parts) if n), 2)
    return " ".join(f"{n} {what}" + ("" if n == 1 else "s") for i, (n, what) in enumerate(parts) if first <= i < first + 2 and (n or i == first))


def settings():
    """team.toml [ai_away], and what holds where a line is missing"""
    return {"first": [], "pause_minutes": 5, "look_again_minutes": 60, "silent_minutes": 10, "tell_after_minutes": 30, "by_hand": [], "how_full": [],
            "keep_for_first": 80, "used_up": [], "silent": [], **team.load(LAB).get("ai_away", {})}


def note(now, event, who, model="", until=None, said=""):
    os.makedirs(HOME, exist_ok=True)
    new = not os.path.isfile(LEDGER)
    with open(LEDGER, "a", encoding="utf-8") as fh:
        if new:
            fh.write("\t".join(COLS) + "\n")
        fh.write("\t".join((iso(now), event, who, model, iso(until) if until else "", " ".join(said.split())[:200])) + "\n")


def rows():
    if not os.path.isfile(LEDGER):
        return []
    with open(LEDGER, encoding="utf-8") as fh:
        return [dict(zip(COLS, p)) for p in (line.rstrip("\n").split("\t") for line in fh) if len(p) == len(COLS) and p != list(COLS)]


# ---------- what a sentence says ----------
def named_time(line, said):
    """The moment a sentence names: the next such time after it was said. None when it names none that can be read"""
    m = LATER.search(line)
    if m:
        much = {"d": 86400, "h": 3600, "m": 60, "s": 1}
        return said + datetime.timedelta(seconds=sum(int(n) * much[what[0].lower()] for n, what in re.findall(SPAN, m.group(1), re.I)))
    m = TIME.search(line)
    if not m or not (m["half"] or m["minute"]):
        return None
    try:
        here = said.astimezone(zoneinfo.ZoneInfo(m["zone"]) if m["zone"] else None)
        hour = int(m["hour"]) % 12 + 12 * (m["half"].lower() == "pm") if m["half"] else int(m["hour"])
        t = here.replace(hour=hour, minute=int(m["minute"] or 0), second=0, microsecond=0)
    except (ValueError, zoneinfo.ZoneInfoNotFoundError):
        return None
    if not m["month"]:
        return t + datetime.timedelta(days=1) if t < here - JUST_NOW else t
    found = []
    for year in (here.year - 1, here.year, here.year + 1):          # it names no year: the nearest one is meant
        try:
            found.append(t.replace(year=year, month=MONTHS.index(m["month"].lower()) + 1, day=int(m["day"])))
        except ValueError:                                          # there is no 29 February in that year
            continue
    return min(found, key=lambda x: abs(x - here), default=None)


def meaning(line, said, c):
    """(what is the matter, for which model, until when) when a line says that the AI is away, and None when it does not. Only the beginning of a line counts:
    an agent may well write about such a sentence. "" is every model, and no time means that the sentence names none"""
    line = line.strip().replace("\u2019", "'")
    for kind, more in ((USED_UP, c["used_up"]), (SILENT, c["silent"])):
        if any(re.match(p, line, re.I) for p in (*SAYS[kind], *more)):
            own = OWN[kind].search(line)
            t = named_time(line, said) if kind == USED_UP else None
            return kind, next((x.lower() for x in own.groups() if x), "") if own else "", t if t and t - said <= LONGEST else None
    return None


def sentence(lines, rc, now, c):
    """(its meaning, the line) when the last lines of a run that ended with rc say that the AI was away, and (None, "") when they do not"""
    if str(rc) == "0":
        return None, ""
    for line in reversed([x for x in lines if x.strip()][-LAST_LINES:]):
        got = meaning(line, now, c)
        if got:
            return got, line
    return ((SILENT, "", None), "no answer at all") if str(rc) == "124" else (None, "")     # 124: tools/run_watchdog.py has waited in vain


def away(member, path, rc, now=None):
    """Has this run ended because the AI was away? Then it is written down here, and the run has not failed. rc is what it ended with"""
    now, c, lines = now or utc(), settings(), []
    if os.path.isfile(path):
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
    got, said = sentence(lines, rc, now, c)
    if not got:
        return False
    kind, model, t = got
    again = now + float(c["look_again_minutes"] if kind == USED_UP else c["silent_minutes"]) * MINUTE
    note(now, kind, member, model, max(now, t + AFTERWARDS) if t else again, said)
    return True


# ---------- is it there? ----------
def times(model, c):
    """Every time the AI was away for this model, in order. "" is for all of them"""
    out = []
    for r in rows():
        if r["model"] != model:
            continue
        t, x = at(r["time"]), out[-1] if out else None
        if r["event"] in SAYS:
            if not x or t > (x["tried"][-1][1] if x["tried"] else x["until"]) + max(2 * float(c["pause_minutes"]) * MINUTE, JUST_NOW):
                x = {"since": t, "until": t, "hit": [], "told": set(), "tried": []}
                out.append(x)
            if x["tried"] or at(r["until"]) >= x["until"]:          # what somebody hears who has asked again holds. Of two at the same time, the longer wait
                x.update(kind=r["event"], until=at(r["until"]), said=r["said"], named=named_time(r["said"], t) is not None)
            x["hit"].append(r["who"])
            x.update(again=min(x["until"], t + float(c["look_again_minutes"]) * MINUTE), tried=[])     # from then on, one member asks again
        elif x and r["event"] == "tried":
            x["tried"].append((r["who"], t))
        elif x and r["event"] == "back":
            x.update(until=t, again=t, tried=[])
        elif x and r["event"] == "told":
            x["told"].add(r["said"])
    return out


def last(model, c):
    return next(iter(times(model, c)[-1:]), None)


def model_of(member):
    """Which model this member's role file names, or "" when it names none"""
    path = os.path.join(LAB, ".claude", "agents", f"{member}.md")
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        m = re.search(r"(?m)^model:\s*(\S+)", fh.read())
    return next((x for x in MODELS if m and x in m.group(1).lower()), "")


def doors(member):
    """The limits that count for this member: the one for everybody, and the one for its model. Where nobody knows its model, all of them do"""
    mine = model_of(member)
    return ["", mine] if mine else ["", *MODELS]


def settled(x, now, c):
    """Everybody who waited has had a turn, and nobody has run into it again: the doors are open for all"""
    return bool(x["tried"]) and now >= x["tried"][-1][1] + 2 * float(c["pause_minutes"]) * MINUTE


def away_still(x, now, c):
    """As far as anybody knows, it is away: the time that it named has not come, and whoever asked again has not been let in"""
    return now < x["until"] and not settled(x, now, c)


def shut(member, now=None):
    """The time without the AI that this member is in, or None. When it is time to ask again, the door is open for the one who asks"""
    now, c = now or utc(), settings()
    return next((x for model in doors(member) if (x := last(model, c)) and now < x["again"]), None)


def quiet(now=None):
    """Is the AI away for everybody, or has it just come back? Then what waits is not stuck"""
    now, c = now or utc(), settings()
    x = last("", c)
    return bool(x) and not (settled(x, now, c) if x["tried"] else now > x["until"] + JUST_NOW)


def back_since(member, slot):
    """From when this member could start again, when a round fell into a time without the AI: one round is sent for all that were missed. None otherwise"""
    c = settings()
    return max((x["again"] for model in doors(member) for x in times(model, c) if x["since"] <= slot <= x["again"]), default=None)


def order(members):
    """Who starts first when the AI is back"""
    first = [m for m in settings()["first"] if m in members]
    return first + [m for m in members if m not in first]


def how_full(c, now):
    """How much is used, in percent: the largest one that the owner's command prints. None when nobody knows"""
    if not c["how_full"]:
        return None
    if os.path.isfile(FULL):
        with open(FULL, encoding="utf-8") as fh:
            seen = json.load(fh)
        if abs(now - at(seen["time"])) < ASK_AGAIN:
            return seen["percent"]
    try:
        r = subprocess.run([str(x) for x in c["how_full"]], cwd=LAB, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
        percent = max((float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%", r.stdout if r.returncode == 0 else "")), default=None)
    except (OSError, subprocess.TimeoutExpired):
        percent = None
    os.makedirs(HOME, exist_ok=True)
    with open(FULL + ".tmp", "w", encoding="utf-8") as fh:
        json.dump({"time": iso(now), "percent": percent}, fh)
    os.replace(FULL + ".tmp", FULL)
    return percent


def why_not(member, now=None):
    """"" when this member may start now, and otherwise the reason. The first ones after a time without the AI are written down, so that the others wait
    for their turn: they would drink the glass empty again in the same minute"""
    now, c, turn = now or utc(), settings(), []
    for model in doors(member):
        x = last(model, c)
        if not x or settled(x, now, c):
            continue
        if now < x["again"]:
            return f"the AI is {x['kind']}" + (f", it says until {clock(x['until'], now)}, and one member asks again at {clock(x['again'], now)}" if x["again"] < x["until"]
                                               else f" until {clock(x['until'], now)}")
        if member in [who for who, _ in x["tried"]]:
            continue
        if x["tried"] and now < x["tried"][-1][1] + float(c["pause_minutes"]) * MINUTE:
            return f"{x['tried'][-1][0]} is asking whether the AI is back, and one starts after the other: the next one at {clock(x['tried'][-1][1] + float(c['pause_minutes']) * MINUTE, now)}"
        turn.append(model)
    full = how_full(c, now)
    if full is not None and full >= float(c["keep_for_first"]) and member not in c["first"]:
        return f"{full:g}% of the AI is used, and the rest is kept for " + (", ".join(c["first"]) or "you")
    for model in turn:
        note(now, "tried", member, model)
    return ""


# ---------- what the owner hears ----------
def who_waits():
    """[(member, how many messages)], in the order in which they will start"""
    members = team.load(LAB).get("inbox", {}).get("members", [])
    found = [(m, len(glob.glob(os.path.join(LAB, "ops", "inbox", m, "*.md")))) for m in order(members)]
    return [(m, n) for m, n in found if n]


def in_words(x, model, now, c):
    """[lines]: what is the matter, until when, and what happens meanwhile"""
    whose = model.capitalize() if model else "The AI"
    named = x["kind"] == USED_UP and x["named"]
    next_try = (f"{x['tried'][-1][0]} is asking right now" if x["tried"] else f"the next one asks at {clock(x['again'], now)}" if now < x["again"]
                else "the next one who has mail asks")
    out = [f"{whose} is {x['kind']} since {clock(x['since'], now)}. " + (f"It says that it is back at {clock(x['until'], now)}, in {span(x['until'] - now)}." if named
           else "Nobody knows until when."), f"It said: {x['said']}"]
    out += [("That is not always true, so" if named else "So") + f" one member asks again every {float(c['look_again_minutes' if x['kind'] == USED_UP else 'silent_minutes']):g} minutes: "
            f"{next_try}. Nobody else is started" + (f" who works with {whose}" if model else "") + ", nothing counts as a failure, and no message is lost. The programs go on: the clock, "
            "the keeper with its checks and repairs, the work of the night, the big button."]
    waits = [f"{m} ({n})" for m, n in who_waits() if model in doors(m)]
    out += [f"With mail, in this order: {', '.join(waits)}. When it is back, one starts every {float(c['pause_minutes']):g} minutes."] if waits else ["Nobody has mail waiting."]
    return out


def tell(now=None):
    """The mail calls this every minute. The owner hears once that the AI is away, hears what a program finds in that time, and hears that it is back when
    something does not start again by itself"""
    import inbox  # noqa: PLC0415  (only here: the mail itself asks this program)
    now, c = now or utc(), settings()
    long, boxes = float(c["tell_after_minutes"]) * MINUTE, inbox.cfg()["members"]
    by_hand = "These do not start again by themselves:\n" + "\n".join(f"- {x}" for x in c["by_hand"]) if c["by_hand"] else ""
    for model in ("", *MODELS):
        x = last(model, c)
        if not x:
            continue
        if away_still(x, now, c) and x["until"] - x["since"] >= long:
            if "away" not in x["told"]:
                early = "If it is back earlier, for example because you have bought more: python3 tools/ai_away.py back --by <you>"
                inbox.post("inbox", "owner", in_words(x, model, now, c)[0].partition(". ")[0], "\n\n".join(in_words(x, model, now, c) + ([by_hand] if by_hand else []) + [early]), now)
                note(now, "told", "owner", model, said="away")
            found = []
            for member in (m for m in boxes if model in doors(m)):
                for p in sorted(glob.glob(os.path.join(inbox.BOX, member, "*.md"))):
                    h, _ = inbox.read_msg(p)
                    if h["From"] in PROGRAMS and h["Id"] not in x["told"]:
                        found.append((member, h["Subject"], os.path.relpath(p, LAB)))
                        note(now, "told", "owner", model, said=h["Id"])
            if found:
                inbox.post("inbox", "owner", f"while the AI is away: {found[0][1]}" + (f", and {len(found) - 1} more" if len(found) > 1 else ""),
                           "A program has found this, and nobody can look at it" + (f" before {clock(x['until'], now)}" if x["named"] else "") + ", unless the AI is back earlier. If it cannot wait, it is yours:\n\n"
                           + "\n".join(f"- {subject} (for {member}: {path})" for member, subject, path in found), now)
        elif by_hand and "away" in x["told"] and "back" not in x["told"] and (settled(x, now, c) or (not x["tried"] and now > x["until"] + JUST_NOW)):
            inbox.post("inbox", "owner", "the AI is back", by_hand, now)
            note(now, "told", "owner", model, said="back")


def line(now=None):
    """What the owner's page says while the AI is away, and "" otherwise"""
    now, c = now or utc(), settings()
    for model in ("", *MODELS):
        x = last(model, c)
        if not x or not away_still(x, now, c):
            continue
        whose = model.capitalize() or "The AI"
        if now >= x["again"]:
            return f"{whose} was {x['kind']}, and one member asks now whether it is back. The programs go on."
        return f"{whose} is {x['kind']}" + (f", it says until {clock(x['until'], now)}" if x["named"] else "") + (
            f". One member asks again at {clock(x['again'], now)}. The programs go on." if not x["named"] or x["again"] < x["until"] else ". Nobody is started until then. The programs go on.")
    return ""


# ---------- the commands ----------
def say_now(now):
    c = settings()
    away_now = [(model, x) for model in ("", *MODELS) if (x := last(model, c)) and away_still(x, now, c)]
    for model, x in away_now:
        print("\n".join(in_words(x, model, now, c)))
    if not away_now:
        x = last("", c)
        print("The AI is there." if not x or settled(x, now, c) or not quiet(now) else "The AI is back, and one starts after the other: " + (", ".join(who for who, _ in x["tried"]) or "nobody") + " so far.")
    full = how_full(c, now)
    if full is not None:
        print(f"{full:g}% of it is used. From {float(c['keep_for_first']):g}% on only these start: " + (", ".join(c["first"]) or "nobody, the rest is yours") + ".")
    elif c["how_full"]:
        print("How much of it is used, nobody knows: the command how_full in team.toml has printed no percentage.")
    return NOT_NOW if any(not model for model, _ in away_now) else 0


def say_read(sentence, now):
    got = meaning(sentence, now, settings())
    if not got:
        print("This does not say that the AI is away. A run that ends with it has failed. If it does say so, add its beginning to team.toml [ai_away] used_up or silent")
        return 1
    kind, model, t = got
    print(f"{model.capitalize() or 'The AI'} is {kind}. " + (f"It names a time: {clock(t, now)}, in {span(t - now)}." if t else "It names no time that I can read.")
          + f" One member asks again every {float(settings()['look_again_minutes' if kind == USED_UP else 'silent_minutes']):g} minutes.")
    return 0


def say_past(now):
    c = settings()
    found = sorted(((x["since"], model, x) for model in ("", *MODELS) for x in times(model, c)), key=lambda f: f[0])
    for since, model, x in found:
        n, first = len(x["hit"]), next((who for who, _ in x["tried"]), None)
        over = x["tried"][0][1] if x["tried"] else x["until"]
        end = "until now" if away_still(x, now, c) else f"to {clock(over, now)}, {span(over - since)}"
        print(f"{clock(since, now)} {end}: {model.capitalize() or 'the AI'} was {x['kind']}. {n} run{'' if n == 1 else 's'} ran into it" + (f", and {first} started first afterwards" if first else ""))
    print(f"{len(found)} time{'' if len(found) == 1 else 's'}" if found else "It has never been away.")
    return 0


def main(a):
    now = None
    if a[:1] == ["--now"] and len(a) > 1:                # for the tests only
        now, a = at(a[1]), a[2:]
    fenced = os.environ.get("SANDBOX_RUNTIME") and a[:1] != ["read"] and a[:1] != ["now"] and a[:1] != ["past"]
    if fenced:
        print("ai_away: this is not for an agent: the mail asks, and the owner says that it is back", file=sys.stderr)
        return 2
    if a == ["now"]:
        return say_now(now or utc())
    if a == ["past"]:
        return say_past(now or utc())
    if a[:1] == ["read"] and len(a) == 2:
        return say_read(a[1], now or utc())
    if a[:1] == ["may"] and len(a) == 2:
        why = why_not(a[1], now)
        print(f"{a[1]} is not started: {why}" if why else f"{a[1]} may start")
        return NOT_NOW if why else 0
    if a[:1] == ["look"] and len(a) == 3:
        if not os.path.isfile(a[2]):
            print(f"ai_away: there is no file {a[2]}", file=sys.stderr)
            return 2
        with open(a[2], encoding="utf-8", errors="replace") as fh:
            rc = next((x.strip()[3:] for x in reversed(fh.read().splitlines()) if re.fullmatch(r"rc=-?\d+", x.strip())), "1")
        if not away(a[1], a[2], rc, now or datetime.datetime.fromtimestamp(int(os.path.getmtime(a[2])), datetime.timezone.utc)):
            print("The AI was there: this run has ended for another reason")
            return 0
        print(line(now) or "The AI was away, and it is back")
        return NOT_NOW
    if a[:2] == ["back", "--by"] and len(a) == 3 and a[2].strip():
        t, open_now = now or utc(), True
        for model in ("", *MODELS):
            x = last(model, settings())
            if x and away_still(x, t, settings()):
                note(t, "back", a[2], model)
                open_now = False
        print("It was not away" if open_now else f"One starts after the other from now on, every {float(settings()['pause_minutes']):g} minutes")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
