"""Test for keeper.py where_block (TESTLAB, 9 Dec 2026): run with STAGED=<staged keeper.py>. The staged keeper's where_block
shows the rules lessons/LESSONS.tsv places on builder:B7 (and on all), not those of other steps; a broken where.py gives no block."""
import importlib.util, os, shutil, sys, tempfile
p = os.environ.get("STAGED") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "keeper.py")
sp = importlib.util.spec_from_file_location("kstaged", p)
k = importlib.util.module_from_spec(sp)
sp.loader.exec_module(k)
T = tempfile.mkdtemp(prefix="where_block_")
fails = []
try:
    os.makedirs(f"{T}/tools/archie")
    os.makedirs(f"{T}/tools/crew")
    os.makedirs(f"{T}/lessons")
    TEAM = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    shutil.copy(os.path.join(TEAM, "tools", "archie", "where.py"), f"{T}/tools/archie/where.py")
    shutil.copy(os.path.join(TEAM, "tools", "crew", "lessons.py"), f"{T}/tools/crew/lessons.py")
    with open(f"{T}/lessons/LESSONS.tsv", "w") as fh:
        fh.write("id\tapplies_to\trule\tstatus\nCA001\tbuilder:B7\tread only the columns\theld\n"
                 "TA001\ttester:T2\tnot for the builder\theld\nCA002\tall\tread before write\theld\n"
                 "CA003\tbuilder:B7\tno longer true\tretired\n")
    k.LAB = T
    b = "\n".join(k.where_block("builder3", "builder", "B7"))
    if not ("CA001" in b and "CA002" in b and "TA001" not in b and "CA003" not in b):
        fails.append(f"block for builder B7: {b!r}")
    open(f"{T}/tools/archie/where.py", "w").write("raise RuntimeError('broken')\n")
    if k.where_block("builder3", "builder", "B7") != []:
        fails.append("a broken where.py gave a block")
finally:
    shutil.rmtree(T, ignore_errors=True)
print("FAIL " + "; ".join(fails) if fails else "PASS where_block")
sys.exit(1 if fails else 0)
