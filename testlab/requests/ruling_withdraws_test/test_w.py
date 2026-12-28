"""a lab owner ruling line 'tests withdrawn: x' is read by ruled_lines"""
import os, sys, tempfile, importlib.util
st = os.environ.get("STAGED", "testlab/keeper/keeper.py"); sys.path.insert(0, "testlab/keeper")
spec = importlib.util.spec_from_file_location("kst", st); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
assert hasattr(K, "ruled_lines"), "no ruled_lines"
d = tempfile.mkdtemp(); K.TL = d; os.makedirs(os.path.join(d, "rulings"))
open(os.path.join(d, "rulings", "zz_tool_1.md"), "w").write("# Ruling on zz_tool, step T2 (lab owner)\ntests withdrawn: test_a, test_b\n")
assert K.ruled_lines(os.path.join(d, "zz_tool"), "tests withdrawn") == {"test_a", "test_b"}
assert "ruled_lines(h, \"tests withdrawn\")" in open(st).read()
print("PASS")
