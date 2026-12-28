"""a lab owner ruling with no owner message id is a source at B6 for a real-days tool"""
import os, sys, types, importlib.util
st = os.environ.get("STAGED", "testlab/keeper/keeper.py")
sys.path.insert(0, "testlab/keeper")
spec = importlib.util.spec_from_file_location("kst", st); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
assert hasattr(K, "lab_owner_ruling"), "no lab_owner_ruling"
assert K.lab_owner_ruling("# Ruling on context_place_fix, step B6 (lab owner)\nDecision: ...")
assert not K.lab_owner_ruling("# Some note\nno heading")
print("PASS")
