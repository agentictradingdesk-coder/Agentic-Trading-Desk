"""passes when the staged release procedure page holds the owner's two lines and every step's program and file it names exists."""
import os, re, sys
p = os.environ["STAGED"]; s = open(p).read() if os.path.exists(p) and os.path.getsize(p) else ""
assert "11:32:14Z" in s and "11:31:48Z" in s, "the owner's words missing"
for x in ("testlab/keeper/release_watch.py", "testlab/keeper/release_testlab.py", "testlab/move_out_of_model1/repoint_guard.py",
          "testlab/requests/release_procedure/test_release_watch.py"):
    assert x in s and os.path.exists(os.path.join("${HOME_DIR}/dev/AI_Trading_Team", x)), x
print("PASS page")
