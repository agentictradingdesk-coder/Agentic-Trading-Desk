"""Proof: test_real_incident_ratios_c1 (gdelt 3.0, swap 1.3) and test_real_recount_equals cannot both pass.

The contract (answers.toml output_row) and test_real_recount_equals take seconds and ref_seconds from the .status
file seconds= and want ratio within 0.05 of seconds / ref_seconds. The real 6 Dec status files hold gdelt 64 s and
swap 74 s, so the ratios are 201/64 = 3.1 and 104/74 = 1.4. The incident table's 3.0 and 1.3 come from 6 Dec LOG.txt
FILED-to-OK times (67 s and 78 s), a different quantity. Run: testlab/.venv/bin/python -B proof/<this file>.
"""
import sys
from pathlib import Path

RUNNER = Path("${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner/Q_V7/logs")
CASES = {  # step: (7 Dec status file, 6 Dec status file, the incident table's ratio)
    "gdelt": ("20274334_judge_LAYERS_gdelt_20261207", "20274313_judge_LAYERS_gdelt_20261206", 3.0),
    "swap": ("20274335_judge_LAYERS_swap_20261207", "20274314_judge_LAYERS_swap_20261206", 1.3),
}


def seconds(name):
    """The seconds= value of a real .status file."""
    for line in (RUNNER / f"{name}.status").read_text().splitlines():
        if line.startswith("seconds="):
            return int(line.split("=", 1)[1])
    raise SystemExit(f"{name}: no seconds= line")


def main():
    """Print each step's status-file ratio beside the incident table's ratio and how many steps clash; exit 0."""
    clash = 0
    for step, (day, ref, want) in CASES.items():
        s, r = seconds(day), seconds(ref)
        got = round(s / r, 1)
        far = abs(want - s / r) > 0.05
        clash += far
        print(f"{step}: status seconds {s} / ref status seconds {r} = {s / r:.3f} -> {got}; incident table {want}; "
              f"recount test allows only within 0.05 of {s / r:.3f}: {'CLASH' if far or got != want else 'ok'}")
    print("test_real_recount_equals forces ref_seconds = status seconds= and ratio near seconds/ref; "
          "test_real_incident_ratios_c1 asks the LOG.txt-based incident ratios; no code satisfies both.")
    print(f"steps that clash: {clash} of {len(CASES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
