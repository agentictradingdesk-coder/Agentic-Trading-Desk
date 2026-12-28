#!/usr/bin/env python3
"""Rewrite one file so it names no person, quotes no one and says nothing of who asked or when: comments, docstrings and pages
describe only the code or the system (TESTLAB, 9 Dec 2026). A model writes the new text (claude -p, crew login); this program
accepts it only when: the check finds nothing (publish_clean.check rules), a Python file compiles and its code is the same (the
AST with every docstring and string constant blanked is equal, and each code string is the old one or the old one with the name
written "the owner"), a TOML/JSON file parses to the same data apart from such strings. Otherwise the file stays as it was.
usage: rewrite_file.py <file> <out file>     exit 0 written, 1 refused (reason printed), 3 nothing to do"""
import ast, json, os, re, subprocess, sys, tomllib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publish_clean as P

PROMPT = """You edit one file of a software project before it is published. Rules for the new version:
1. No person's name (write "the owner" where a role is needed), no quotes of anyone's words, no message ids, no dates or times
   that say when someone asked or decided something, no "asked by", "his words", "the owner said".
2. Comments, docstrings and documentation describe only the code or the system: what it does, why it is built that way
   (as a technical reason), its rules and limits. Keep every technical fact; drop only the attribution and the quoted words.
   If a quoted sentence carried a rule, state the rule plainly without quotes.
3. Do not change any code, any key, value or format. In a string the program uses at run time you may only cut a quote, a
   date or time of who asked, or an attribution; nothing else in it changes. Only comments, docstrings
   and prose change. Keep the layout, line wrapping style and indentation.
4. Home paths like /Users/<name>/... in prose become ~/...
5. Keep every number, name of a tool, file, seat or step exactly as written. Never invent words.
Output the complete new file and nothing else: no fences, no explanation."""


def blank(tree):
    for n in ast.walk(tree):
        for f in ("body",):
            b = getattr(n, f, None)
            if isinstance(b, list) and b and isinstance(b[0], ast.Expr) and isinstance(getattr(b[0], "value", None), ast.Constant) \
                    and isinstance(b[0].value.value, str):
                b[0].value.value = "DOC"
    strs = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value != "DOC":
            strs.append(n.value); n.value = "S"
    return ast.dump(tree), strs


def same_code(old, new):
    try:
        a, sa = blank(ast.parse(old)); b, sb = blank(ast.parse(new))
    except SyntaxError as e:
        return f"does not compile: {e}"
    if a != b:
        return "the code changed (AST differs outside docstrings and strings)"
    if len(sa) != len(sb):
        return "the number of code strings changed"
    for x, y in zip(sa, sb):
        if y != x and y != P.code_str(x) and P.code_str(y) != P.code_str(x):
            return f"a code string changed: {x[:60]!r} -> {y[:60]!r}"
    return ""


def norm(v):
    if isinstance(v, dict):
        return {k: norm(x) for k, x in v.items()}
    if isinstance(v, list):
        return [norm(x) for x in v]
    return P.code_str(v) if isinstance(v, str) else v


HUNK_PROMPT = PROMPT.replace("Output the complete new file and nothing else: no fences, no explanation.",
    "You get only some numbered line ranges of the file (hunks), each with a little context. Answer with JSON only: a list of "
    "objects {\"start\": first line number, \"end\": last line number, \"text\": the new text for exactly those lines "
    "(may be fewer or more lines, newline-separated, same indentation)}. One object per hunk, using the hunk's own start and end. "
    "No fences, no explanation.")


def hunks(lines):
    hit = [i for i, l in enumerate(lines) if any(rx.search(l) for _, rx in P.RULES)]
    out = []
    for i in hit:
        a, b = max(0, i - 2), min(len(lines) - 1, i + 2)
        if out and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def ask(prompt):
    env = dict(os.environ, CLAUDE_CONFIG_DIR=os.path.expanduser("~/.claude-c"))
    r = subprocess.run(["claude", "-p", "--model", "opus", "--max-turns", "1", "--tools", ""], input=prompt,
                       capture_output=True, text=True, env=env, timeout=900, cwd="/private/tmp")
    return r.returncode, r.stdout, r.stderr


def main(src, out):
    old = open(src, encoding="utf-8").read()
    base = P.HOME.sub("~/", P.MSG.sub("", P.NAME.sub(lambda m: "the owner's" if m.group(1) else "the owner", old))) if src.endswith((".py", ".json", ".toml", ".sh")) or os.path.basename(src) == "k" else old
    lines = base.split("\n")                       # name, id, path and bare marker first, the same way everywhere
    hs = hunks(lines)
    if not hs:
        return 3
    new_lines = list(lines)
    for k in range(0, len(hs), 12):                    # at most 12 hunks a call
        part = hs[k:k + 12]
        body = "\n\n".join(f"### hunk start={a + 1} end={b + 1}\n" + "\n".join(f"{n + 1}| {lines[n]}" for n in range(a, b + 1))
                            for a, b in part)
        rc, txt, err = ask(HUNK_PROMPT + f"\n\nFile name: {os.path.basename(src)} ({len(lines)} lines)\n\n" + body)
        if rc:
            print("REFUSED: no answer", err[-200:]); return 1
        try:
            reps = json.loads(re.sub(r"^```[a-z]*\n|\n```\s*$", "", txt.strip()))
        except ValueError:
            print("REFUSED: the answer is not JSON:", txt[:200]); return 1
        want = {(a + 1, b + 1) for a, b in part}
        got = {(int(r_["start"]), int(r_["end"])) for r_ in reps}
        if got != want:
            print("REFUSED: the answer's ranges differ from the hunks"); return 1
        for r_ in reps:
            a, b = int(r_["start"]) - 1, int(r_["end"]) - 1
            new_lines[a:b + 1] = [None] * (b - a + 1)
            new_lines[a] = r_["text"]
    new = "\n".join(x for x in new_lines if x is not None)
    left = [l.strip()[:100] for l in new.split("\n") if any(rx.search(l) for _, rx in P.RULES)]
    if left:
        print("REFUSED: still holds", len(left), "hits:", left[:3]); return 1
    why = ""
    if src.endswith(".py"):
        why = same_code(old, new)
    elif src.endswith(".toml"):
        try:
            why = "" if norm(tomllib.loads(old)) == norm(tomllib.loads(new)) else "the TOML data changed"
        except Exception as e:
            why = f"does not parse: {e}"
    elif src.endswith(".json"):
        why = "" if norm(json.loads(old)) == norm(json.loads(new)) else "the JSON data changed"
    if why:
        print("REFUSED:", why); return 1
    open(out, "w", encoding="utf-8").write(new)
    print(f"WRITTEN {out}: {len(hs)} hunks, 0 hits left")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]) if len(sys.argv) == 3 else __doc__)
