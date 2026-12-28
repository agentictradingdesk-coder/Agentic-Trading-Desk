"""a ruling line 'no new tests in round: N' lets T2 of round N pass with no new test file"""
import os
st = os.environ.get("STAGED", "testlab/keeper/keeper.py")
src = open(st).read()
assert 'ruled_lines(h, "no new tests in round")' in src, "no ruling key for a round without new tests"
print("PASS")
