"""T3 extra tests (tester, 2026-12-13): lab owner rulings 5 and 6, the memory of a search does not grow with a file's size.

A process's highest memory varies by over 20 MB from run to run on the same file (ops/tester/20261213T114830Z_inbox.md), so
it has only the ruled ceiling. That nothing grows is proven by counting what Python itself holds (tracemalloc).
"""
import json
import os
import subprocess
import sys
import tracemalloc

from helpers_tdp import T, need, sha16, write

LOOK = "/zz/drive/lab/look"
LINES = "n = f(1)\nopen('/zz/other/x.npy')  # filler 0123456789\nif n == 2:\n    m = os.path.join(n, 'see')\n"
UNIT = 2**20 if sys.platform == "darwin" else 2**10                     # ru_maxrss: bytes on a Mac, KB elsewhere
WINDOW = 100_000                                                        # ruling 6: bytes of a window in the growth case
GROWTH = 1_000_000                                                      # ruling 6: 1.0 MB


def planted(tmp_path, size):
    """A file of at least size bytes, its setting at the top and the place that needs it at the end; its right answer."""
    text = 'B = "/zz/drive/lab"\n' + LINES * (size // len(LINES) + 1) + 'P = B + "/look"\n'
    fp = write(tmp_path / f"f{size}.py", text)
    return fp, [[[LOOK, "READER", text.count("\n"), 'P = B + "/look"']], sha16(fp), "", False]


def worker_peak_mb(fp):
    """The highest memory in MB of one search-worker process that reads this file alone, and its answer."""
    facts = {"paths": [LOOK], "reach": [], "size": T.CODE_MAX_BYTES, "walk": T.CodeWalk([], {}, [LOOK], lambda: False).facts()}
    proc = subprocess.Popen([sys.executable, "-B", os.path.abspath(T.__file__), "search-worker"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    assert proc.stdin and proc.stdout
    proc.stdin.write(json.dumps(facts) + "\n" + json.dumps([[os.path.dirname(fp), fp]]) + "\n")
    proc.stdin.close()
    answer = json.loads(proc.stdout.readline())
    proc.stdout.close()
    _, status, used = os.wait4(proc.pid, 0)
    proc.returncode = os.waitstatus_to_exitcode(status)
    assert proc.returncode == 0
    return used.ru_maxrss / UNIT, answer


def held_peaks(tmp_path):
    """The most bytes Python held while it searched the 0.5 MB file and the 3 MB file, each answer checked."""
    files = [planted(tmp_path, size) for size in (500_000, 3_000_000)]
    T.search_file(T.PathFinder([LOOK], []), str(tmp_path), files[0][0], WINDOW, lambda: False)   # what is built only once
    peaks = []
    for fp, right in files:
        finder = T.PathFinder([LOOK], [])
        tracemalloc.start()
        try:
            answer = T.search_file(finder, str(tmp_path), fp, WINDOW, lambda: False)
            peaks.append(tracemalloc.get_traced_memory()[1])
        finally:
            tracemalloc.stop()
        assert answer == right
    print("held by Python, peak bytes, 0.5 MB and 3 MB file:", peaks)
    return peaks


def test_extra_worker_memory_stays_under_the_ceiling(tmp_path):
    need()
    peaks = []
    for mb in (4, 24):
        fp, right = planted(tmp_path, mb * 1_000_000)
        peak, answer = worker_peak_mb(fp)
        assert answer == [right]
        peaks.append(round(peak, 1))
    print("worker peak MB, 4 MB and 24 MB file:", peaks)
    assert max(peaks) < 200, peaks


def test_extra_what_a_search_holds_does_not_grow_with_the_file(tmp_path):
    need()
    small, large = held_peaks(tmp_path)
    assert large - small <= GROWTH, (small, large)


def test_extra_the_growth_case_sees_a_search_that_keeps_the_text(tmp_path, monkeypatch):
    need()
    real, kept = T.windows, []

    def keeping(fh, size, late):
        for w in real(fh, size, late):
            kept.append(w.buf)
            yield w

    monkeypatch.setattr(T, "windows", keeping)
    small, large = held_peaks(tmp_path)
    assert large - small > GROWTH, (small, large)
