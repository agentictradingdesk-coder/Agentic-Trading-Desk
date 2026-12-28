#!/usr/bin/env python3
"""Publish clean: the public copy of the crew folder holds no owner's name, quote, message id, mail, home path, key or bad word,
and still runs (TESTLAB, 9 Dec 2026; Scribe's request SEATS/SCRIBE/github/REQUEST_LABOWNER_SELF_CONTAINED.md). Works on a STAGED
COPY only (desk_export.py makes it); the private lab keeps its sources and decisions files unchanged.

  publish_clean.py clean STAGE   rewrite the staged files in place: the name becomes "the owner"; each quote attributed to the
 owner is removed with its attribution and time , leaving the
                                 rule itself; message ids go; home paths become ~/; a comment or page line left empty goes. In
                                 Python only comments and docstrings are rewritten (code strings get name and home path only).
  publish_clean.py check STAGE   exit 1 when any published file has a hit (the same patterns as desk_export.py SCAN, plus a time
                                 marker next to the owner), a Python file does not compile, or a TOML/JSON file does not parse."""
import io, json, os, re, sys, tokenize, tomllib

NAME = re.compile("(?i)" + ("|".join(re.escape(n.strip()) for n in os.environ.get("PRIVATE_NAMES", "").split(",") if n.strip()) or "(?!)"))   # the names come from outside: a program that holds them gives them away
HOME = re.compile(r"/Users/(?!owner/|x/)[a-z][a-z0-9_-]*/")
MSG = re.compile(r"\s*\(?\bcmsg_[A-Za-z0-9]{10,}\)?")
MAIL = re.compile(r"[A-Za-z0-9._%+-]+@(gmail|outlook|hotmail|icloud|yahoo)\.com")
BAD = re.compile(r)
KEY = re.compile(r"(sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[bap]-[A-Za-z0-9-]{10,})")
SECRET = re.compile(r"(?i)\b(api[_-]?key|secret|password|token)\s*[=:]\s*[\"']?[A-Za-z0-9_\-]{12,}")
T = r"\d{1,2}:\d\d(?::\d\d)?(?:-\d{1,2}:\d\d(?::\d\d)?)?\s?Z"            # 11:31Z, 11:31:48Z, 11:30-11:32Z
D = r"(?:\d{1,2} (?:Nov|Dec|Oct|Sep)[a-z]*(?: 2026)?,?\s*)?"
WHO = r"(?:the owner|owner|his words|he said)"
OQ = r"(?:\\?[\"“])"                                               # opening quote, also \" inside TOML strings
CQ = r"(?:\\?[\"”])"
BODY = r"(?:(?!" + CQ + r")[^\n]|\n[ \t]*(?:#|//|\*|>)?[ \t]*){1,900}?"   # a quote may wrap onto comment lines
# the owner('s)? [, date time] [: ( ,] "words" [more "words"]   -> removed
ATTR = re.compile(r"[ \t]*[\(\[]?\s*(?:said by\s+|asked by\s+|source:\s*)?" + WHO + r"(?:'s)?(?:\s+(?:on|at|wrote|said|asked|answered))?[,;:]?\s*" + D + r"(?:" + T + r")?[,;:]?\s*(?:\(\s*)?"
                  + OQ + BODY + CQ + r"(?:\s*(?:,|;|and|then|\.\.\.)\s*(?:" + T + r"\s*)?:?\s*" + OQ + BODY + CQ + r")*\s*[\)\]]?", re.I)
# a bare marker -> removed
MARK = re.compile(r"[ \t]*[\(\[]?\s*" + WHO + r"(?:'s)?(?:\s+[a-z]+){0,4}?,?\s*(?:of\s+)?" + D + T + r"(?:\s*(?:to|:)?\s*" + OQ + BODY + CQ + r")?[\)\]]?:?", re.I)
MARK0 = re.compile(r"[ \t]*[\(\[]?\s*" + WHO + r"(?:'s)?(?:\s+[a-z]+){0,4}?,?\s*(?:of\s+)?" + D + T + r"[\)\]]?:?", re.I)   # no quote part: safe in code
TQ2 = re.compile(r"[ \t]*" + D + T + r"[:;]?\s*" + OQ + BODY + CQ)                         # (a time with words)
TQ = re.compile(r"[ \t]*\(\s*" + D + T + r"[:;]?\s*" + OQ + BODY + CQ + r"[^)\n]{0,40}\)")     #
QUOTE_LEFT = re.compile(r"\b(?:the owner|his words|he said)(?:'s)?(?: (?:wrote|said|asked|answered|added))?[,:]?\s*" + D + r"(?:" + T + r")?[,:]?\s*\(?\\?[\"\u201c][A-Za-z][^\"\n]{10,}", re.I)  # words put in the owner's mouth
MARK_LEFT = re.compile(r"\b" + WHO + r"(?:'s)?(?:\s+[a-z]+){0,4}?,?\s*(?:of\s+)?" + D + T + r"|\(\s*" + D + T + r"[,:;]?\s*[\"\u201c]", re.I)
SKIP_DIRS = {".git", "__pycache__"}


def prose(s):
    s = NAME.sub(lambda m: "the owner's" if m.group(1) else "the owner", s)
    s = MSG.sub("", s)
    for _ in range(3):
        s = ATTR.sub("", s)
    s = MARK.sub("", s)
    s = TQ.sub("", s)
    s = TQ2.sub("", s)
    s = HOME.sub("~/", s)
    return BAD.sub("bad", s)


def code_str(s):
    """a code string: name, message id, home path and a bare time marker only (a quote inside code is never cut)"""
    return MARK0.sub("", HOME.sub("~/", MSG.sub("", NAME.sub(lambda m: "the owner's" if m.group(1) else "the owner", s))))


def runs(name, t):
    try:
        if name.endswith(".py"):
            compile(t, name, "exec")
        elif name.endswith(".toml"):
            tomllib.loads(t)
        elif name.endswith(".json"):
            json.loads(t)
        return True
    except Exception:
        return False


def tidy_lines(old, new):
    """a comment or page line emptied by the rewrite goes (a line that was empty before stays)"""
    out = []
    for line in new.split("\n"):
        if re.fullmatch(r"\s*(#|//|>|\*|-)?\s*[,;:.\-]*\s*", line) and line.strip():
            continue
        out.append(re.sub(r"\s+([,;:.)])", r"\1", line) if line.strip().startswith(("#", "-", "*")) else line)
    return "\n".join(out)


def clean_py(text):
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return code_str(text)
    lines = text.split("\n")
    edits = []
    for t in toks:
        if t.type == tokenize.COMMENT:
            edits.append((t.start, t.end, prose(t.string)))
        elif t.type == tokenize.STRING:
            s = t.string
            m = re.match(r"(?i)([rbuf]*)('''|\"\"\"|'|\")", s)
            triple = m and len(m.group(2)) == 3
            edits.append((t.start, t.end, (m.group(1) + m.group(2) + prose(s[len(m.group(0)):-len(m.group(2))]).replace(m.group(2), "") + m.group(2))
                          if triple else code_str(s)))
    def off(rc):
        return sum(len(l) + 1 for l in lines[:rc[0] - 1]) + rc[1]
    out = text
    for a, b, new in sorted(edits, key=lambda e: off(e[0]), reverse=True):
        out = out[:off(a)] + new + out[off(b):]
    return code_str(out)                    # f-strings (split into pieces by the tokenizer since 3.12): name, id, path, marker


def clean_toml(text):
    """TOML and shell: the comment after an unquoted # gets the full rewrite, the rest name, id, path and marker only"""
    out = []
    for line in text.split("\n"):
        q, cut = None, None
        for i, c in enumerate(line):
            if q:
                if c == q and line[i - 1] != "\\":
                    q = None
            elif c in "\"'":
                q = c
            elif c == "#":
                cut = i
                break
        out.append(code_str(line) if cut is None else code_str(line[:cut]) + prose(line[cut:]))
    return "\n".join(out)


def clean(stage):
    n = 0
    for root, ds, fs in os.walk(stage):
        ds[:] = [d for d in ds if d not in SKIP_DIRS]
        for f in fs:
            p = os.path.join(root, f)
            try:
                old = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            new = (clean_py(old) if f.endswith(".py") else code_str(old) if f.endswith(".json")
                   else clean_toml(old) if f.endswith((".toml", ".sh")) or f == "k" else prose(old))
            new = tidy_lines(old, new) if not f.endswith(".json") else new
            if runs(f, old) and not runs(f, new):                   # the full rewrite broke the file: the safe one only
                new = code_str(old)
                if not runs(f, new):
                    print("LEFT AS IS (any rewrite breaks it):", os.path.relpath(p, stage)); new = old
            if new != old:
                open(p, "w", encoding="utf-8").write(new); n += 1
    print(f"CLEANED {n} files in {stage}")
    return 0


RULES = [("name", NAME), ("home path", HOME), ("message id", MSG), ("mail", MAIL), ("bad word", BAD), ("key", KEY), ("secret", SECRET),
         ("owner quote", QUOTE_LEFT), ("owner time marker", MARK_LEFT)]


def check(stage):
    hits = []
    for root, ds, fs in os.walk(stage):
        ds[:] = [d for d in ds if d not in SKIP_DIRS]
        for f in fs:
            p = os.path.join(root, f); rel = os.path.relpath(p, stage)
            try:
                t = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            for i, line in enumerate(t.split("\n"), 1):
                for kind, rx in RULES:
                    if rx.search(line):
                        hits.append((kind, rel, i, line.strip()[:120]))
            if not runs(f, t):
                hits.append(("does not run", rel, 0, "does not compile or parse"))
    for k, rel, i, l in hits:
        print(f"{k.upper():18} {rel}:{i}  {l}")
    print("CLEAN" if not hits else f"NOT CLEAN: {len(hits)} hits")
    return 1 if hits else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != 2 or a[0] not in ("clean", "check") or not os.path.isdir(a[1]):
        sys.exit(__doc__)
    sys.exit(clean(a[1]) if a[0] == "clean" else check(a[1]))
