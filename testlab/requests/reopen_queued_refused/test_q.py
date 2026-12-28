"""reopen_queued skips a row whose ruling draft was refused (as flow_guard S12 does)"""
import os, sys, tempfile, importlib.util
st = os.environ.get("STAGED", "testlab/keeper/keeper.py"); sys.path.insert(0, "testlab/keeper")
spec = importlib.util.spec_from_file_location("kst", st); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
d = tempfile.mkdtemp(); K.TL = d; dd = os.path.join(d, "rulings", "drafts"); os.makedirs(os.path.join(dd, "refused"))
open(os.path.join(dd, "refused", "zz_tool__NONE__20261209T142432Z.md"), "w").write("x")
open(os.path.join(dd, "reopen_pending.tsv"), "w").write("zz_tool\ttests/a.py\truling zz_tool__NONE__20261209T142432Z: x\n")
assert K.reopen_queued("zz_tool", {"tests/a.py": "h"}) == "", "a refused draft's row still counts as queued"
open(os.path.join(dd, "reopen_pending.tsv"), "a").write("zz_tool\ttests/a.py\truling zz_tool__NONE__20261209T150000Z: y\n")
assert K.reopen_queued("zz_tool", {"tests/a.py": "h"}) == "tests/a.py"
print("PASS")
