"""The copy of the lab in which an agent sits an exam: the whole lab, without anything that tells an answer.

usage: from copy_lab import copy_lab; copy_lab(<new folder> [, "data", ...])       more names of the lab's own top folder to leave out
why: book chapter 13. An exam whose answers lie in the room measures nothing.
Left out: the exams themselves (tools/evals), the example studies (examples/, and at home work/_candidates), what only the copy on GitHub
holds (the starter kit, the guide, the book's small programs), and what a copy never needs (.git, .trash, envs, compiled files).
"""
import os
import shutil

LAB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEAVE_OUT = {LAB: {"envs", ".git", ".trash", "examples", "starter", "strategy_guide", "book_runs"},
             os.path.join(LAB, "tools"): {"evals"}, os.path.join(LAB, "work"): {"_candidates"}}


def copy_lab(to, *more):
    def skip(folder, names):
        out = LEAVE_OUT.get(folder, set()) | (set(more) if folder == LAB else set()) | {"__pycache__"}
        return [n for n in names if n in out]
    shutil.copytree(LAB, to, symlinks=True, ignore=skip)
