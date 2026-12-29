#!/usr/bin/env python3
"""Which of the lab's tools can show on your computer that they work? This runs their own tests.

usage: python3 tools/building/try_released.py            every tool of released/RUNS_ANYWHERE.toml, four at a time; about two minutes
       python3 tools/building/try_released.py <name> ... only these
       python3 tools/building/try_released.py list       which ones there are, and what each one is tested with
first: python3 -m pip install -r released/requirements_tests.txt      (better in an environment of its own: python3 -m venv)
why: book chapter 8
Most released tools read the lab's own data, which is not here, and so do their tests. The tools on that page bring everything they need.
Each one is tested in a copy that is removed afterwards, with its neighbours beside it, because some tools call another one. Tests that
ask for the lab's real data are left out, and the line says how many. Plugins of pytest that lie in your Python stay out: an old one would
stop every test before it begins. Some tests measure the time, and a computer that does four things at once is slow. So a tool that falls is
tried once more by itself at the end, and both answers are printed. exit 1 when a tool falls that second time too. A test that needs a
place that your computer does not have (a Mac has no /proc) is not run: that tool waits, and it is not counted as right. A test that can only
be right on a Mac is left out on every other computer, and the line says so.
"""
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
try:
    import tomllib
except ModuleNotFoundError:
    sys.exit("This needs Python 3.11 or newer, and this is " + sys.version.split()[0])

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
RELEASED = os.path.join(ROOT, "released")
MINUTES = 5
PACKAGES = "numpy pandas pyarrow.parquet pyarrow.compute scipy.stats zstandard hypothesis pytest".split()


def warm_up():
    """Import the packages once in the ordinary way, so that Python keeps them compiled. pip does that when it installs them, uv does not, and
    then every one of the thousand small starts of these tests would compile them again."""
    r = subprocess.run([sys.executable, "-c", "import " + ", ".join(PACKAGES)], capture_output=True, text=True, check=False,
                       env={k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"})
    if r.returncode:
        sys.exit(f"{r.stderr.strip().splitlines()[-1]}\nfirst: {sys.executable} -m pip install -r released/requirements_tests.txt")


def tools():
    with open(os.path.join(RELEASED, "RUNS_ANYWHERE.toml"), "rb") as fh:
        return tomllib.load(fh)["tool"]


def room(home):
    """A copy of the tool in a folder of its own, and a link to every other tool of its area beside it."""
    d = tempfile.mkdtemp(prefix="try_released_")
    area, name = home.split("/")
    os.makedirs(os.path.join(d, area))
    for other in os.listdir(os.path.join(RELEASED, area)):
        if other != name:
            os.symlink(os.path.join(RELEASED, area, other), os.path.join(d, area, other))
    shutil.copytree(os.path.join(RELEASED, home), os.path.join(d, home), symlinks=True)
    return d, os.path.join(d, home)


def try_one(tool):
    """(passed?, one line, everything it said)"""
    begin = time.monotonic()
    d, home = room(tool["home"])
    said, good = "", True
    only_mac = [] if sys.platform == "darwin" else tool.get("only_on_a_mac", [])
    try:
        for command in tool["commands"]:
            words = [w.replace("{python}", sys.executable).replace("{new}", os.path.join(d, "new")) for w in command]
            words += [w for t in only_mac for w in ("--deselect", t)]
            try:
                r = subprocess.run(words, cwd=os.path.join(home, tool.get("in", "")), capture_output=True, text=True, errors="replace", timeout=MINUTES * 60, check=False,
                                   env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"))
                said += r.stdout + r.stderr
                good = good and r.returncode == 0
            except subprocess.TimeoutExpired:
                said, good = said + f"\nit was not finished after {MINUTES} minutes\n", False
    finally:
        shutil.rmtree(d, ignore_errors=True)
    found = re.findall(tool.get("counts", r"(\d+) passed"), said)
    n = sum(map(int, found))
    left_out = max(0, sum(map(int, re.findall(r"(\d+) deselected", said))) - len(only_mac))
    line = f"{tool['home'].split('/')[1]:<24} {n:>4} tests" + (f", {left_out} left out: {'it reads' if left_out == 1 else 'they read'} the lab's data" if left_out else "") + (
        f", {len(only_mac)} left out: only a Mac can answer {'it' if len(only_mac) == 1 else 'them'}" if only_mac else "")
    return good and n > 0, n, f"{line} ({time.monotonic() - begin:.0f} s)", said


def main(names):
    every = tools()
    if names == ["list"]:
        print("\n".join(f"{t['home']:<34} {' '.join(t['commands'][0])}" for t in every))
        return 0
    wanted = [t for t in every if not names or t["home"].split("/")[1] in names]
    strange = [n for n in names if n not in [t["home"].split("/")[1] for t in every]]
    if strange:
        sys.exit(f"not on the page released/RUNS_ANYWHERE.toml: {', '.join(strange)}")
    waiting = [t for t in wanted if t.get("needs") and not os.path.exists(t["needs"])]
    for t in waiting:
        print(f"WAIT  {t['home'].split('/')[1]:<24} its test looks into {t['needs']}, which this computer does not have")
    wanted = [t for t in wanted if t not in waiting]
    if not wanted:
        return 0
    warm_up()
    bad = count = 0
    again = []
    with concurrent.futures.ThreadPoolExecutor(max(1, min(4, os.cpu_count() or 1))) as pool:
        for tool, (good, n, line, said) in zip(wanted, pool.map(try_one, wanted)):
            if good:
                print("PASS  " + line, flush=True)
                count += n
            else:
                fell = re.findall(r"^FAILED (\S+)", said, re.M)
                print(f"AGAIN {line}" + (f": {', '.join(fell[:3])}" if fell else ""), flush=True)
                again.append(tool)
    for tool in again:
        good, n, line, said = try_one(tool)
        print(("PASS  " if good else "FAIL  ") + line + ", by itself", flush=True)
        count += n
        if not good:
            bad += 1
            print("      " + "\n      ".join(said.strip().split("\n")[-25:]))
    print((f"{bad} of {len(wanted)} tools FAIL" if bad else f"all PASS: {len(wanted)} tools, {count} tests") + (f"; {len(waiting)} waiting" if waiting else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
