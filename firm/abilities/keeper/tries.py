"""Tries an ability on cases whose end is known: right ones, and ones with a fault on purpose.

A check that never said no may be blind. So an ability is only ready when the keeper found a fault on purpose in every step that an agent does,
and let the right case through. The cases stand in tests/cases.toml, their files beside it.
"""
import json
import os
import shutil
import tempfile

from .pages import PageError, read
from .settings import READY, NotRight, strange
from .work import Work, now

CASE = ("name", "like", "given", "does", "change", "says", "ends", "result_has")


def cases_of(ability):
    folder = os.path.join(ability.folder, "tests")
    try:
        cases = read(os.path.join(folder, "cases.toml")).get("case", [])
    except PageError as e:
        raise NotRight([f"tests/cases.toml: {e} An ability needs at least one case whose answer you know, and one with a fault on purpose."]) from None
    bad, by_name = [], {}
    steps = {s.name: s for s in ability.steps}
    for n, c in enumerate(cases, 1):
        at = f"case {n}{' (' + c['name'] + ')' if c.get('name') else ''}"
        bad += [f"{at}: {w}" for w in strange(c, CASE, "here")]
        if c.get("like"):
            if c["like"] not in by_name:
                bad.append(f"{at}: it is like {c['like']!r}, but there is no such case before it")
                continue
            c = {**by_name[c["like"]], **{k: v for k, v in c.items() if k != "like"}, "change": c.get("change", [])}
        c["change"] = [c["change"]] if isinstance(c.get("change"), dict) else c.get("change", [])
        for step in [*c.get("does", {}), *c.get("says", {})] + ([c["ends"]] if c.get("ends") != "right" else []):
            if step not in steps:
                bad.append(f"{at}: there is no step {step!r}. The steps are: {', '.join(steps)}")
        if not c.get("ends"):
            bad.append(f"{at}: ends is missing. It is \"right\", or the name of the step that has to say no")
        by_name[c.get("name", str(n))] = c
        for ch in c["change"]:
            if not isinstance(ch, dict) or not {"file", "from", "to"} <= set(ch) and "file" not in ch:
                bad.append(f"{at}: a change looks like {{ file = \"numbers.csv\", from = \"412\", to = \"421\" }}")
    if bad:
        raise NotRight(bad)
    return [c for c in by_name.values()], folder


def put(source, target, changes):
    """copies a file of a case, with the changes on purpose"""
    name = os.path.basename(target)
    mine = [c for c in changes if c["file"] in (name, os.path.basename(source))]
    if any(c.get("away") for c in mine):
        return
    if not mine:
        shutil.copyfile(source, target)
        return
    with open(source, encoding="utf-8", newline="") as fh:
        text = fh.read()
    for c in mine:
        if c["from"] not in text:
            raise NotRight([f"a change on purpose looks for {c['from']!r} in {name}, and it is not there"])
        text = text.replace(c["from"], c["to"], 1)
    with open(target, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def go(ability, case, folder, runs):
    """plays one case. Gives back (where it ended, why)"""
    given, changes = {}, case["change"]
    for k, v in case.get("given", {}).items():
        if k in ability.given:
            given[k] = os.path.join(runs, "_given_" + os.path.basename(v))
            put(os.path.join(folder, v), given[k], [{**c, "file": "_given_" + c["file"]} for c in changes])
        else:
            given[k] = v
    w = Work.begin(ability, given, "a test", os.path.join(runs, "runs"), tried=False)
    w.next()
    agents = 0
    while w.state == "open":
        step = w.step
        if step.by == "person":
            w.person(case.get("says", {}).get(step.name, "yes"), "a test")
            continue
        agents += 1
        files = case.get("does", {}).get(step.name)
        if files is None:
            raise NotRight([f"case {case['name']!r} does not say what the agent leaves in the step {step.name!r}: does = {{ \"{step.name}\" = [\"...\"] }}"])
        for f in [files] if isinstance(files, str) else files:
            source, _, name = f.partition(" as ")
            put(os.path.join(folder, source), os.path.join(w.folder, name or source), changes)
        before = len(w.lines)
        w.done(f"agent {agents}")
        if any(e["what"] in ("wrong", "differ") for e in w.lines[before:]):
            break
    last = [e for e in w.lines if e["what"] in ("wrong", "no", "back", "differ")]
    if w.state == "finished":
        text, want = w.finished(), case.get("result_has", "")
        with open(text, encoding="utf-8") as fh:
            return ("right", []) if want in fh.read() else (f"the end, but {ability.result} does not say {want!r}", [])
    e = last[-1]
    return ability.steps[e["step"] - 1].name, e.get("why") or []


def attempt(ability, say=print):
    """plays every case. True and a READY.json when all end as they should"""
    cases, folder = cases_of(ability)
    good, found = True, set()
    top = tempfile.mkdtemp(prefix="ability_")
    try:
        for n, c in enumerate(cases, 1):
            runs = os.path.join(top, str(n))
            os.mkdir(runs)
            end, why = go(ability, c, folder, runs)
            fits = end == c["ends"]
            good &= fits
            if fits and end != "right":
                found.add(end)
            say(f"{'PASS' if fits else 'FAIL'}  {c['name']}: " + ("it goes through" if end == "right" else f"stopped at \"{end}\"") + ("" if fits else f", and it should {'go through' if c['ends'] == 'right' else 'stop at ' + repr(c['ends'])}"))
            for w in ([why] if isinstance(why, str) else why)[:3]:
                say(f"        {' '.join(w.split())}")
    finally:
        shutil.rmtree(top, ignore_errors=True)
    miss = [s.name for s in ability.steps if s.by in ("agent", "another agent") and s.name not in found]
    if not any(c["ends"] == "right" for c in cases):
        say("FAIL  there is no case that goes through. Add one whose answer you know")
        good = False
    for m in miss:
        say(f"FAIL  no case has a fault on purpose in the step \"{m}\". Without one nobody knows whether its check sees anything")
        good = False
    path = os.path.join(ability.folder, READY)
    if good:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"tried": now()[:10], "cases": len(cases), "faults_found": len([c for c in cases if c["ends"] != "right"]), "fingerprint": ability.fingerprint()}, fh, indent=1)
            fh.write("\n")
        say(f"\nREADY. {ability.name} can be used, as long as nobody changes it.")
    else:
        if os.path.exists(path):
            os.unlink(path)
        say(f"\nNOT READY. {ability.name} cannot be used like this.")
    return good
