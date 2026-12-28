"""The measure of lab owner ruling 3: the tool's own code_search on the ten real folders, only read, with its seconds, the
load, what was read, where the rows come from, the link seconds and the memory of a worker.

usage: testlab/.venv/bin/python testlab/tools/tidy_drive_paths/proof/measure_ten.py
The search starts its workers from this file, so each worker runs the tool's own code with a clock round its parts. What a
worker counted goes to a temporary folder of this run. Seconds are summed over the workers; wall seconds are the tool's.
"""
import collections
import csv
import heapq
import importlib.util
import json
import os
import resource
import sys
import tempfile
import threading
import time
import tomllib

sys.dont_write_bytecode = True
HERE = os.path.abspath(__file__)
SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), "src", "tidy_drive.py")
STATS = "MEASURE_TEN_STATS"
DRIVE = "${DATA_DRIVE}"
TEAM = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/"
RECORDS = [TEAM + x for x in ("DSK/FOLDER_LEDGER_V1.tsv", "DSK/inventory/INV_*.tsv", "DSK/trees_daily", "DSK/trees_hourly",
                              "DSK/disk_manager", "DSK/hourly_watch", "DSK/notes", "ARCH/audit/wdblack_grow_*.tsv")]
SKIPPED = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/orch1_20260817/runner"


def load_tool():
    spec = importlib.util.spec_from_file_location("tidy_drive_measured", SRC)
    if not (spec and spec.loader):
        raise SystemExit(f"cannot load {SRC}")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    vars(tool)["__file__"] = HERE                            # the workers start from this file
    return tool


class Clock:
    """What one process did, counted round the tool's own functions."""

    def __init__(self, tool, roots):
        self.seconds = collections.Counter()
        self.folders = collections.defaultdict(lambda: [0, 0, 0.0])      # top folder -> files, bytes, seconds
        self.largest = []
        self.roots = sorted(roots, key=len, reverse=True)
        self.search_file, self.list_folder, self.leads = tool.search_file, tool.CodeWalk.list_folder, tool.PathFinder.leads
        vars(tool)["search_file"] = self.timed_file
        clock = self

        def list_folder(walk, root, top):
            t = time.monotonic()
            try:
                return clock.list_folder(walk, root, top)
            finally:
                clock.seconds["list"] += time.monotonic() - t

        def leads(finder, path):
            if path in finder.links:
                return clock.leads(finder, path)
            t = time.monotonic()
            try:
                return clock.leads(finder, path)
            finally:
                clock.seconds["link"] += time.monotonic() - t
                clock.seconds["links asked"] += 1

        tool.CodeWalk.list_folder = list_folder
        tool.PathFinder.leads = leads
        self.slow, self.now, self.parts = [], None, collections.Counter()
        for holder, name in ((tool.FileSearch, "go_through"), (tool.FileSettings, "collect"), (tool.FileSearch, "look_links"),
                             (tool.FileSearch, "look")):
            setattr(holder, name, self.timed_part(getattr(holder, name), name))

    def timed_part(self, run, name):
        def timed(*args, **more):
            t = time.monotonic()
            try:
                return run(*args, **more)
            finally:
                self.parts[name + (" of the parents" if more.get("parents") else "")] += time.monotonic() - t
        return timed

    def timed_file(self, finder, root, fp, size, late):
        t = time.monotonic()
        self.now, self.parts = (fp, t), collections.Counter()
        got = self.search_file(finder, root, fp, size, late)
        self.now = None
        self.seconds.update(self.parts)
        used = resource.getrusage(resource.RUSAGE_SELF)
        self.seconds["processor, own"], self.seconds["processor, system"] = used.ru_utime, used.ru_stime
        took = time.monotonic() - t
        if self.parts["go_through"] > 5:
            self.slow.append((fp, os.path.getsize(fp), took - self.parts["go_through"], dict(self.parts)))
        self.seconds["read"] += took
        if got and not got[2] and not got[3]:
            try:
                n = os.lstat(fp).st_size
            except OSError:
                n = 0
            base = next((r for r in self.roots if fp.startswith(r + "/")), root)
            row = self.folders["/".join([base, *fp[len(base) + 1:].split("/")[:-1][:2]])]
            row[0] += 1
            row[1] += n
            row[2] += took
            heapq.heappush(self.largest, (n, fp))
            if len(self.largest) > 20:
                heapq.heappop(self.largest)
        return got

    def result(self):
        return {"seconds": self.seconds, "folders": self.folders, "largest": self.largest, "slow": self.slow, "end": time.time(),
                "memory": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def worker():
    tool = load_tool()
    facts = json.loads(os.environ[STATS])
    clock = Clock(tool, facts["roots"])
    ended = threading.Event()

    def watch():                                             # names a file that takes over 20 s, as a killed worker gives nothing
        told = None
        while not ended.wait(5):
            now = clock.now
            if now and now != told and time.monotonic() - now[1] > 20:
                told = now
                print(f"over 20 s in {now[0]}, {os.path.getsize(now[0]) / 1e6:.1f} MB", file=sys.stderr, flush=True)

    threading.Thread(target=watch, daemon=True).start()
    code = tool.cmd_search_worker()
    ended.set()
    with open(os.path.join(facts["out"], f"{os.getpid()}.json"), "w", encoding="utf-8") as fh:
        json.dump(clock.result(), fh)
    return code


def kinds_of(tool, paths, reach, files):
    """{(path, file): kind} of the files alone, judged in this process as the tool is now."""
    finder, out = tool.PathFinder(paths, reach), {}
    for fp, root in files.items():
        got = tool.search_file(finder, root, fp, tool.CODE_MAX_BYTES, lambda: False)
        out.update({(row[0], fp): row[1] for row in (got[0] if got else [])})
    return out


def say_points(paths, reach, files, texts):
    """The rows that are there only through one point: the files are judged again with that point switched off."""
    now = kinds_of(load_tool(), paths, reach, files)
    offs = {
        "ruling 1 point 1, links": lambda t: setattr(t.PathFinder, "leads", lambda *_: ""),
        "ruling 1 point 2, another working folder": lambda t: setattr(t.FileSearch, "start_of", staticmethod(lambda *_: "")),
        "ruling 3, brace lists": lambda t: vars(t).update(
            list_names=lambda *_: None, out_of_list=lambda b, a: [(b, a)], list_after=lambda b, a: (b, a)),
    }
    for what, off in offs.items():
        tool = load_tool()
        off(tool)
        then = kinds_of(tool, paths, reach, files)
        diff = {k for k in now.keys() | then.keys() if now.get(k) != then.get(k)}
        print(f"rows that {what} changes: {len(diff)}")
        for p in paths:
            mine = sorted(k[1] for k in diff if k[0] == p)
            if mine:
                print(f"  {p}: {len(mine)} ({collections.Counter((then.get((p, f)), now.get((p, f))) for f in mine)}), first {mine[:3]}")
    slash = [k for k, text in texts.items() if any(a == "\\" and not b.isalnum() for a, b in zip(text, text[1:], strict=False))]
    print(f"rows with a backslash before a sign in their line (ruling 1 point 3, at most): {len(slash)}")


def main():
    tool = load_tool()
    lab = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))))
    with open(os.path.join(lab, "team.toml"), "rb") as fh:
        s = tomllib.load(fh)["tidy_drive"]
    s.update(reader_skip_records=RECORDS, code_skip_paths=[SKIPPED], code_search_workers=8)
    with open(os.path.join(lab, "approved", "tidy", "YES_testlab_20261213T060521Z_groupA.tsv"), encoding="utf-8") as fh:
        paths = [r["path"] for r in csv.DictReader((x for x in fh if x.strip() and not x.startswith("#")), delimiter="\t")]
    roots = [str(r).rstrip("/") for r in s["code_roots"]]
    for r in [*roots, *paths]:
        try:
            os.listdir(r)
        except OSError as e:
            print(f"cannot open {r}: {e}")
    with tempfile.TemporaryDirectory() as out:
        os.environ[STATS] = json.dumps({"out": out, "roots": roots})
        clock = Clock(tool, roots)
        before, began = os.getloadavg(), time.time()
        listed = tool.WalkShare.listed
        walk_end = [0.0]

        def last_listed(share, got):
            listed(share, got)
            walk_end[0] = time.time()

        tool.WalkShare.listed = last_listed
        found, unknown, last = tool.code_search(paths, s)
        print(f"load before {before}, after {os.getloadavg()}; last line: {last!r}; unknown: {unknown}")
        parts = [clock.result()]
        for name in sorted(os.listdir(out)):
            with open(os.path.join(out, name), encoding="utf-8") as fh:
                parts.append(json.load(fh))
    print(f"workers that gave their counts: {len(parts) - 1}; the walk ended at {walk_end[0] - began:.1f} s, the workers at",
          [round(p["end"] - began, 1) for p in parts[1:]])
    print("files with a second reading over 5 s: MB, seconds of the first reading, seconds of each part")
    for fp, size, first, by in sorted((x for p in parts for x in p["slow"]), key=lambda x: -x[3]["go_through"]):
        print(f"  {size / 1e6:9.1f}  {first:6.1f}  { {k: round(v, 1) for k, v in by.items()} }  {fp}")
    seconds, folders = collections.Counter(), collections.defaultdict(lambda: [0, 0, 0.0])
    for part in parts:
        seconds.update(part["seconds"])
        for d, row in part["folders"].items():
            folders[d] = [a + b for a, b in zip(folders[d], row, strict=True)]
    print("seconds summed over the workers:", {k: round(v, 1) for k, v in seconds.items()})
    print(f"files read {sum(r[0] for r in folders.values())}, bytes {sum(r[1] for r in folders.values())}")
    print(f"highest memory of a worker: {max((p['memory'] for p in parts[1:]), default=0) / 1e6:.0f} MB")
    print("20 largest files:")
    for n, fp in heapq.nlargest(20, (tuple(x) for p in parts for x in p["largest"])):
        print(f"  {n / 1e6:9.1f} MB  {fp}")
    print("top folders (root and two names), by seconds, the first 40: GB, files, seconds")
    for d, (n, size, took) in sorted(folders.items(), key=lambda x: -x[1][2])[:40]:
        print(f"  {size / 1e9:7.2f}  {n:7d}  {took:7.1f}  {d}")
    files, texts = {}, {}
    for p in paths:
        got = collections.Counter(r.kind for r in found.get(p, []))
        print(f"{p}: {dict(got)}")
        for r in found.get(p, []):
            files[str(r)] = next(x for x in roots if str(r).startswith(x + "/"))
            texts[p, str(r)] = r.text
    say_points(paths, [str(r).rstrip("/") or "/" for r in s.get("reach", [])], files, texts)
    return 0


if __name__ == "__main__":
    sys.exit(worker() if sys.argv[1:] == ["search-worker"] else main())
