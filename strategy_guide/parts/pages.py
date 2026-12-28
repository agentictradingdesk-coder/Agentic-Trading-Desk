"""Reads and writes the small pages of a strategy folder: PERSON.toml and RULE.toml.

Only what these pages need: [sections], names, "words", numbers, true and false, and comments. It is a part of the TOML
language, so any other program can read the pages too, and this one also works with the older Python that comes with a Mac.
"""
import json
import os
import re


class PageError(Exception):
    pass


def value_of(text, where):
    text = text.strip()
    m = re.match(r'"((?:[^"\\]|\\.)*)"\s*(#.*)?$', text)
    if m:
        return json.loads('"' + m[1] + '"')
    text = text.split("#")[0].strip()
    if text in ("true", "false"):
        return text == "true"
    try:
        n = text.replace("_", "")
        return int(n) if re.fullmatch(r"[+-]?\d+", n) else float(n)
    except ValueError:
        raise PageError(f"{where}: I cannot read {text!r}. Words stand between \"quotes\", numbers stand alone.")


def read(path):
    page, part = {}, None
    with open(path, encoding="utf-8") as fh:
        for k, line in enumerate(fh, 1):
            where, line = f"{os.path.basename(path)}, line {k}", line.strip()
            if not line or line.startswith("#"):
                continue
            head = re.match(r"\[([a-z_]+)\]\s*(#.*)?$", line)
            if head:
                part = page.setdefault(head[1], {})
                continue
            m = re.match(r"([a-z_]+)\s*=\s*(.+)$", line)
            if not m or part is None:
                raise PageError(f"{where}: I cannot read {line!r}.")
            part[m[1]] = value_of(m[2], where)
    return page


def against_form(path, form):
    """The page, checked against its empty form. What is missing counts as empty. A misspelled line, or a number between quotes, is
    said and not guessed: it would change the rule without anybody noticing."""
    page, empty, name = read(path), read(form), os.path.basename(path)
    for part, lines in page.items():
        if part not in empty:
            raise PageError(f"{name}: there is no part [{part}]. The parts are: {', '.join(empty)}.")
        for key, value in lines.items():
            if key not in empty[part]:
                raise PageError(f"{name}: there is no line {key!r} under [{part}]. The lines are: {', '.join(empty[part])}.")
            if isinstance(empty[part][key], str) != isinstance(value, str) or isinstance(value, bool):
                raise PageError(f"{name}: {key} under [{part}] must be " + ('words between "quotes".' if isinstance(empty[part][key], str) else "a number without quotes."))
            if not isinstance(value, str) and not 0 <= value < float("inf"):
                raise PageError(f"{name}: {key} under [{part}] is {value}. It must be 0 or more.")
    return {part: {**lines, **page.get(part, {})} for part, lines in empty.items()}


def set_value(path, part, name, value):
    """Changes one value and leaves every other letter of the page as it is."""
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    here, new = None, json.dumps(value, ensure_ascii=False) if isinstance(value, str) else ("true" if value else "false") if isinstance(value, bool) else repr(value)
    for i, line in enumerate(lines):
        head = re.match(r"\s*\[([a-z_]+)\]", line)
        if head:
            here = head[1]
        m = re.match(rf'(\s*{name}\s*=\s*)("(?:[^"\\]|\\.)*"|[^#]*?)(\s*(?:#.*)?)$', line)
        if here == part and m:
            lines[i] = m[1] + new + m[3]
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines))
            return
    raise PageError(f"{os.path.basename(path)} has no {name} under [{part}].")
