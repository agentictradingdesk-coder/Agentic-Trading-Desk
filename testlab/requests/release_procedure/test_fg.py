import os, py_compile; p = os.environ["STAGED"]; s = open(p).read(); py_compile.compile(p, doraise=True)
assert '"release_watch.py"' in s and 'f"release_{t}.log"' in s; print("PASS flow_guard")
