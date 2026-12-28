"""Dispute proof (builder2, B7): the base of this edition is the live tools/disk/tidy_drive.py (ARCHITECTURE 8.3,
ASK.md l.894-948), which carries tidy_drive_holes' R16 rule: a path is UNKNOWN when the search read no code file outside
it ("no code searched for this path"). The tests' planted lab (Lab of tidy_drive_notes_only, via tidy_drive_readers'
run_in) has an EMPTY code root, so every keep = notes row is refused UNKNOWN on the live base, whatever cmd_release does.
One harmless code file in the code root and the same path is answered (no reader, not UNKNOWN): the fixture, not the
tool, is behind the 28 failures. The tester's TODAY module is tidy_drive_readers' src, not the live file."""
import hashlib
import importlib.util
import os
import shutil
import sys
import tempfile


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha16(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def main():
    home = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    lab = os.path.dirname(os.path.dirname(os.path.dirname(home)))
    live = os.path.join(lab, "tools", "disk", "tidy_drive.py")
    holes = os.path.join(lab, "testlab", "tools", "tidy_drive_holes", "src", "tidy_drive.py")
    readers = os.path.join(lab, "testlab", "tools", "tidy_drive_readers", "src", "tidy_drive.py")
    for p in (live, holes, readers):
        with open(p, encoding="utf-8") as fh:
            has = "no code searched for this path" in fh.read()
        print(f"{os.path.relpath(p, lab)} sha16 {sha16(p)}: has the 'no code searched' UNKNOWN rule: {has}")
    mod = load(os.path.join(home, "src", "tidy_drive.py"), "release_keep_src")
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="proof_empty_root_"))
    try:
        code = os.path.join(tmp, "code")
        target = os.path.join(tmp, "drive", "rel", "F1")
        os.makedirs(code)
        os.makedirs(target)
        s = {"code_roots": [code]}
        found, unknown, _ = mod.code_search([target], s)
        print(f"empty code root (the tests' Lab): found={found} unknown={unknown}")
        with open(os.path.join(code, "other.py"), "w", encoding="utf-8") as fh:
            fh.write("X = 1\n")
        found2, unknown2, _ = mod.code_search([target], s)
        print(f"one unrelated .py in the code root: found={found2} unknown={unknown2}")
    finally:
        shutil.rmtree(tmp)
    ok = bool(unknown) and not unknown2
    print("PROOF:", "the empty planted code root makes every keep = notes row UNKNOWN on the live base; "
          "a fixture with one code file in its code root is answered" if ok else "not shown")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
