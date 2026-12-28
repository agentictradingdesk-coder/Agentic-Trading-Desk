#!/usr/bin/env python3
"""Is it really there? Opens every source that a page names, and looks for the quoted sentence, word for word.

usage: python3 tools/quotes.py check [file or folder ...]          is every quoted sentence found? Looks only at the list, opens nothing. exit 0: yes, all
       python3 tools/quotes.py open [file or folder ...]           the owner, or the clock: open what is new, and write down what was found
       python3 tools/quotes.py open --again [file or folder ...]   the same with everything, also with what was found before
why: book chapter 41. A model invents a professor, a journal and a year, and everything about it is possible except that nobody ever wrote the article.
A source counts only when a program has opened it and has found in it the sentence for which it is quoted. An agent writes it like this, on one line:
       https://example.org/some/article says "the sentence, copied word for word"
       library/article.pdf says "for what you have saved as a file"
A sentence in other words does not count, nor does one with another number. Three dots inside the sentence leave something out. When there is a "
inside the sentence, put “ and ” around it.
The page is docs/SOURCES.toml: where to look for such lines, and which machines a program may ask without the owner. An agent writes these addresses,
and an address can carry something out of the house: so there is a list, and what is not on it waits.
What it found stands in ops/quotes/OPENED.tsv, and only this program writes there. It says that the sentence is there. Whether the sentence means what
somebody wants to hear, and whether it is true, is still Nitpick's work.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import concurrent.futures
import datetime
import difflib
import glob
import hashlib
import html.parser
import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = "docs/SOURCES.toml"
LIST = "ops/quotes/OPENED.tsv"
HEAD = ["utc", "source", "mark", "result", "place", "text", "sentence"]
UTC = datetime.timezone.utc
LONGEST = 300                # letters in an address: an address is no letter
MOST = 30_000_000            # bytes of one page
SECONDS = 30                 # for one page
FEWEST = 4                   # words: a shorter sentence is found anywhere
LIKE = 0.75                  # so alike have two sentences to be that one is called the other in other words
HERE = {"127.0.0.1", "localhost"}
SAYS = re.compile(r"""(?P<where>https?://[^\s<>"“”`]+?|(?<![\w/.])[\w.-]+(?:/[\w.-]+)*\.(?:pdf|html?|txt|md))[)>\]`*]{0,3}[ \t]*\n?[ \t]*\bsays[ \t]*\n?[ \t]*"""
                  r"""(?:"(?P<one>(?:(?!\n[ \t]*\n)[^"]){1,1500})"|“(?P<two>(?:(?!\n[ \t]*\n)[^”]){1,1500})”)""")
NAMED = re.compile(r"(?im)\bsources?\b[^\n:]{0,40}:[^\n]*$")          # source: ..., and what stands behind it on this line
ADDRESS = re.compile(r"https?://[^\s<>\"“”`)\]]+")
FOOTNOTE = re.compile(r"[\s\[(]*[\d*†‡,;a-z–-]{1,9}[\])\s]*")
DOTS = re.compile(r"\s*(?:\[\s*)?(?:…|\.\.\.)(?:\s*\])?\s*")
NUMBER = re.compile(r"\d(?:[\d.,]*\d)?")


# ---------- small things ----------
def now_():
    return datetime.datetime.now(UTC)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def load():
    """(the page, what is wrong with it)"""
    path = os.path.join(LAB, PAGE)
    try:
        page = tomllib.loads(read(path)) if os.path.isfile(path) else {}
    except ValueError as e:
        return {}, [f"{PAGE} cannot be read: {e}"]
    wrong = [f"nobody knows the word {k}" for k in sorted(set(page) - {"look_in", "hosts", "shelf", "good_for_days"})]
    wrong += [f"{k} is a list of words" for k in ("look_in", "hosts") if not isinstance(page.get(k, []), list) or not all(isinstance(x, str) and x for x in page.get(k, []))]
    wrong += ["shelf is a folder of this project"] if not isinstance(page.get("shelf", "library"), str) or os.path.isabs(page.get("shelf", "library")) else []
    wrong += ["good_for_days is a number"] if not isinstance(page.get("good_for_days", 365), (int, float)) else []
    return page, wrong


def plain(text):
    """The text as it is compared: no marks that nobody sees, one kind of quote and dash, no word broken at the end of a line, small letters."""
    text = re.sub("[\u00ad\u200b-\u200f\u2060\ufeff]", "", unicodedata.normalize("NFKC", text))
    text = re.sub("[‘’‚‛`´′]", "'", re.sub("[“”„‟″«»]", '"', re.sub("[‐‑‒–—―−]", "-", text)))
    text = re.sub(r"(?<=[^\W\d_])-\s*(?=[^\W\d_])", "", text)         # well-known, and a word that a line has broken: the same on both sides
    return re.sub(r"\s+", " ", re.sub(r"\s*-\s*", "-", text)).strip().casefold()


def tight(text):
    """And without the spaces, for a page whose words run together. Between two digits something stays: 1 2 is not 12."""
    return re.sub(r"(?<=\d) (?=\d)", "_", text).replace(" ", "")


def mark(sentence):
    return hashlib.sha256(plain(sentence).encode()).hexdigest()[:12]


# ---------- the lines in the pages ----------
def pages(names, page):
    """The files to look at: those named, everything written inside a folder, or what the page says."""
    out = []
    for name in names or page.get("look_in", ["work/*/PLAN.md", "work/*/REPORT.md"]):
        found = sorted(glob.glob(os.path.join(LAB, name) if not names else os.path.abspath(name)))
        if names and not found:
            sys.exit(f"quotes: there is no {name}")
        for p in found:
            out += sorted(glob.glob(os.path.join(p, "**", "*.md"), recursive=True)) if os.path.isdir(p) else [p]
    return list(dict.fromkeys(out))


def quoted(text):
    """[(line, source, sentence)] of a page. The sentence is empty when a line names a source and quotes nothing from it."""
    out, spans = [], []
    for m in SAYS.finditer(text):
        out.append((text.count("\n", 0, m.start()) + 1, m["where"], " ".join((m["one"] or m["two"]).split())))
        spans.append(m.span("where"))
    for line in NAMED.finditer(text):
        for m in ADDRESS.finditer(text, line.start(), line.end()):
            if not any(a <= m.start() < b for a, b in spans):
                out.append((text.count("\n", 0, m.start()) + 1, m[0].rstrip(".,;:"), ""))
    return sorted(out)


def may_open(where, page):
    """'' when a program may open it without asking anybody, or why not."""
    if not where.startswith(("http://", "https://")):
        shelf = os.path.realpath(os.path.join(LAB, page.get("shelf", "library")))
        path = os.path.realpath(os.path.join(LAB, where))
        return "" if path.startswith(shelf + os.sep) and shelf.startswith(LAB + os.sep) else f"only files in {page.get('shelf', 'library')}/ are opened"
    try:
        u = urllib.parse.urlsplit(where)
        host, port = (u.hostname or "").lower(), u.port
    except ValueError:
        return "this is no address"
    listed = [h.lower().lstrip(".") for h in page.get("hosts", [])]
    if not any(host == h or host.endswith("." + h) for h in listed):
        return f"{host} is not on the list in {PAGE}"
    if u.username or u.password or (host not in HERE and (u.scheme != "https" or port not in (None, 443))):
        return "only plain https addresses are opened"
    return "" if len(where) <= LONGEST else f"an address of {len(where)} letters: it could carry something out of the house"


# ---------- opening ----------
class Careful(urllib.request.HTTPRedirectHandler):
    """Goes on to another address only when that one is allowed as well."""
    max_redirections = 6

    def __init__(self, page):
        self.page = page

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        no = may_open(newurl, self.page)
        if no:
            raise PermissionError(f"it sends us on, and {no}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Words(html.parser.HTMLParser):
    """What a person can read on a page. A small raised number may be a footnote in the middle of a sentence, or, behind another number, the 6 of 10^6."""
    SKIP = {"script", "style", "noscript", "template", "svg"}
    INSIDE = {"a", "abbr", "b", "bdi", "cite", "code", "em", "font", "i", "mark", "small", "span", "strong", "sub", "sup", "tt", "u", "wbr", "q", "time", "var"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.raised = [], 0, 0

    def handle_starttag(self, tag, attrs):
        self.skip += tag in self.SKIP
        self.raised += tag == "sup"
        self.out += [] if tag in self.INSIDE else [("\n", False)]

    def handle_endtag(self, tag):
        self.skip = max(0, self.skip - (tag in self.SKIP))
        self.raised = max(0, self.raised - (tag == "sup"))
        self.out += [] if tag in self.INSIDE else [("\n", False)]

    def handle_data(self, data):
        if not self.skip:
            self.out.append((data, bool(self.raised)))

    def texts(self):
        text = ""
        for t, raised in self.out:
            text += t if not raised or not FOOTNOTE.fullmatch(t) else "^" + t if text[-1:].isdigit() else ""
        return ["".join(t for t, _ in self.out), text]


def pdf_text(raw):
    """The pages of a PDF, with a mark between two of them."""
    program = shutil.which("pdftotext")
    if program:
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.pdf"), "wb") as fh:
                fh.write(raw)
            r = subprocess.run([program, "-enc", "UTF-8", "a.pdf", "-"], cwd=d, capture_output=True, timeout=SECONDS * 2, check=False)
        if r.returncode:
            raise ValueError("this PDF cannot be read")
        return r.stdout.decode("utf-8", "replace")
    try:
        import pypdf  # noqa: PLC0415
    except ImportError:
        raise ValueError("nothing here can read a PDF: brew install poppler, or pip install pypdf") from None
    import io  # noqa: PLC0415
    return "\f".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(raw)).pages)


def to_texts(raw, kind, name):
    """What was opened, as text: one version, or two."""
    if raw[:5] == b"%PDF-" or "pdf" in kind:
        return [pdf_text(raw)]
    found = re.search(r"charset=[\"']?([\w-]+)", kind) or re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", raw[:4000])
    code = found[1] if found else "utf-8"
    try:
        text = raw.decode(code if isinstance(code, str) else code.decode(), "replace")
    except LookupError:
        text = raw.decode("utf-8", "replace")
    if "html" in kind or name.endswith((".html", ".htm")) or text.lstrip()[:15].lower().startswith(("<!doctype html", "<html")):
        w = Words()
        w.feed(text)
        w.close()
        return w.texts()
    if kind and not re.search(r"text|json|xml|markdown", kind):
        raise ValueError(f"this is no text ({kind.split(';')[0]})")
    return [text]


def fetch(where, page):
    """(the texts, '') or ([], why not)"""
    try:
        if where.startswith(("http://", "https://")):
            opener = urllib.request.build_opener(Careful(page))
            opener.addheaders = [("User-Agent", "Mozilla/5.0 (compatible; quotes.py)"), ("Accept", "text/html, application/pdf, text/plain;q=0.9, */*;q=0.5")]
            with opener.open(where, timeout=SECONDS) as r:
                raw, kind, part, end = b"", (r.headers.get("Content-Type") or "").lower(), b"-", time.monotonic() + 2 * SECONDS
                while part and len(raw) <= MOST:
                    part = r.read1(1 << 20)
                    raw += part
                    if time.monotonic() > end:
                        raise TimeoutError(f"it was not here after {2 * SECONDS} seconds")
        else:
            path = os.path.join(LAB, where)
            kind = "" if not path.endswith(".pdf") else "application/pdf"
            with open(path, "rb") as fh:
                raw = fh.read(MOST + 1)
        if len(raw) > MOST:
            return [], f"it is larger than {MOST // 1_000_000} million letters"
        texts = to_texts(raw, kind, where.lower())
    except urllib.error.HTTPError as e:
        words = {401: "it asks for a password", 402: "it wants money", 403: "it lets no program in", 404: "there is no such page", 410: "the page is gone", 429: "too many have asked"}
        return [], f"{words.get(e.code, 'it answers with an error')} ({e.code})"
    except FileNotFoundError:
        return [], "there is no such file"
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        why = getattr(e, "reason", None) or e
        return [], " ".join(str(why).split())[:160] or type(e).__name__
    return (texts, "") if len(plain(texts[0]).split()) >= 20 else ([], "there is hardly any text on it: a picture, or a page that a script builds. Save it as a file, and name the file")


# ---------- looking ----------
def place(texts, sentence):
    """Where the sentence stands, word for word: 'page 4', '37 in 100', or ''."""
    parts = [plain(p) for p in DOTS.split(sentence) if p.strip()]
    for text in texts:
        leaves = [plain(x) for x in text.split("\f")]
        for change in (lambda s: s, tight):
            whole, wanted = change(" ".join(leaves)), [change(p) for p in parts]
            at = whole.find(wanted[0])
            while at >= 0:
                end = at + len(wanted[0])
                for p in wanted[1:]:
                    nxt = whole.find(p, end)
                    end = nxt + len(p) if nxt >= 0 and nxt - end < 1500 else -1
                    if end < 0:
                        break
                if end >= 0:
                    if len(leaves) > 1:
                        starts = [len(change(" ".join(leaves[:i]))) for i in range(len(leaves))]
                        return f"page {max(i for i, s in enumerate(starts) if s <= at + 1) + 1}"
                    return f"at {round(100 * at / max(1, len(whole)))} in 100 of the page"
                at = whole.find(wanted[0], at + 1)
    return ""


def nearest(texts, sentence):
    """(how much alike, the words): the piece of the page that is most like the sentence."""
    wanted, best = plain(DOTS.sub(" ", sentence)).split(), (0.0, "")
    n, known = len(wanted), set(wanted)
    for text in texts:
        words = plain(text.replace("\f", " ")).split()
        sums = list(itertools.accumulate((w in known for w in words), initial=0))
        starts = sorted(range(max(1, len(words) - n + 1)), key=lambda i: sums[min(i, len(words))] - sums[min(i + n, len(words))])[:25]      # most of its words
        for piece in (" ".join(words[i:i + size]) for i in starts for size in (n, n + n // 5 + 1)):
            alike = difflib.SequenceMatcher(None, " ".join(wanted), piece, autojunk=False).ratio()
            if alike > best[0]:
                best = (alike, piece)
    return best


def other_numbers(texts, sentence):
    """The same words with another number in them: (ours, theirs), or None."""
    wanted = plain(sentence)
    for text in texts:
        whole = plain(text.replace("\f", " "))
        m = re.search(NUMBER.pattern.join(re.escape(x) for x in NUMBER.split(wanted)), whole) if NUMBER.search(wanted) else None
        if m:
            ours, theirs = NUMBER.findall(wanted), NUMBER.findall(m[0])
            return [x for x, y in zip(ours, theirs) if x != y], [y for x, y in zip(ours, theirs) if x != y]
    return None


def judge(texts, sentence):
    """(result, place, what a person should know about it)"""
    if len(plain(sentence).split()) < FEWEST:
        return "too short", "", f"fewer than {FEWEST} words are found anywhere"
    at = place(texts, sentence)
    if at:
        return "found", at, ""
    other = other_numbers(texts, sentence)
    if other:
        return "other numbers", "", f"the sentence says {', '.join(other[0])}, and the page says {', '.join(other[1])}"
    alike, words = nearest(texts, sentence)
    return ("other words", "", f"it says: {words}") if alike >= LIKE else ("not in it", "", "")


# ---------- the list ----------
def past():
    """{(source, mark): the newest line}"""
    path = os.path.join(LAB, LIST)
    out = {}
    if os.path.isfile(path):
        for line in read(path).splitlines()[1:]:
            c = line.split("\t")
            if len(c) == len(HEAD):
                out[(c[1], c[2])] = dict(zip(HEAD, c))
    return out


def write_down(lines):
    path = os.path.join(LAB, LIST)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(("\t".join(HEAD) + "\n" if new else "") + "".join("\t".join(" ".join(str(x).split()) for x in c) + "\n" for c in lines))


def age(row):
    return (now_() - datetime.datetime.fromisoformat(row["utc"].replace("Z", "+00:00"))).total_seconds() / 86400


def state(where, sentence, page, known):
    """(does it count?, in words)"""
    if not sentence:
        return False, 'no sentence: write says "...", with the words for which you quote it'
    if len(plain(sentence).split()) < FEWEST:
        return False, f"too short: fewer than {FEWEST} words are found anywhere"
    row = known.get((where, mark(sentence)))
    no = may_open(where, page)
    if row and row["result"] == "found":
        return age(row) <= page.get("good_for_days", 365), f"found, {row['place']}" + ("" if age(row) <= page.get("good_for_days", 365) else ", but that was long ago")
    if row:
        return False, row["result"] + (f": {row['place']}" if row["place"] else "")
    return False, f"waits for the owner: {no}" if no else "nobody has opened it yet"


def lines_of(names, page):
    return [(os.path.relpath(p, LAB) if p.startswith(LAB + os.sep) else p, n, where, sentence) for p in pages(names, page) for n, where, sentence in quoted(read(p))]


def check(names, page, just_seen=None):
    known, bad, seen = past(), 0, lines_of(names, page)
    for path, n, where, sentence in seen:
        good, words = state(where, sentence, page, known)
        bad += not good
        print(f"  {'yes' if good else 'NO '} {path}:{n}  {where}" + (f'\n      "{sentence[:150]}{"…" if len(sentence) > 150 else ""}"' if sentence else "") + f"\n      {words}")
        more = (just_seen or {}).get((where, mark(sentence)))
        if more and more not in words:
            print(f"      {more}")
    if not seen:
        print("no page quotes anything from outside")
    else:
        print(f"PASS: {len(seen)} quoted, and every sentence was found in its source" if not bad else f"{bad} of {len(seen)} do not count")
    return 1 if bad else 0


def open_all(names, page, again):
    """Every address once. Machines side by side, one page after the other on the same machine. Hands back what only a person should read: the words
    that a stranger's page has in the place of the quoted ones. They go on the screen, and into no list that an agent reads."""
    known, jobs, by_host = past(), {}, {}
    for _, _, where, sentence in lines_of(names, page):
        row = known.get((where, mark(sentence)))
        old = row and (age(row) > page.get("good_for_days", 365) or (row["result"] == "cannot be opened" and (names or age(row) > 0.8)))
        if sentence and len(plain(sentence).split()) >= FEWEST and not may_open(where, page) and (again or not row or old):
            jobs.setdefault(where, {})[mark(sentence)] = sentence
    for where in jobs:
        by_host.setdefault(urllib.parse.urlsplit(where).hostname or "", []).append(where)

    def one_host(host):
        out = []
        for i, where in enumerate(by_host[host]):
            if i and host and host not in HERE:
                time.sleep(1)
            texts, why = fetch(where, page)
            stamp = hashlib.sha256(texts[0].encode()).hexdigest()[:16] if texts else "-"
            for m, sentence in jobs[where].items():
                result, at, more = ("cannot be opened", why, "") if not texts else judge(texts, sentence)
                out.append(([now_().strftime("%Y-%m-%dT%H:%M:%SZ"), where, m, result, at or (more if result == "other numbers" else ""), stamp, sentence], more))
        return out
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        done = [x for part in pool.map(one_host, by_host) for x in part]
    write_down([line for line, _ in done])
    print(f"opened {len(jobs)} sources for {len(done)} sentences")
    return {(line[1], line[2]): more for line, more in done}


def main(a):
    page, wrong = load()
    if wrong:
        print("\n".join(f"quotes: {w}" for w in wrong), file=sys.stderr)
        return 2
    if a[:1] == ["check"]:
        return check(a[1:], page)
    if a[:1] == ["open"]:
        if os.environ.get("SANDBOX_RUNTIME"):
            print("quotes: from inside the fence nobody gets out, and that is right. The clock opens what is new, or the owner does")
            return 2
        names = [x for x in a[1:] if x != "--again"]
        return check(names, page, open_all(names, page, "--again" in a))
    print(__doc__.split("why:")[0].strip())
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
