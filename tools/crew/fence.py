#!/usr/bin/env python3
"""Run one command in a room of its own: no internet, nothing written outside one folder, the locked data out of sight.

usage: python3 tools/fence.py --write <folder> -- <command> [args ...]
why: book chapters 19 and 22. An agent's own session has a fence around it. A program that starts by itself, before an agent
or after it, has none, and it sometimes has to run what an agent wrote (the saved command behind a result, a test). It runs
it here. The command may read the system, Python and this project, except data/hidden and the folders of secrets; it may write only in the
folder named; its HOME and its temporary folder are that folder; it gets none of the owner's variables, so no password.
macOS has sandbox-exec; Linux needs bubblewrap (bwrap). Where neither works, the command does not run (exit 2): this
program never runs anything without the fence.
Exit: the command's own code, 2 when the fence cannot be put up, 124 when the time ran out (--minutes, 15 by itself).
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import argparse
import os
import shutil
import subprocess
import sys

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
SYSTEM_READ = ["/usr", "/System", "/Library", "/bin", "/sbin", "/private/etc", "/etc", "/dev", "/opt/homebrew", "/private/var/db",
               "/private/var/select"]


class NoFence(RuntimeError):
    """This computer cannot put the fence up, so nothing runs."""


def hidden(lab):
    """What no command in the room may read: the held-back data, the answer keys, and the owner's folder of secrets."""
    out = [os.path.join(lab, "data", "hidden"), os.path.join(lab, "drills", ".keys"),
           os.path.join(os.path.dirname(lab), ".owner_" + os.path.basename(lab))]
    return sorted({os.path.realpath(p) for p in out if os.path.isdir(p)})


def readable(lab):
    """The folders outside the system that the command may read: this project (its data can sit behind a link) and Python."""
    out = {lab, os.path.realpath(sys.prefix), os.path.realpath(sys.base_prefix), os.path.dirname(os.path.realpath(sys.executable))}
    data = os.path.realpath(os.path.join(lab, "data"))
    if os.path.isdir(data):
        out.add(data)
    return sorted(p for p in out if p != "/")


def mac(write, lab):
    paths = "".join(f'(subpath "{p}")' for p in SYSTEM_READ + readable(lab) + [write])
    # file-read-data must be denied by name too: the allow of file-read-data above outranks a deny of file-read* (tried on macOS 27)
    deny = "".join(f'(deny file-read* (subpath "{p}"))(deny file-read-data (subpath "{p}"))' for p in hidden(lab))
    profile = ('(version 1)(allow default)(deny network*)(deny file-read-data)'
               f'(allow file-read-data (literal "/") {paths}){deny}'
               f'(deny file-write*)(allow file-write* (subpath "/dev") (subpath "{write}"))')
    return ["sandbox-exec", "-p", profile]


def linux(write, lab):
    home = os.path.realpath(os.path.expanduser("~"))
    cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--tmpfs", home]
    for p in readable(lab):
        cmd += ["--ro-bind", p, p]
    for p in hidden(lab):
        cmd += ["--tmpfs", p]
    return cmd + ["--bind", write, write, "--unshare-net", "--unshare-pid", "--unshare-ipc", "--die-with-parent", "--new-session"]


def run(command, write, cwd=None, lab=LAB, seconds=900):
    """Run a command (a list) in the room; a finished process with its output, or NoFence. 124 when the time ran out."""
    write = os.path.realpath(write)
    if not os.path.isdir(write):
        raise NoFence(f"the folder to write in does not exist: {write}")
    if os.path.realpath(lab).startswith(write + os.sep):
        raise NoFence("the folder to write in holds the project itself")
    if sys.platform == "darwin" and shutil.which("sandbox-exec"):
        prefix = mac(write, lab)
    elif shutil.which("bwrap"):
        prefix = linux(write, lab)
    else:
        raise NoFence("no fence on this computer: macOS has sandbox-exec, Linux needs bubblewrap (apt install bubblewrap)")
    if subprocess.run(prefix + ["true"], capture_output=True, check=False).returncode:
        raise NoFence("the fence does not start on this computer (" + os.path.basename(prefix[0]) + " true fails)")
    env = {"PATH": os.pathsep.join([os.path.dirname(os.path.realpath(sys.executable)), "/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"]),
           "HOME": write, "TMPDIR": write, "LANG": os.environ.get("LANG", "en_US.UTF-8"), "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        return subprocess.run(prefix + list(command), cwd=cwd or lab, env=env, capture_output=True, text=True, errors="replace",
                              timeout=seconds, check=False)
    except subprocess.TimeoutExpired as e:
        return subprocess.CompletedProcess(command, 124, e.stdout or "", f"stopped after {seconds} seconds")


def main():
    ap = argparse.ArgumentParser(description="Run one command in a room of its own (book chapters 19 and 22).")
    ap.add_argument("--write", required=True, help="the one folder the command may write in")
    ap.add_argument("--minutes", type=float, default=15)
    ap.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    command = a.command[1:] if a.command[:1] == ["--"] else a.command
    if not command:
        ap.error("say which command, after --")
    try:
        r = run(command, a.write, seconds=a.minutes * 60)
    except NoFence as e:
        print(f"fence: {e}", file=sys.stderr)
        return 2
    sys.stdout.write(r.stdout if isinstance(r.stdout, str) else r.stdout.decode(errors="replace"))
    sys.stderr.write(r.stderr)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
