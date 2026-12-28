"""Proof: test_real_registers asks for a path no receipt can hold.

The strategy_receipt library stores os.path.realpath of every input. The test's METRICS_V2 goes through the link
register/current, so its typed path is never in a receipt, whatever the tool passes. The sibling test
test_known_receipt_of_premium compares with os.path.realpath, and passes.
Exit 0 when the proof holds, 1 when it does not.
"""
import os
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
TEST = HOME / "tests" / "test_reading_finder.py"
LIB = HOME.parent / "strategy_receipt" / "src" / "strategy_receipt.py"


def typed_path(text: str) -> str:
    """The test's METRICS_V2 literal."""
    line = next(x for x in text.split("\n") if x.startswith("METRICS_V2 = "))
    return line.split('"')[1]


def main() -> int:
    test = TEST.read_text(encoding="utf-8")
    lib = LIB.read_text(encoding="utf-8")
    typed = typed_path(test)
    real = os.path.realpath(typed)
    body = test[test.index("def test_real_registers"):]
    unresolved = "{METRICS_V1, METRICS_V2, METRIC_TRAPS_V3} <= {r[\"path\"]" in body
    resolves = "real = os.path.realpath(path)" in lib and 'self.add("input", role, path=real' in lib
    sibling = "sorted(os.path.realpath(p) for p in paths)" in test
    print(f"the test's METRICS_V2:          {typed}")
    print(f"what a receipt always holds:    {real}")
    print(f"the two differ:                 {typed != real}")
    print(f"the library stores realpath:    {resolves}")
    print(f"the test compares the typed one: {unresolved}")
    print(f"the sibling test uses realpath: {sibling}")
    print("fix: compare with {os.path.realpath(p) for p in (METRICS_V1, METRICS_V2, METRIC_TRAPS_V3)}")
    return 0 if typed != real and resolves and unresolved and sibling else 1


if __name__ == "__main__":
    sys.exit(main())
