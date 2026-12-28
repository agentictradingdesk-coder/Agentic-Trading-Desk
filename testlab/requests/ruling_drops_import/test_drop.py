"""a lab owner ruling line 'imports dropped: x' removes x from the B4 imports check"""
import os, sys, tempfile, importlib.util
st = os.environ.get("STAGED", "testlab/keeper/keeper.py"); sys.path.insert(0, "testlab/keeper")
spec = importlib.util.spec_from_file_location("kst", st); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
assert hasattr(K, "ruled_dropped_imports"), "no ruled_dropped_imports"
d = tempfile.mkdtemp(); K.TL = d; os.makedirs(os.path.join(d, "rulings"))
with open(os.path.join(d, "rulings", "zz_tool_1.md"), "w") as f:
    f.write("# Ruling on zz_tool, step B7 (lab owner)\nimports dropped: importlib.util, json\n")
assert K.ruled_dropped_imports(os.path.join(d, "zz_tool")) == {"importlib.util", "json"}
print("PASS")
