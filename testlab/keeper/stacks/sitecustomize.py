"""8 Dec 2026 TESTLAB: where a keeper run's time goes. When KEEPER_STACKS names a folder, every Python process of the run (the
pytest process and the tool it starts) writes its threads' stacks there every KEEPER_STACKS_EVERY seconds (default 60), one
file per process. A run stopped at its limit then still shows which part of the tool was running at each minute
(flush_list_check's builder saw only "stopped at the 900 s limit, finished before the stop: none", the labowner's note 19:04Z).
It is on the path only through the keeper's real runner (PYTHONPATH); nothing is printed and nothing else changes.

9 Dec 2026 TESTLAB (news_class_v1_6 B7, rulings 4 and 5): the first version used faulthandler.dump_traceback_later(repeat=True),
whose watchdog thread reads the other threads' frames without the GIL. Two real runs died with SIGSEGV (-11) exactly while a dump
was being written: both stack files end cut in the middle of a frame line (real_stacks 20261209T040037Z/32507.txt and
20261209T041057Z/69083.txt), on two different days, with no code change between. This version samples from a Python thread
with the GIL held (sys._current_frames), so it never reads a frame while it changes. Same file format as before (a 'Timeout ('
header, 'Thread 0x...' lines, 'File "...", line N in name' newest first), so real_runner.stack_timeline reads it unchanged. A
process busy in C code that holds the GIL is sampled when it lets go."""
import os
_d = os.environ.get("KEEPER_STACKS")
if _d:
    try:
        import sys, threading, time, traceback
        os.makedirs(_d, exist_ok=True)
        _f = open(os.path.join(_d, f"{os.getpid()}.txt"), "a", buffering=1)
        _f.write(f"pid {os.getpid()} started {time.strftime('%H:%M:%SZ', time.gmtime())}: "
                 f"{' '.join((getattr(sys, 'orig_argv', None) or sys.argv)[1:])[:300]}\n")
        _every = int(os.environ.get("KEEPER_STACKS_EVERY", "60"))
        _main = threading.main_thread().ident

        def _block(tid, frame):
            lines = [f"Thread 0x{tid:016x} (most recent call first):"]
            for fr, lineno in traceback.walk_stack(frame):            # newest first; no source file is read
                lines.append(f'  File "{fr.f_code.co_filename}", line {lineno} in {fr.f_code.co_name}')
            return lines

        def _sample():
            while True:
                time.sleep(_every)
                try:
                    frames = sys._current_frames()
                    me = threading.get_ident()
                    out = [f"Timeout ({time.strftime('%H:%M:%S', time.gmtime(_every))})! at {time.strftime('%H:%M:%SZ', time.gmtime())}"]
                    order = sorted((t for t in frames if t != me), key=lambda t: t != _main)
                    for tid in order:
                        out += _block(tid, frames[tid])
                    _f.write("\n".join(out) + "\n")
                except Exception:          # a sample that fails is skipped; the process it watches never stops for it
                    pass

        threading.Thread(target=_sample, name="keeper_stacks", daemon=True).start()
    except Exception:
        pass
