"""Is everything as the desk left it, and how well is it locked on this computer? Says both in plain words, also what this desk cannot protect."""
import os
import stat

from . import keys
from .desk import Desk
from .page import NotRight, Page
from .record import Broken, sha_file
from keeper.work import Refused


def look(folder):
    """[(does it hold?, words)] and the desk, if it could be opened"""
    out, desk = [], None
    try:
        desk = Desk(folder)
    except Broken as e:
        return [(False, f"The record is broken. {e}")], None
    signed = sum(e["what"] == "yes" for e in desk.record.lines)
    out.append((True, f"The record is whole: {len(desk.record.lines):,} lines, each one fits the line before it. {signed} signatures, every one of them made with the key of the person whose name stands there"))
    if not desk.page:
        out.append((False, "The page is not signed yet. The desk is not open"))
        return out, desk
    try:
        same = desk.page_text() == desk.page.text
        words = "DESK.toml is the page that was signed" if same else "DESK.toml was changed after it was signed. The signed one counts. To change it: python3 desk.py page"
        Page(desk.page_text())
    except NotRight as e:
        same, words = False, f"DESK.toml was changed after it was signed, and it is not right: {e}"
    out.append((same, words))
    other = desk.not_as_signed()
    out.append((not other, f"Changed since it was signed: {', '.join(other)}" if other else "The programs, the abilities with their settings and what each agent is told are as they were signed"))
    bad = [desk.changed(i) for i in desk.ideas.values() if desk.changed(i)]
    out.append((not bad, "; ".join(bad) or f"The texts of all {len(desk.ideas)} ideas are as they were written down"))
    try:
        if desk.days:
            desk.price_store()
            desk.prices()
        out.append((True, "The prices are the ones the desk took" if desk.days else "There are no prices yet"))
    except Refused as e:
        out.append((False, str(e)))
    lost = []
    for i in desk.ideas.values():
        for p in i.proofs:
            try:
                if sha_file(desk.work(p["work"]).finished()) != p["sha"]:
                    lost.append(p["work"])
            except (Refused, OSError):
                lost.append(p["work"])
    out.append((not lost, f"What {', '.join(lost)} left is not there any more as it was" if lost else "Every piece of evidence is still there, unchanged"))
    late = len(desk.days) - desk.drilled
    out.append((late <= desk.page.stop.drill_every, f"The stop button was tried {late} trading days ago" if desk.drilled else f"Nobody has tried the stop button yet, in {late} trading days"))
    return out, desk


def locks(desk):
    """[(is it good?, words)] about this computer"""
    out, info = [], os.stat(desk.folder)
    windows = os.name == "nt"
    open_to = [w for bit, w in ((stat.S_IWGRP, "a group"), (stat.S_IWOTH, "everybody")) if not windows and info.st_mode & bit]
    out.append((not open_to, f"Not only you can write in this folder, but {' and '.join(open_to)} on this computer: chmod go-w {desk.folder}" if open_to else "Nobody else on this computer can write in this folder"))
    firm = desk.page.firm if desk.page else ""
    for p in desk.keys:
        path = keys.place(firm, p)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            if "ENCRYPTED" not in fh.read(200):
                out.append((False, f"The key of {p} opens without a passphrase"))
        if not windows and os.stat(path).st_mode & 0o077:
            out.append((False, f"Others can read the key of {p}: chmod 600 {path}"))
        if os.path.commonpath([os.path.realpath(path), os.path.realpath(desk.folder)]) == os.path.realpath(desk.folder):
            out.append((False, f"The key of {p} lies in the folder of the desk. It belongs somewhere else"))
    here = [p for p in desk.keys if os.path.isfile(keys.place(firm, p))]
    if len(here) > 1:
        out.append((False, f"The keys of {' and '.join(here)} lie on the same computer. Better: each on their own"))
    out.append((bool(desk.record.copy), f"A second copy of the record is kept in {desk.record.copy}" if desk.record.copy else "There is no second copy of the record. In DESK.toml: copy = \"/a/place/on/another/disk\""))
    return out


def check(folder, noted=None):
    good, desk = look(folder)
    print("IS EVERYTHING AS IT WAS LEFT?\n")
    for ok, words in good:
        print(f"   {'yes' if ok else 'NO '}   {words}")
    if not desk:
        return 1
    if noted:
        n, mark = noted
        same = 0 < n <= len(desk.record.lines) and len(mark) >= 8 and desk.fingerprint(n).startswith(mark)
        good.append((same, ""))
        print(f"   {'yes' if same else 'NO '}   " + (f"Line {n} is still the one you noted" if same else f"Line {n} is not the one you noted. Somebody wrote the record anew"))
    print("\nHOW WELL IS IT LOCKED?\n")
    for ok, words in locks(desk):
        print(f"   {'good ' if ok else 'better'}  {words}")
    print("""
   What the lock is worth depends on where your agents work:
   1. Agents that only have their tools (python3 desk.py agent <name>) cannot reach any file. That is enough against mistakes and shortcuts
   2. An agent with a terminal on this account can write everywhere, as you can. The desk notices it afterwards, and stands still. It cannot prevent it
   3. Give the desk a user of its own, or a computer of its own, and let agents and people reach it only through their tools. Then it cannot happen""")
    if desk.record.lines:
        print(f"\nNote this somewhere outside of this computer, for example in a mail to your auditor:\n\n   line {len(desk.record.lines)}   {desk.record.last[:16]}\n\n"
              f"Whoever has it can prove later that nobody wrote the record anew:   python3 desk.py check {len(desk.record.lines)} {desk.record.last[:16]}")
    return 0 if all(ok for ok, _ in good) else 1
