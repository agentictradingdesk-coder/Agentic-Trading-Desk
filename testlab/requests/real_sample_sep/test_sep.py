"""a real_sample of two paths separated by ', ' gives two paths; the hook lets that keeper command through"""
import os, re, sys, importlib.util
st = os.environ.get("STAGED", "testlab/keeper/keeper.py")
spec = importlib.util.spec_from_file_location("kp", st); src = open(st).read()
m = re.search(r're\.split\(r"(\[[^\]]+\])", s\["card"\]\.get\("real_sample"', src)
assert m, "split not found"
parts = [x.strip() for x in re.split(m.group(1), "/a/x.parquet, /b/y.parquet") if x.strip()]
assert parts == ["/a/x.parquet", "/b/y.parquet"], parts
sys.path.insert(0, "testlab/keeper"); import hook
c = 'testlab/k set real_sample "/a/x.parquet, /b/y.parquet"'
assert re.fullmatch(hook.KCALL + r" (\w+)(?: " + hook.SAFE + ")?", c), "hook refuses"
print("PASS")
