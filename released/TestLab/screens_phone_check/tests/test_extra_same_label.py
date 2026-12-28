"""T3 extra test (tester5, 2026-12-11): the line at which one label drawn twice counts as one label.

ARCHITECTURE.md 6.3, OVERLAP: "one label drawn twice in one place (same text, share 95 % or more) is one label". So the same
word at exactly 95 % is no OVERLAP row, and at 94 % it is one. No line of the request or of a ruling gives this number.
It uses the stand-in page elements of test_extra_t3_pagecode.py (no browser, no port), whose boxes are exact numbers.
"""
import json
import subprocess

import pytest

from test_extra_t3_pagecode import EXPORTS, HARNESS
from test_screens_phone_check import NODE, TOOL

CASES = r"""
const S = {
  same_word_95: () => ov(label("a", 0, 0), label("a", 5, 0)),
  same_word_94: () => ov(label("a", 0, 0), label("a", 6, 0)),
  two_words_95: () => ov(label("a", 0, 0), label("b", 5, 0)),
};
const got = {};
for (const [name, fn] of Object.entries(S)) got[name] = fn();
fs.writeFileSync(OUTFILE, JSON.stringify(got));
process.exit(0);
"""

# two boxes 100 x 10 px, the second moved right by 5 or 6 px: 95 x 10 / 1000 and 94 x 10 / 1000 of the smaller box
WANT = {"same_word_95": [], "same_word_94": [["OVERLAP", "94.0 %"]], "two_words_95": [["OVERLAP", "95.0 %"]]}


@pytest.mark.parametrize("case", sorted(WANT))
def test_extra_one_label_drawn_twice(case, tmp_path):
    stand_ins, found, _ = HARNESS.partition("const S = {")
    assert found, "the stand-ins of test_extra_t3_pagecode.py have moved"
    code = TOOL.read_text(encoding="utf-8")
    run_line = "process.exitCode = await main();"
    assert code.count(run_line) == 1, "the tool's run line has moved"
    (tmp_path / "tool.mjs").write_text(code.replace(run_line, "export { " + EXPORTS + " };"), encoding="utf-8")
    (tmp_path / "harness.mjs").write_text(stand_ins + CASES, encoding="utf-8")
    out = tmp_path / "answers.json"
    p = subprocess.run([NODE, str(tmp_path / "harness.mjs"), str(out), str(tmp_path)], capture_output=True, text=True,
                       timeout=60)
    assert out.exists(), p.stderr[-2000:]
    assert json.loads(out.read_text(encoding="utf-8"))[case] == WANT[case]
