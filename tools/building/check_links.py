#!/usr/bin/env python3
"""Does every link between the pages lead somewhere?

usage: python3 tools/building/check_links.py [<page or folder> ...]     without a name every page is read; exit 1 when a link leads nowhere
why: book chapter 7
A page that moves takes its links with it, and nobody notices until a reader stands in front of a wall. This program reads every .md
page and follows each link of the form [words](path) or [words](path#heading): the file has to be there, and so has the heading.
Links to the web are left alone, and so is everything inside a block of code.
"""
import os
import re
import sys
from functools import lru_cache

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
LINK = re.compile(r"\]\(<?([^)<>\s]+)>?(?:\s+\"[^\"]*\")?\)")


def pages(names):
    for name in names or [ROOT]:
        if os.path.isfile(name):
            yield os.path.abspath(name)
        for folder, inside, files in os.walk(os.path.abspath(name)):
            inside[:] = sorted(d for d in inside if d not in (".git", "node_modules", ".venv") and not os.path.islink(os.path.join(folder, d)))
            yield from (os.path.join(folder, f) for f in sorted(files) if f.endswith(".md"))


def words(path):
    """The page without its code."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    return re.sub(r"(?ms)^ *(```|~~~).*?^ *\1", "", text)


@lru_cache(maxsize=None)
def headings(path):
    """The names of a page's headings, as GitHub writes them behind the '#'."""
    out, seen = set(re.findall(r"<a (?:id|name)=\"([^\"]+)\"", words(path))), {}
    for title in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*#*$", words(path)):
        title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title)
        name = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        out.add(f"{name}-{seen[name]}" if name in seen else name)
        seen[name] = seen.get(name, 0) + 1
    return out


def wrong(path):
    """[(the link, why it leads nowhere)] of one page."""
    out = []
    for link in LINK.findall(re.sub(r"`[^`\n]*`", "", words(path))):
        if re.match(r"[a-zA-Z][a-zA-Z+.-]*:", link):
            continue
        place, _, heading = link.partition("#")
        target = os.path.normpath(os.path.join(os.path.dirname(path), place)) if place else path
        if not os.path.exists(target):
            out.append((link, "nothing is there"))
        elif heading and target.endswith(".md") and heading not in headings(target):
            out.append((link, "the page has no such heading"))
    return out


def main(names):
    for name in names:
        if not os.path.exists(name):
            sys.exit(f"check_links: {name} is not there")
    read = bad = 0
    for path in pages(names):
        read += 1
        for link, why in wrong(path):
            bad += 1
            print(f"FAIL  {os.path.relpath(path, ROOT)}: {link}: {why}")
    print(f"{bad} link{'' if bad == 1 else 's'} of {read} pages lead{'s' if bad == 1 else ''} nowhere" if bad else f"PASS  every link of {read} pages leads somewhere")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
