"""B7 (builder2): copy the live tools/disk/tidy_drive.py into src/ as the edition's base, and print the sha16 of the base and
of the older editions' src files (ARCHITECTURE 8.3 asks for the base's sha16)."""
import hashlib
import os
import shutil
import sys


def sha16(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def main():
    home = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    lab = os.path.dirname(os.path.dirname(os.path.dirname(home)))
    base = os.path.join(lab, "tools", "disk", "tidy_drive.py")
    dst = os.path.join(home, "src", "tidy_drive.py")
    for name in ("tidy_drive_readers", "tidy_drive_readers_v1_1", "tidy_drive_notes_only", "tidy_drive_paths",
                 "tidy_drive_holes"):
        p = os.path.join(lab, "testlab", "tools", name, "src", "tidy_drive.py")
        print(name, sha16(p) if os.path.isfile(p) else "missing")
    print("live", sha16(base))
    if "--copy" in sys.argv:
        if os.path.exists(dst):
            print("src/tidy_drive.py already there, not copied")
            return 1
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(base, dst)
        print("copied", sha16(dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
