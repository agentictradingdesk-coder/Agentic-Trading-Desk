"""Planted FAST worlds and tool runs for the live_watch_v1_2_6 tests (tester2, T2).

Planted lines copy the real line form of ${HOME_DIR}/volat_store/live_watch/FAST_20261215.tsv (00:00:27Z):
"<YYYY-MM-DDTHH:MM:SSZ>\t<level %-5s> fast <name>: newest as_of ..: age .., cells N of M (..; binary) <path>".
"""
import calendar
import os
import re
import subprocess
import sys
import time

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(HOME, "src", "lw_fast_v4.py")
STORE = "${HOME_DIR}/volat_store/live_watch"
NAMES = ("live_layer_export", "live_inputs_main", "live_inputs_coin", "live_inputs_ctxm")
FILL = re.compile(r"; fill (\d+) of (\d+) = (\d+\.\d\d) of usual (\d\.\d{3})( \(fixed: [^)]*\))?")
D0 = calendar.timegm((2026, 12, 10, 0, 0, 0))
DAY = "20261210"


def stamp(t):
    """YYYY-MM-DDTHH:MM:SSZ of epoch seconds t."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def day_of(t):
    """YYYYMMDD of the UTC day t is written in (the check's own clock)."""
    return time.strftime("%Y%m%d", time.gmtime(t))


def line(t, name, n, m, level=None):
    """One stored FAST line; n None gives the binary 'no row' RED line, which has no cells count."""
    path = "/planted/export/day=%s/export_%s.r20261210T000000_1.last.json" % (day_of(t), time.strftime("%H", time.gmtime(t)))
    if n is None:
        why = "no row of any code in the newest binary part"
        level = level or "RED"
    else:
        why = ("newest as_of %s: age 30 s, lag p50 1.0 s max 1.0 s, cells %d of %d (lag AMBER over 30 s, RED over 120 s;"
               " age + 60 s; binary)" % (time.strftime("%H:%M:00Z", time.gmtime(t)), n, m))
        level = level or "GREEN"
    return "%s\t%-5s fast %s: %s %s\n" % (stamp(t), level, name, why, path)


def write_world(out, rows):
    """Write rows (t, name, n, m[, level]) as FAST_<day>.tsv files under out, by time; returns the lines by day."""
    os.makedirs(out, exist_ok=True)
    by_day = {}
    for r in sorted(rows, key=lambda x: x[0]):
        by_day.setdefault(day_of(r[0]), []).append(line(*r))
    for d, lines in by_day.items():
        with open(os.path.join(out, "FAST_%s.tsv" % d), "a") as fh:
            fh.writelines(lines)
    return by_day


def write_settings(path, out, fast=None, **fill):
    """A V1_2_5 settings file plus FILL_* keys (given as FILL_AMBER='0.9' and so on)."""
    items = fast if fast is not None else ";".join("%s|/planted/root/%s||30|120" % (n, n) for n in NAMES)
    keys = ["OUT=%s" % out, "FAST=%s" % items, "NOTIFY=", "RESTART_AFTER=0"]
    keys += ["%s=%s" % (k, v) for k, v in fill.items()]
    with open(path, "w") as fh:
        fh.write("\n".join(keys) + "\n")
    return path


def run(args, timeout=300):
    """Run the tool with python3 -B; the CompletedProcess."""
    return subprocess.run([sys.executable, "-B", TOOL, *args], capture_output=True, text=True, timeout=timeout)


def replay(tmp, out, day, tag="r", **fill):
    """Replay day from out with FILL_* settings; (process, out tsv lines)."""
    env = write_settings(os.path.join(tmp, "settings_%s.env" % tag), out, **fill)
    dest = os.path.join(tmp, "replay_%s.tsv" % tag)
    proc = run(["--replay", env, day, dest])
    lines = []
    if os.path.exists(dest):
        with open(dest) as fh:
            lines = [ln for ln in fh if ln.strip()]
    return proc, lines


def split(ln):
    """(stamp, level, name, rest) of an output line; rest is field 2 after the level word."""
    st, field = ln.rstrip("\n").split("\t", 1)
    level, rest = field.split(None, 1)
    return st, level, rest.split(" ", 1)[1].split(":", 1)[0], rest


def levels(lines):
    """{(stamp, name): level} of output lines."""
    return {(s[0], s[2]): s[1] for s in map(split, lines)}


def snapshot(folder):
    """{name: bytes} of every file in folder."""
    out = {}
    for n in sorted(os.listdir(folder)):
        with open(os.path.join(folder, n), "rb") as fh:
            out[n] = fh.read()
    return out
