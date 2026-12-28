"""Read only: the sha256 of the live tools/disk/tidy_drive.py, and every line in which src/tidy_drive.py differs from it."""
import difflib
import hashlib
import pathlib

HOME = pathlib.Path(__file__).resolve().parents[1]
BASE = HOME.parents[2] / "tools" / "disk" / "tidy_drive.py"

raw = BASE.read_bytes()
print(f"live file sha256 {hashlib.sha256(raw).hexdigest()}, {len(raw)} bytes")
old = raw.decode("utf-8").splitlines()
new = (HOME / "src" / "tidy_drive.py").read_text(encoding="utf-8").splitlines()
for line in difflib.unified_diff(old, new, "live", "src", n=0, lineterm=""):
    if line.startswith(("-", "@@")):          # what the base loses, and where; the added lines are in src/
        print(line)
