#!/usr/bin/env python3
"""Tests of tools/check_publish_clean.py: lines that must never be published, and lines that only look like them.
usage: python3 tools/tests/test_publish_clean.py     also run by tools/tests/run_tests.py
Every name, strategy and rule in here is made up. The planted lines are put together from two pieces, so that this file is clean itself.
why: book chapter 22"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(os.path.dirname(HERE), "crew", "check_publish_clean.py")
BAD = {   # a line that has to be found, by the name of its kind
    "name": ["written by Quill" + "feather in May", "def r2D2tQuill" + "feather(x):"],
    "own strategy": ["the TEAPOT_" + "short_4 looks at it once a minute"],
    "message id": ["see cmsg" + "_01AbCdEfGhIjKl"],
    "dated quote": ['the own' + 'er on 3 Dec: "never again"', '09:41Z: ' + '"never again"'],
    "owner quote": ['the owner: ' + '"never again"'],
    "left fragment": ["- ", "* ", "- : make it easy", "- . settings", "  - .", "it was said (and" + " )", "why: ."],
    "bad word": ["what a c" + "rap of a file"],
    "trading rule": ["**Who reads it today, and by what rule.**", "| Reader | Reads | Rule |", "SKIP when the shop is empty", "| 2 | ENTER if the door opens |",
                     "It buys when the queue is above 12.", "It sells when the queue at the counter is in fifth 4.", "go short once the price reaches 80", "we stay out if the spread is more than 0.2 percent",
                     "The fast one enters at fifth 5.", "in classes 4 or 5 the slow one skips"],
}
GOOD = [   # a line that only looks like one
    "- .claude/skills/: how this lab does a kind of work.", "- ...and so on", "**Who reads it.** Left out of this copy: which of our strategies read it, and how.",
    "| reader | what it reads | rule it keeps |", "The baker sells 12 loaves a day.", "A skip is written down when it happens.", "the program ends with exit 0 if n is above 3",
    "It enters the list at the end of the day.", "The owner reads the page at 07:00, before the first coffee and before any letter is opened.", "The scale has five fifths; fifth 1 is the lowest.", "Why: it saves an hour."]
NESTED = "- \n  - **id**: F1\n  - **card**: one\n"        # a list inside a list begins with an empty point: nothing is missing
done = []


def record(name, ok, detail=""):
    done.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def write(folder, name, text):
    path = os.path.join(folder, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def check(tool, path, names="Quill" + "feather", strategies="teapot_"):
    env = {**os.environ, "PRIVATE_NAMES": names, "PRIVATE_STRATEGIES": strategies}
    r = subprocess.run([sys.executable, tool, path], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout


def main():
    tmp = tempfile.mkdtemp(prefix="publish_clean_")
    try:
        missed = []
        for kind, planted in BAD.items():
            for i, line in enumerate(planted):
                code, said = check(TOOL, write(tmp, f"bad/{kind.replace(' ', '_')}_{i}.md", f"A quiet line.\n\n{line}\n\nAnother one.\n"))
                if code != 1 or not said.startswith(kind + "\t") or ":3\t" not in said or "1 lines" not in said:
                    missed.append((kind, line, code))
        n = sum(map(len, BAD.values()))
        record(f"PB01 each of {n} planted lines of {len(BAD)} kinds is found on a page, alone, by its kind and at its line", not missed, str(missed)[:600])
        wrong = []
        for i, line in enumerate(GOOD + [NESTED]):
            code, said = check(TOOL, write(tmp, f"good/{i}.md", f"A quiet line.\n\n{line}\n\nAnother one.\n"))
            if code != 0:
                wrong.append((line, said[:120]))
        record(f"PB02 {len(GOOD) + 1} lines that only look like one of them pass", not wrong, str(wrong)[:600])
        rule = "SKIP when the shop is empty"
        a, b = check(TOOL, write(tmp, "code/a.py", f"# {rule}\n")), check(TOOL, write(tmp, "code/a.tsv", f"x\t{rule}\n"))
        record("PB03 a rule is looked for in texts and tables, not in programs", a[0] == 0 and b[0] == 1, str((a, b)))
        write(tmp, "many/one.md", "Quill" + "feather was here.\n"), write(tmp, "many/two/three.md", "- : left over\n"), write(tmp, "many/four.md", "Nothing.\n")
        code, said = check(TOOL, os.path.join(tmp, "many"))
        record("PB04 a whole folder is read, with the folders in it; the last line counts files and lines", code == 1 and "3 files, 2 lines" in said and "one.md:1" in said and "three.md:1" in said, said)
        lab = os.path.join(tmp, "lab")
        os.makedirs(os.path.join(lab, "tools", "crew"))
        own = shutil.copy(TOOL, os.path.join(lab, "tools", "crew"))
        write(lab, "tools/crew/PUBLISH_ALLOW.tsv", 'file\ttext\twhy\nCARD_*.md\tthe shop is empty\tmade up\n')
        write(lab, "team.local.toml", '[private]\nnames = ["Marrow' + 'by"]\nstrategies = ["KETTLE_"]\n')
        page = write(lab, "page.md", "Marrow" + "by asked for it.\nThe KETTLE_7 was first.\n")
        code, said = check(own, page, "", "")
        record("PB05 what must stay private is read from team.local.toml", code == 1 and "name\t" in said and "own strategy\t" in said and "note:" not in said, said)
        os.remove(os.path.join(lab, "team.local.toml"))
        code, said = check(own, page, "", "")
        record("PB06 without such a page the check says that it did not look for them", code == 0 and said.count("note: no ") == 2, said)
        one, two = write(lab, "CARD_12.md", rule + "\n"), write(lab, "OTHER.md", rule + "\n")
        record("PB07 a line on the list of exceptions passes in the file it is listed for, and nowhere else", check(own, one)[0] == 0 and check(own, two)[0] == 1)
    finally:
        shutil.rmtree(tmp)
    print(f"\n{sum(done)}/{len(done)} as expected")
    return 0 if all(done) else 1


if __name__ == "__main__":
    sys.exit(main())
