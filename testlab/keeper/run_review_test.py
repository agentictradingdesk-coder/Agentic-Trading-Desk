"""Test for keeper.py 'k review' (TESTLAB, 9 Dec 2026): run with STAGED=<staged keeper.py>. A review pack must
name existing code in REQUEST.md '## The code'; the code is kept as asks/<tool>_pack/brought and queued with review; the step
text of a reviewed tool says what the step means on brought code (tests before reading the code; B7 changes only what a test
needs); a tool built from scratch gets no review words. Uses a scratch testlab folder, never the real queue."""
import importlib.util, os, shutil, sys, tempfile
p = os.environ.get("STAGED") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "keeper.py")
sp = importlib.util.spec_from_file_location("kstaged", p)
k = importlib.util.module_from_spec(sp)
sp.loader.exec_module(k)
T = os.path.realpath(tempfile.mkdtemp(prefix="review_test_"))
fails = []


def check(name, cond, seen=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"   seen: {str(seen)[:300]}"))
    if not cond:
        fails.append(name)


try:
    k.TL = f"{T}/testlab"
    k.QUEUE = f"{T}/testlab/QUEUE.toml"
    os.makedirs(f"{T}/testlab/tools")
    k.pull_queue = lambda: None
    k.check_pack = lambda folder: []
    os.makedirs(f"{T}/code/sub")
    open(f"{T}/code/sub/flip.py", "w").write("def f():\n    return 1\n")
    pk = f"{T}/pack"
    os.makedirs(pk)
    open(f"{pk}/DESIGN.md", "w").write("# design\n")
    open(f"{pk}/REQUEST.md", "w").write("# request\n\n## Job\nx\n")
    rc = k.main(["review", "flipx", pk])
    check("V1 a review pack without '## The code' is refused", rc == 1 and not os.path.exists(k.QUEUE))
    open(f"{pk}/REQUEST.md", "w").write(f"# request\n\n## The code\n{T}/nothere\n")
    rc = k.main(["review", "flipx", pk])
    check("V2 a code path that does not exist is refused", rc == 1 and not os.path.exists(k.QUEUE))
    os.makedirs(f"{T}/empty")
    open(f"{pk}/REQUEST.md", "w").write(f"# request\n\n## The code\n{T}/empty\n")
    rc = k.main(["review", "flipx", pk])
    check("V3 a folder with no .py file is refused", rc == 1)
    open(f"{pk}/REQUEST.md", "w").write(f"# request\n\n## The code\n{T}/code (Sleuth's flip finder)\n")
    rc = k.main(["review", "flipx", pk])
    q = open(k.QUEUE).read() if os.path.exists(k.QUEUE) else ""
    check("V4 a complete pack is queued as a review, the code kept as brought",
          rc == 0 and f'review = "{T}/code"' in q and os.path.isfile(f"{T}/testlab/asks/flipx_pack/brought/sub/flip.py"), (rc, q))
    rc = k.main(["review", "flipx", pk])
    check("V5 the same name twice is refused", rc == 1)
    s = {"review": "asks/flipx_pack/brought"}
    t2 = "".join(k.review_block(s, {"id": "T2"}))
    b7 = "".join(k.review_block(s, {"id": "B7"}))
    v1 = "".join(k.review_block(s, {"id": "V1"}))
    check("V6 T2 says: tests from the request, do not open the code first", "Do not open the brought code" in t2 and "brought" in t2, t2)
    check("V7 B7 says: start from the brought code, change only what a test needs, list each change", "CHANGES_FROM_BROUGHT.md" in b7 and "Change only" in b7, b7)
    check("V8 later steps carry the changes list to the requester", "CHANGES_FROM_BROUGHT.md" in v1, v1)
    check("V9 a tool built from scratch gets no review words", k.review_block({}, {"id": "B7"}) == [])
    src = open(p).read()
    check("V10 new() marks a tool whose pack holds brought code as a review", 's["review"] = f"asks/{tool}_pack/brought"' in src)
finally:
    shutil.rmtree(T, ignore_errors=True)
print("ALL PASS" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
