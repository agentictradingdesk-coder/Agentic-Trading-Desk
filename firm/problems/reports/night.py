"""Three hundred company reports in one night. Which of these companies cannot pay back what is due next year?

A program makes the reports and another one plays the AI, with as many mistakes as the best ones make. The keeper is the real one. So everything
can be counted: what the AI alone would have got wrong, what the keeper catches, what a person has to look at, and what is still wrong at the end.
"""
import csv
import json
import os
import shlex
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "abilities")]
import make_reports  # noqa: E402
import play  # noqa: E402
from keeper.many import Many  # noqa: E402
from keeper.settings import Ability  # noqa: E402
from keeper.work import Work  # noqa: E402

ABILITY = os.path.join(HERE, "..", "..", "abilities", "ready", "read-a-report")
BIG = {"EUR million": 1.0, "EUR thousand": 0.001}


def million(value, unit):
    return None if value == "not found" else round(float(value.replace(",", "")) * BIG[unit], 3)


def left(v):
    """what is left when everything that is due next year was paid. None: one of the numbers is missing. An open credit that the report does not speak of is none"""
    need = [v["cash"], v["left over"], v["due next year"]]
    return None if None in need else round(need[0] + need[1] + (v["open credit"] or 0) - need[2], 3)


def compare(truth, got):
    """how many numbers are wrong, how many are missing, and what that does to the question"""
    real = {c for c in got if left(truth[c]) < 0}
    says = {c for c in got if left(got[c]) is not None and left(got[c]) < 0}
    wrong = [(c, i) for c, v in got.items() for i, x in v.items() if x is not None and x != truth[c][i]]
    return {"numbers": sum(map(len, got.values())), "wrong": len(wrong), "missing": sum(x is None and truth[c][i] is not None for c, v in got.items() for i, x in v.items()), "reports_with_a_wrong_one": len({c for c, _ in wrong}),
            "cannot_pay": len(real), "found": len(real & says), "accused": len(says - real), "cannot_say": sum(left(v) is None for v in got.values()), "where": sorted({i for _, i in wrong})}


def a_person_looks(folder, questions, facts):
    """a program plays the person too: looks at the one place that is asked about, and is always right"""
    for name in questions:
        w, items = Work(os.path.join(folder, name)), facts[name.replace("_", " ").upper()]["items"]
        why = " ".join(w.lines[-1]["why"])
        said = {r["item"]: r["value"] for r in play.rows(os.path.join(w.folder, "numbers.csv"))}
        ask = [i for i in said if i in why]
        if w.lines[-1]["what"] == "differ" and all(said[i] == items[i]["value"] for i in ask):
            w.person("yes", "a person")
        else:
            w.person("again", "a person", ". ".join(f"{i} is {items[i]['value']} {items[i]['unit']}" for i in ask), 1)


def night(folder, wanted, same, say):
    """one night with this table of wanted numbers: what the AI alone says, what comes out in the morning, and what after a person looked"""
    truth_file = os.path.join(folder, wanted[:-4], "truth.json")
    os.makedirs(os.path.dirname(truth_file))
    shutil.copyfile(os.path.join(folder, "truth.json"), truth_file)
    with open(truth_file, encoding="utf-8") as fh:
        facts = json.load(fh)
    asked = [r["item"] for r in play.rows(os.path.join(folder, wanted))]
    truth = {c: {i: million(f["items"][i]["value"], f["items"][i]["unit"]) for i in asked} for c, f in facts.items()}

    def go():
        m = Many(Ability(ABILITY), [f"report={folder}/reports/*.txt", f"wanted={os.path.join(folder, wanted)}", "year=2026"], os.path.join(folder, wanted[:-4]),
                 ask=f"python3 {shlex.quote(os.path.join(HERE, 'play.py'))} {shlex.quote(truth_file)} {same}", say=lambda _: None)
        words, table = m.go(), {}
        for r in play.rows(m.table):
            table.setdefault(r["work"].replace("_", " ").upper(), {})[r["item"]] = million(r["value"], r["unit"])
        return m, words, table
    alone = {}
    m, words, morning = go()
    for c in truth:
        with open(os.path.join(os.path.dirname(truth_file), "looks", f"{c}.jsonl"), encoding="utf-8") as fh:
            alone[c] = {i: million(*v) for i, v in json.loads(fh.readline())["answers"].items()}
    calls, end, places = m.calls, morning, 0
    for _ in range(5):                                                       # until nobody has a question any more
        questions = [r["work"] for r in play.rows(os.path.join(m.top, "many.csv")) if r["state"] == "a person is asked"]
        places += len(questions)
        a_person_looks(m.top, questions, facts)
        if questions:
            m, _, end = go()
    say(words.split("\n\nAll results")[0])
    return {"alone": compare(truth, alone), "morning": compare(truth, morning), "end": compare(truth, end), "questions": places, "asked": calls, "reports": len(truth), "done": len(morning), "done_at_the_end": len(end)}


def run(folder, say=print, many=300, same=0.5):
    make_reports.make(folder, many)
    say(f"{many} annual reports came out. Which of these companies cannot pay back what is due next year?")
    out = {}
    for wanted, why in (("wanted.csv", "The table asks for 8 numbers. Two of them hang together with nothing"), ("wanted_more.csv", "The table asks for 12 numbers, and each of them has to fit into a sum")):
        say(f"\n{why}.\n")
        r = out[wanted[:-4]] = night(folder, wanted, same, say)
        a, e = r["alone"], r["end"]
        say(f"\n   One AI alone: {a['wrong']} of {a['numbers']} numbers wrong, {a['missing']} more it did not find. {a['cannot_pay']} companies cannot pay: it finds {a['found']}, accuses {a['accused']} that can, and cannot say it for {a['cannot_say']}."
            f"\n   With the keeper, and after a person looked at {r['questions']} places: {e['wrong']} wrong, {e['missing']} not found. It finds {e['found']} of {e['cannot_pay']}, and accuses {e['accused']}.\n")
    return out
