#!/usr/bin/env python3
"""Lists of folders and of running programs get made-up names before they leave the house. Every number in them stays as it was.

usage: python3 tools/proc/drill_data/made_up.py <folder with the real lists> <new folder>
       files it knows: TREE_*.tsv (folders), ps_*.txt and MACHINE_*.tsv (programs), launchctl_list.txt (services). It copies the others as they are
why: book chapter 22. Such a list tells a stranger what its owner works on, for whom, and what stands on the computer. The drill of the disk keeper
(tools/proc/proc_drill_tidy.py) needs the sizes, the times, and who started whom. Of the names it needs only those of our own programs.
exit 1: a program would belong to somebody else after the change. Then nothing is written.
"""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from seats import tidy  # noqa: E402

KEEP = ("dev", "dev/AI_Bakery", "dev/AI_Bakery/scratch", "dev/AI_Bakery/scratch/drills",
        "dev/TradingPlatform", "dev/TradingPlatform/volat-agent", "dev/TradingPlatform/volat-agent/forensics")      # the folders that the drill asks about
KEEP_SYSTEM = ("launchd", "fseventsd")               # and the system's own programs that it asks about
TOOLS = ("sleep", "tail", "awk", "cut", "ps", "du", "timeout", "login", "-zsh", "zsh", "bash", "lockf", "<defunct>")
OUR_SERVICES = ("com.apple.", "com.volat.", "com.user.volat.")
made = {}                                            # (kind, the real name) -> its number: the same name in every list


def number(kind, name):
    return made.setdefault((kind, name), sum(k == kind for k, _ in made) + 1)


def folder(path):
    parts = path.split("/")
    chain = ["/".join(parts[:i + 1]) for i in range(len(parts))]
    return "/".join(p if c == "." or c in KEEP else f"folder{number('folder', c):05d}" for p, c in zip(parts, chain))


def program(cmd, seat=None):
    """The command of one program. seat is what a MACHINE file says about it, because the command is cut short there"""
    exe = cmd.split()[0] if cmd else ""
    base = os.path.basename(exe)
    if seat == "sessions" or re.search(r"(^|/)(claude|node)$", exe) or re.search(r"/MacOS/claude( |$)", cmd) or "/.local/bin/claude" in exe:
        run = re.search(r"inbox-[a-z]+[0-9]*-\d{8}T\d{6}Z", cmd)                    # whose run it is, says the name of its work folder
        return ("/opt/bin/node" if base == "node" else "${HOME_DIR}/.local/bin/claude") + (f" {run[0]}" if run else "")
    if any(pat in cmd for pat, _ in tidy.SEATS):
        return re.sub(r" --add-dir .*?(?= --(?!add-dir)|$)", "", cmd)              # one of our own: without the list of the folders it may read
    if cmd.startswith("/Applications/"):
        n = number("app", cmd.split("/")[2])
        return f"/Applications/App{n}.app/Contents/MacOS/App{n}"
    if exe.startswith(("/System/", "/usr/libexec", "/usr/sbin", "/sbin", "/usr/bin/")) and "python" not in exe.lower():
        return cmd if base in KEEP_SYSTEM else f"/System/Library/service{number('service', exe)}"
    return base if base in TOOLS else f"program{number('program', exe)}"


def processes(text):
    out = {}
    for ln in text.splitlines():
        x = ln.split(None, 5)
        if len(x) >= 5 and x[0].isdigit():
            out[x[0]] = {"ppid": x[1], "cmd": x[5] if len(x) > 5 else ""}
    return out


def new_text(name, text):
    if name.startswith("TREE_"):
        head, *rows = text.splitlines()
        return "\n".join([head] + ["\t".join([folder(r.split("\t")[0]), *r.split("\t")[1:]]) for r in rows]) + "\n"
    if name.startswith("ps_"):
        out = []
        for ln in text.splitlines():
            m = re.match(r"(\s*\d+\s+\d+\s+\d+\s+[\d.]+\s+\S+ )(.*)$", ln)
            out.append(m[1] + program(m[2]) if m else ln)
        return "\n".join(out) + "\n"
    if name.startswith("MACHINE_"):
        def cell(m):
            return m[1] + program(m[3], m[2])[:160]
        return re.sub(r"(?m)^(process\t[^\t]*\t[^\t]*\t[^\t]*\t([^\t]*)\tcpu \d+% )(.*)$", cell, text)
    if name == "launchctl_list.txt":
        return re.sub(r"(?m)^([^\t\n]*\t[^\t\n]*\t)(?!Label$)(\S+)$",
                      lambda m: m[0] if m[2].startswith(OUR_SERVICES) else f"{m[1]}com.example.program{number('label', m[2])}", text)
    return text


def main(a):
    if len(a) != 2 or not os.path.isdir(a[0]) or os.path.exists(a[1]):
        print(__doc__)
        return 2
    texts, wrong = {}, []
    for root, _, files in sorted(os.walk(a[0])):
        for f in sorted(files):
            p = os.path.join(root, f)
            with open(p, encoding="utf-8", newline="") as fh:
                old = fh.read()
            texts[os.path.relpath(p, a[0])] = new = new_text(f, old)
            if f.startswith("ps_"):
                before, after = ({pid: (tidy.seat_of(x, pid), tidy.started_by(x, pid)) for pid in x} for x in (processes(old), processes(new)))
                wrong += [f"{f}: program {pid} belonged to {before[pid]}, and now to {after.get(pid)}" for pid in before if before[pid] != after.get(pid)]
    if wrong:
        print("\n".join(wrong[:20]) + f"\n{len(wrong)} changed hands: nothing is written")
        return 1
    shutil.copytree(a[0], a[1])
    for rel, text in texts.items():
        with open(os.path.join(a[1], rel), "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
    kinds = {k: sum(x == k for x, _ in made) for k in ("folder", "app", "service", "program", "label")}
    print(f"{len(texts)} files. Made-up names: " + ", ".join(f"{n} {k}s" for k, n in kinds.items() if n))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
