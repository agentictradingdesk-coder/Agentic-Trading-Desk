"""EDGE2 relief_run_v1: run a python script in this process (runpy) with (1) a thread that asks macOS malloc every 0.25 s to give
freed pages back to the system (malloc_zone_pressure_relief(NULL, 0); macOS counts freed-but-kept pages in RSS: J20260429 RSS 3.54 GB
at a footprint of 1.71 GB, J20260430 with relief 2.57 GB) and (2) an RSS watchdog that ends the process at once (exit 3) above
--lim GiB, polled every 20 ms. A single allocation can still pass the line before the poll sees it: keep --lim well under 4,096 MB.
Off macOS the relief thread does nothing (prints NO RELIEF). usage: relief_run_v1.py [--lim GIB] SCRIPT ARGS..."""
import ctypes, os, resource, runpy, sys, threading, time
a = sys.argv[1:]; lim = 3.3
if a[:1] == ['--lim']:
    lim = float(a[1]); a = a[2:]
peak = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 30)      # macOS: bytes


def watch():
    while True:
        if peak() > lim:
            print('STOP (watchdog): max RSS %.2f GiB over %.2f GiB' % (peak(), lim), flush=True); os._exit(3)
        time.sleep(0.02)


try:
    _f = ctypes.CDLL('/usr/lib/libSystem.B.dylib').malloc_zone_pressure_relief
    _f.restype = ctypes.c_size_t; _f.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
except Exception as e:
    _f = None; print('NO RELIEF:', e, flush=True)
given = [0, 0]


def relieve():
    while _f is not None:
        given[0] += int(_f(None, 0)); given[1] += 1
        time.sleep(0.25)


threading.Thread(target=watch, daemon=True).start(); threading.Thread(target=relieve, daemon=True).start()
sys.argv = a; sys.path.insert(0, os.path.dirname(os.path.abspath(a[0])))
rc = 0
try:
    runpy.run_path(a[0], run_name='__main__')
except SystemExit as e:
    rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
except BaseException:
    import traceback; traceback.print_exc(); rc = 1
finally:
    print('RELIEF END max RSS %.2f GiB, relief calls %d, given back %.2f GiB' % (peak(), given[1], given[0] / (1 << 30)), flush=True)
    # EDGE2 (J20260474: a process printed its END and then hung in interpreter teardown for 12 min): leave at once, with the script's code
    sys.stdout.flush(); sys.stderr.flush(); os._exit(rc)
