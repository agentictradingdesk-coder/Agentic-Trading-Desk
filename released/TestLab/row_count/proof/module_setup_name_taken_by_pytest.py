"""Proof: a test module with a module-level function named `setup` that takes more than one argument errors every test.

The locked tests/test_row_count.py defines `def setup(tmp, cols, schema=None)` as a helper. This pytest (nose-style
support) takes a module-level `setup` as the module's setup and calls it with the module as its one argument, so
every test errors with "setup() missing 1 required positional argument: 'cols'" before row_count is ever imported.
This proof builds a module with the same helper and a test that imports nothing of the tool, runs pytest on it, and
prints the result: the error comes with no tool code at all, so no code under src/ can make the locked tests pass.
Fix in the test (the tester's): rename the helper, for example to make_table_and_out.
"""
import os
import subprocess
import sys
import tempfile

MODULE = '''
def setup(tmp, cols, schema=None):
    return tmp, cols


def test_needs_no_tool():
    assert True
'''


def main():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "test_setup_name.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(MODULE)
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", path],
                              capture_output=True, text=True, timeout=120, check=False)
    text = done.stdout + done.stderr
    taken = "missing 1 required positional argument: 'cols'" in text
    print("pytest exit code:", done.returncode)
    print("test that uses no tool code errors on the module-level setup helper:", taken)
    if taken:
        print("WHY: pytest calls a module-level function named setup as the module setup, with the module as its one")
        print("argument. tests/test_row_count.py names its helper setup(tmp, cols, schema=None), so all 19 tests error")
        print("before row_count is imported. No code under src/ can change that; the helper needs another name.")
    return 0 if taken else 1


if __name__ == "__main__":
    sys.exit(main())
