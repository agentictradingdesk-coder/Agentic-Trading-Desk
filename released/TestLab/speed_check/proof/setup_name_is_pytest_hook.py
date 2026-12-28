"""Proof: a module-level function named setup is run by pytest as the module's setup hook, with the module as its one
argument, so tests/test_extra_outputs.py errors at setup before any speed_check code runs. No code under src/ can change
that: the error is raised inside the test file's own helper (tmp / "planted.py" with tmp = the module)."""
import subprocess
import sys
import tempfile
from pathlib import Path

TEST = (
    "def setup(tmp):\n"
    "    return tmp / 'planted.py'\n"
    "\n"
    "\n"
    "def test_nothing_from_the_tool():\n"
    "    assert True\n"
)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "test_setup_hook.py"
        path.write_text(TEST)
        done = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(path)],
                              capture_output=True, text=True, check=False)
    out = done.stdout
    errored = "TypeError" in out and "error" in out.lower()
    print(out[-1200:])
    if errored:
        print("PROOF: a test file with only 'def setup(tmp)' and an empty test errors at setup (pytest passes the module"
              " as tmp). The 3 tests in tests/test_extra_outputs.py fail the same way whatever src/ holds; renaming the"
              " helper (e.g. make_args) is the fix, and only the tester can make it.")
        return 0
    print("NOT PROVEN: pytest did not call setup as a hook here.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
