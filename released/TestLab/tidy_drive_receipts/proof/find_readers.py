"""Read only: which code files under team.toml's code_roots name a PURGE receipt (ASK.md, Hazards).

usage: find_readers.py <shard> <shards>    the folders two levels below the roots are dealt out over the shards, so that
                                           several runs side by side cover all roots; each stops after 55 s and says so.
Same roots and skipped folders as the tool's own code search. Files last changed before 1 Nov 2026 are counted but not
read: tools/disk/tidy_drive.py and its receipts are younger. Copies of tidy_drive.py, the tests of its editions and
run_tests.py are only counted: the request names them."""
import os
import pathlib
import re
import sys
import time
import zlib

HOME = pathlib.Path(__file__).resolve().parents[1]
LAB = HOME.parents[2]
sys.path.insert(0, str(HOME / "src"))
import tidy_drive  # noqa: E402

END = time.monotonic() + 55
SINCE = 1793491200                          # 1 Nov 2026 00:00 UTC
CODE = (".py", ".sh", ".toml", ".ipynb", ".mjs", ".js", ".plist")
NAMES_IT = re.compile(rb"PURGE_(?!NOW)[^\n]{0,60}?\.tsv|[\"']PURGE_[\"'{]|PURGE_\*")
KNOWN = re.compile(r"/tidy_drive\.py$|/run_tests\.py$|/testlab/tools/tidy_drive_")
shard, shards = int(sys.argv[1]), int(sys.argv[2])
s = tidy_drive.settings(str(LAB))
roots = sorted({str(r).rstrip("/") for r in s.get("code_roots", [])})
skips = [str(x) for x in s.get("code_skip", tidy_drive.CODE_SKIP)]
count = dict.fromkeys(("read", "older", "links or other", "over 20 MB", "unreadable", "known"), 0)
hits, cut = {}, ""


def mine(d, root):
    """Is the folder this shard's: dealt by its first two names below the root."""
    top = "/".join(d[len(root):].strip("/").split("/")[:2])
    return zlib.crc32(top.encode()) % shards == shard


for root in roots:
    for d, dirs, fs in os.walk(root):
        if time.monotonic() > END:
            cut = cut or d
            break
        dirs[:] = [x for x in dirs if not tidy_drive.skip_dir(x, skips) and os.path.join(d, x) not in roots]
        if d[len(root):].count("/") >= 2 and not mine(d, root):
            dirs[:] = []
            continue
        if not mine(d, root):
            continue
        for f in fs:
            if not f.lower().endswith(CODE):
                continue
            p = os.path.join(d, f)
            try:
                st = os.lstat(p)
                if not os.path.isfile(p) or os.path.islink(p):
                    count["links or other"] += 1
                elif st.st_mtime < SINCE:
                    count["older"] += 1
                elif st.st_size > 20_000_000:
                    count["over 20 MB"] += 1
                else:
                    with open(p, "rb") as fh:
                        raw = fh.read()
                    count["read"] += 1
                    if b"PURGE_" in raw and NAMES_IT.search(raw):
                        if KNOWN.search(p):
                            count["known"] += 1
                        else:
                            i, x = next((i, x) for i, x in enumerate(raw.split(b"\n"), 1) if NAMES_IT.search(x))
                            key = (f, x.strip()[:130].decode("utf-8", "replace"))
                            hits.setdefault(key, []).append(f"{p}:{i}")
            except OSError:
                count["unreadable"] += 1
print(f"shard {shard} of {shards}, {len(roots)} roots, {'CUT SHORT at ' + cut if cut else 'whole'}: {count}")
for (f, line), where in sorted(hits.items()):
    print(f"{f} ({len(where)} files, first {where[0]}): {line}")
