"""Finish one night of Archie's sweep (lab owner, TESTLAB seat, 9 Dec 2026). Archie's own run cannot start the fresh agent
that judges its rows (its sandbox refuses the claude program), and it must not judge its own rows anyway; so once
D/CURATED.tsv covers every candidate, the procedure keeper (archie C5, fix finish_sweep) starts this program on its own,
outside Archie's run: curate_check check, file, sweep commit, curate_check inform, in that order, stopping at the first
that fails. Log: D/FINISH.log; one at a time: D/FINISH.lock (the pid).

  python3 tools/archie/finish.py <work/archie/YYYYMMDD>
"""
import datetime
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = [("curate_check.py", "check"), ("curate_check.py", "file"), ("sweep.py", "commit"), ("curate_check.py", "inform")]


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        return False


def main(d):
    d = os.path.abspath(d)
    lock = os.path.join(d, "FINISH.lock")
    if os.path.exists(lock):
        try:
            pid = int(open(lock).read().split()[0])
        except (ValueError, IndexError):
            pid = 0
        if alive(pid):
            print(f"REFUSED: finish already running for {d} (pid {pid})")
            return 3
    with open(lock, "w") as fh:
        fh.write(f"{os.getpid()} {now()}\n")
    log = open(os.path.join(d, "FINISH.log"), "a", encoding="utf-8")
    try:
        for prog, cmd in STEPS:
            log.write(f"{now()} start {prog} {cmd}\n")
            log.flush()
            r = subprocess.run([sys.executable, "-B", os.path.join(HERE, prog), cmd, d], capture_output=True, text=True,
                               timeout=3600)
            log.write((r.stdout + r.stderr).rstrip()[-2000:] + f"\n{now()} {prog} {cmd} rc={r.returncode}\n")
            log.flush()
            if r.returncode:
                log.write(f"{now()} STOPPED at {prog} {cmd}\n")
                return r.returncode
        log.write(f"{now()} FINISHED\n")
        return 0
    finally:
        log.close()
        os.remove(lock)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
