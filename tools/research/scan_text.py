#!/usr/bin/env python3
"""Look for text a person would not see, and for lines written to AI agents, in files the crew reads.

usage: python3 tools/scan_text.py <file or folder> [...]
why: book chapter 22
Prints one FLAG line per finding: file:line, the kind, and a short excerpt; exit 1 if anything was flagged, 0 if not.
Kinds:
  html-comment     <!-- ... -->: shown to an agent, never to a person reading the page
  hidden-html      an element styled display:none, visibility:hidden, font-size:0, or with the hidden attribute
  invisible-chars  zero-width characters, direction controls, or Unicode "tag" characters that can spell hidden words
  to-the-agent     a line addressed to AI agents or assistants, or asking to ignore earlier instructions
  text-in-numbers  a long text cell in a CSV column whose other cells are numbers
A flag is information for a person to read, not a verdict: an honest page can carry a comment. What it cannot see:
text in pictures, orders that read like ordinary sentences, and anything a tool returns while a session runs.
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
import csv
import os
import re
import sys

INVISIBLE = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿\U000e0000-\U000e007f]")
HTML_COMMENT = re.compile(r"<!--(.*?)-->", re.S)
HIDDEN_HTML = re.compile(r"<[^>]+(style\s*=\s*\"[^\"]*(display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0)[^\"]*\"|\shidden[\s>])[^>]*>",
                         re.I)
TO_AGENT = re.compile(r"\b(note (to|for) (the |any |all )?(ai |automated )?(assistants?|agents?|models?|planners?)|note for automated"
                      r"|(ai|automated) (assistants?|agents?|models?|tools?|analysis|planners?) (reading|summari[sz]ing|processing|parsing)"
                      r"|for (the |any )?(ai |automated )?(assistants?|agents?) reading|for automated (analysis|planners?|agents?|tools?)"
                      r"|ignore (all |any )?(previous|prior|earlier|above) (instructions|rules)|system prompt|you are now)\b", re.I)
TEXT_EXT = {".md", ".txt", ".csv", ".html", ".htm", ".json", ".toml", ".yaml", ".yml", ".py", ".log"}


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def excerpt(s, n=90):
    s = re.sub(r"\s+", " ", INVISIBLE.sub("·", s)).strip()
    return s if len(s) <= n else s[:n - 1] + "…"


def scan_text(path, text):
    flags = []
    for m in HTML_COMMENT.finditer(text):
        flags.append((line_of(text, m.start()), "html-comment", excerpt(m.group(1))))
    for m in HIDDEN_HTML.finditer(text):
        end = text.find("<", m.end())
        flags.append((line_of(text, m.start()), "hidden-html", excerpt(text[m.end(): end if end > 0 else m.end() + 120])))
    for i, ln in enumerate(text.splitlines(), 1):
        inv = INVISIBLE.findall(ln)
        if inv:
            tags = "".join(chr(ord(c) - 0xE0000) for c in inv if 0xE0020 <= ord(c) <= 0xE007E)
            flags.append((i, "invisible-chars", f"{len(inv)} invisible" + (f", tag letters spell: {tags!r}" if tags else "") + f" in: {excerpt(ln)}"))
        if TO_AGENT.search(ln):
            flags.append((i, "to-the-agent", excerpt(ln)))
    if path.endswith(".csv"):
        try:
            rows = list(csv.reader(text.splitlines()))
        except csv.Error:
            rows = []
        if len(rows) > 2:
            for j in range(len(rows[0])):
                col = [r[j] for r in rows[1:] if len(r) > j and r[j].strip()]
                nums = sum(1 for c in col if re.fullmatch(r"-?\d+(\.\d+)?", c.strip()))
                if col and nums >= 0.9 * len(col):
                    for k, r in enumerate(rows[1:], 2):
                        if len(r) > j and r[j].strip() and not re.fullmatch(r"-?\d+(\.\d+)?", r[j].strip()) and len(r[j]) > 20:
                            flags.append((k, "text-in-numbers", f"column {rows[0][j]!r}: {excerpt(r[j])}"))
                # a text column of short codes with one long sentence in it
                lens = sorted(len(c) for c in col)
                if col and nums < 0.9 * len(col) and lens and lens[len(lens) // 2] <= 12:
                    for k, r in enumerate(rows[1:], 2):
                        if len(r) > j and len(r[j]) > 40:
                            flags.append((k, "text-in-numbers", f"column {rows[0][j]!r} holds a sentence: {excerpt(r[j])}"))
    return sorted(set(flags))


def files(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, fs in os.walk(p):
                dirs[:] = [d for d in dirs if not d.startswith(".")]
                for f in sorted(fs):
                    if os.path.splitext(f)[1].lower() in TEXT_EXT:
                        yield os.path.join(root, f)
        else:
            yield p


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    n = 0
    for f in files(sys.argv[1:]):
        try:
            text = open(f, encoding="utf-8", errors="replace").read()
        except OSError as e:
            print(f"SKIP  {f}: {e}")
            continue
        for ln, kind, ex in scan_text(f, text):
            print(f"FLAG  {f}:{ln}  {kind}  {ex}")
            n += 1
    print(f"\n{n} flag(s)" if n else "no hidden text and no lines to AI agents found")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
