"""Print the sha256 of the old program and every line in which src/ differs from it. Reads two files, writes nothing."""
import difflib
import hashlib
import sys
from pathlib import Path

OLD = Path("${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts/feed_v2_cycle_v1.py")
NEW = Path(__file__).resolve().parents[1] / "src" / "feed_v2_cycle_v1.py"
WANT = "7948c9e09f713caa"


def main() -> int:
    old = OLD.read_bytes()
    sha = hashlib.sha256(old).hexdigest()
    print("old sha256", sha, "as in the design:", sha.startswith(WANT))
    if not NEW.is_file():
        print("no new file yet")
        return 0
    new = NEW.read_bytes()
    print("new sha256", hashlib.sha256(new).hexdigest())
    before = old.decode("utf-8").splitlines(keepends=True)
    after = new.decode("utf-8").splitlines(keepends=True)
    for line in difflib.unified_diff(before, after, "old", "new", n=0):
        print(repr(line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
