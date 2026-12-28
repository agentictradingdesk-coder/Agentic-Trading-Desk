"""the gate refuses a staged file that names the owner; passes a clean one"""
import os, sys, tempfile, importlib.util
os.environ["PRIVATE_NAMES"] = "Ada Example"   # the real names come from outside, never from a file that is published
st = os.environ.get("STAGED", "testlab/keeper/lab_install.py")
spec = importlib.util.spec_from_file_location("li", st); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
assert hasattr(L, "publish_faults"), "no publish_faults"
L.TEAM = os.getcwd()   # the staged copy sits elsewhere; the live one finds the team folder itself
d = tempfile.mkdtemp(); bad = os.path.join(d, "bad.py"); good = os.path.join(d, "good.py")
open(bad, "w").write("# asked by Ada Example at 12:00Z\nx = 1\n"); open(good, "w").write("# clean comment\nx = 1\n")
assert L.publish_faults(bad), "bad file passed"
assert not L.publish_faults(good), L.publish_faults(good)
print("PASS")
