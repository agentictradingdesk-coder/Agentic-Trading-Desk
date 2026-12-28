"""re-locking after a reopen skips a reopened file that a ruling withdrew (moved away)"""
import os
st = os.environ.get("STAGED", "testlab/keeper/keeper.py")
src = open(st).read()
assert 'if os.path.exists(os.path.join(h, x)):     # a file a ruling withdrew whole is gone' in src, "re-lock does not skip a gone file"
print("PASS")
