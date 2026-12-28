"""Proof: the B7 check refuses cutoff for "test file added after the lock", but the two files are the tester's own T3 extras.

The keeper's round-2 send-back (message 20261207T221438Z_keeper_b75e6b) names them: "Extra tests added in
test_extra_findings_rows.py and test_extra_plant_every_cut.py". The builder cannot add a file to the lock, nor remove a test,
so no code can clear this refusal: the lock snapshot has to take them in (a keeper fault, as doc_check B7 round 2).
"""
from pathlib import Path

TESTS = Path(__file__).resolve().parent.parent / "tests"
NAMES = ("test_extra_findings_rows.py", "test_extra_plant_every_cut.py")


def main() -> None:
    for name in NAMES:
        path = TESTS / name
        first = path.read_text().splitlines()[0] if path.is_file() else "(missing)"
        print(f"{name}: exists={path.is_file()} first line: {first}")
    print("Both are the tester's T3 extras (their first lines say T3 extra), named in the keeper's send-back.")
    print("The B7 check refuses them as added after the lock; no code change can make the lock hold them.")


if __name__ == "__main__":
    main()
