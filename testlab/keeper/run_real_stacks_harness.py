import os, sys, runpy
kd = sys.argv[1]; sys.path.insert(0, kd)
import keeper as K
K.notify = lambda *a, **k: None          # no member is woken from a test
sys.argv = [os.path.join(kd, "real_runner.py"), "faketool"]
runpy.run_path(os.path.join(kd, "real_runner.py"), run_name="__main__")
