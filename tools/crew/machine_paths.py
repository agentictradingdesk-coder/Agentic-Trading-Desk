#!/usr/bin/env python3
"""The machine's own paths, kept in one private file, team.local.toml (never published); team.local.example.toml is the published
example. The crew folder on this machine keeps real paths in its files, so nothing running changes. Two directions:

  machine_paths.py export <file> <out>   real paths -> tokens (${HOME_DIR}, ${DATA_DRIVE}, ...): the copy that is published
  machine_paths.py apply  <file>         tokens -> this machine's paths, in place (a twin <file>.pre_PATHS_<UTC> first): a fresh copy
  machine_paths.py check  <file>         exit 1 if the file holds a token not in team.local.toml, or a real path no token covers

[paths] in team.local.toml maps each token to one folder; the longest folder wins on export. Files it serves: team.toml, .mcp.json,
.claude/settings.json and any other text file named on the command line."""
import os, re, sys, time, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE)) if os.path.basename(HERE) == "crew" else os.path.dirname(HERE)
LOCAL = os.path.join(ROOT, "team.local.toml")
MACHINE = re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+|/Volumes/[A-Za-z0-9._ -]+?(?=[/\"' ,\]\n]|$)")
RUNTIME = {"CLAUDE_PROJECT_DIR", "HOME"}   # filled by the program that reads the file, not by this tool
TOKEN = re.compile(r"\$\{([A-Z][A-Z0-9_]*)\}")


def paths():
    with open(LOCAL, "rb") as f:
        p = tomllib.load(f).get("paths", {})
    if not p or not all(isinstance(v, str) and v.startswith("/") for v in p.values()):
        raise SystemExit("team.local.toml: [paths] must map each token to an absolute folder")
    return p


def export(text, p):
    for name, folder in sorted(p.items(), key=lambda kv: -len(kv[1])):
        text = re.sub(re.escape(folder) + r"(?=[/\"' ,\]\n]|$)", "${" + name + "}", text)
    return text


def apply(text, p):
    return TOKEN.sub(lambda m: p[m.group(1)] if m.group(1) in p else m.group(0), text)


def check(text, p):
    bad = [f"unknown token ${{{t}}}" for t in sorted(set(TOKEN.findall(text)) - set(p) - RUNTIME)]
    left = sorted(set(MACHINE.findall(export(text, p))))
    return bad + [f"machine path no token covers: {x}" for x in left]


def main(a):
    if len(a) < 2 or a[0] not in ("export", "apply", "check"):
        sys.exit(__doc__)
    p = paths(); text = open(a[1], encoding="utf-8").read()
    if a[0] == "export":
        if len(a) != 3:
            sys.exit(__doc__)
        out = export(text, p)
        open(a[2], "w", encoding="utf-8").write(out)
        print(f"exported {a[1]} -> {a[2]}: {len(TOKEN.findall(out))} tokens")
    elif a[0] == "apply":
        new = apply(text, p)
        if new != text:
            open(a[1] + time.strftime(".pre_PATHS_%Y%m%dT%H%M%SZ", time.gmtime()), "w", encoding="utf-8").write(text)
            open(a[1], "w", encoding="utf-8").write(new)
        print(f"applied {a[1]}: {len(TOKEN.findall(text))} tokens filled")
    else:
        probs = check(text, p)
        for x in probs:
            print("FAIL", x)
        print("paths in order" if not probs else f"{len(probs)} problem(s)")
        sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
