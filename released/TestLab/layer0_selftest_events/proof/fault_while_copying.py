"""Proof: a fault after the copy of a read-only home gives exit 3, FAILED, and leaves neither an edition nor an unfinished folder."""

import sys
import tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HOME / "src"), str(HOME / "tests")]

import helpers_lse  # noqa: E402
import lse_stage  # noqa: E402


def fault(base, half):
    """the real copy, its folders read-only again, then a fault"""
    copy(base, half)
    for p in [*half.rglob("*"), half]:
        if p.is_dir():
            p.chmod(0o555)
    raise OSError("planted fault")


copy = lse_stage.copy_writable
with tempfile.TemporaryDirectory() as tmp:
    home = helpers_lse.small_home(Path(tmp, "home"))
    vars(lse_stage)["copy_writable"] = fault
    code, said = helpers_lse.call("stage", "--base", home, "--edition", Path(tmp, "ed"))
    left = sorted(p.name for p in Path(tmp).iterdir())
    print(code, said.strip(), left)
    sys.exit(0 if (code, left) == (3, ["home"]) and said.startswith("FAILED") else 1)
