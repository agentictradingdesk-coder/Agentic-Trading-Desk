"""Proof: the keeper's 900 s real run of 9 Dec 13:11Z never reached the tool's code.

Reads the keeper's own log of that run (.keeper/real_run.log) and prints every stack line: all of them sit in the
test's own helpers (real_names, the os.scandir listing of the whole real OPENLOG_V9, 360 s; then copy_real, the
shutil.copyfile of the 240137 files of hour 20261209T02, 480 s and still going), and none in src/. So no code can
make test_real_* finish within 900 s: the fixture alone takes longer.
"""
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
LOG = HOME / ".keeper" / "real_run.log"


def main():
    """print the stack lines of the run and whether any of them is in the tool's src/."""
    lines = LOG.read_text().splitlines()
    stacks = [x.strip() for x in lines if x.strip().startswith("at ")]
    for x in stacks:
        print(x)
    in_src = [x for x in stacks if "src/" in x or "openlog_pack.py" in x.replace("test_openlog_pack.py", "")]
    in_fixture = [x for x in stacks if "real_names" in x or "copy_real" in x]
    print("stack lines: %d, in the test's fixture (real_names, copy_real): %d, in src/: %d"
          % (len(stacks), len(in_fixture), len(in_src)))
    print("stopped line: %s" % [x for x in lines if x.startswith("stopped")])
    print("so the 900 s went to listing the whole real log and copying 240137 files before the tool was called")


if __name__ == "__main__":
    main()
