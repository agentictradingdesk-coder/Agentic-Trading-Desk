#!/usr/bin/env python3
"""Is there still room on the disk? A plain program that looks every ten minutes. No agent, no model, and it deletes nothing.

why: book chapters 24 and 30. Until 24 Dec 2026 an agent looked. That night the AI was used up for four hours, and nobody looked at the disk.
Every run (your computer's own clock starts it, every 600 seconds; the settings: docs/SPACE.toml):
 1. free space of each drive in [drives] (df); one line per run in <state>/space_watch.log.
    A drive that cannot be read gets one message, once: it may be unplugged, and whoever writes to it writes somewhere else.
 2. STOP_SCRATCH.txt (tools/start_agent.sh reads it and tells every agent it starts): written when a drive is at or under
    stop_scratch_gb, removed when every drive has been read and is above resume_scratch_gb; one SAFETY message when written.
 3. a fast fall: a drive that lost fall_gb or more since the run 60 minutes ago gets one message (again after 60 min).
 4. the hour check, for a job that runs every hour and writes one line each time (hours_log, hour_lock; leave them out if you
    have none): from minute 55, an hour with no line in it while no hour runs gets one message.
Messages go with tools/inbox.py from sender (tidy, when none is named) to each one in alarm_to; one that cannot go is written to the log.
A path in the settings that does not begin with / lies in the project.
usage: python3 tools/space_watch.py look [--dry]      --dry says what it would do, and writes and sends nothing
       other settings: --settings <a page like docs/SPACE.toml>; for tests: --now <epoch>, --df <file of "drive free_bytes" lines>
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import argparse, json, os, shutil, subprocess, sys, time, tomllib

GB = 1e9
LAB = os.path.dirname(os.path.dirname(_TOOLFILE))


def free_bytes(drives, df_file):
    if df_file:
        with open(df_file, encoding="utf-8") as fh:
            rows = dict(x.split() for x in fh if x.strip())
        return {d: int(rows[d]) for d in drives if d in rows}
    out = {}
    for d, path in drives.items():
        try:
            out[d] = shutil.disk_usage(path).free
        except OSError:
            pass
    return out


def send(cfg, subject, lines, log, dry):
    if dry:
        log.extend(f"would send to {to}: {subject}" for to in cfg["alarm_to"])
        return
    body = os.path.join(cfg["state"], "MSG.md")
    with open(body, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    for to in cfg["alarm_to"]:
        try:
            r = subprocess.run([sys.executable, cfg["inbox"], "send", cfg.get("sender", "tidy"), to, subject, "--file", body],
                               capture_output=True, text=True, timeout=60)
            log.append(f"sent to {to}: {subject}" if r.returncode == 0 else f"NOT SENT to {to}: {subject}: {r.stderr[-200:]}")
        except (OSError, subprocess.SubprocessError) as e:
            log.append(f"NOT SENT to {to}: {subject}: {e}")


def main(argv):
    ap = argparse.ArgumentParser(prog="space_watch")
    ap.add_argument("what", nargs="?", choices=["look"], default="look")
    ap.add_argument("--settings", default=os.path.join(LAB, "docs", "SPACE.toml"))
    ap.add_argument("--now", type=float, default=None)
    ap.add_argument("--df", default="")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    with open(a.settings, "rb") as fh:
        cfg = tomllib.load(fh)
    for k in ("state", "stop_file", "inbox", "hours_log", "hour_lock"):
        cfg[k] = os.path.join(LAB, cfg[k]) if cfg.get(k) else ""
    cfg["drives"] = {d: os.path.join(LAB, path) for d, path in cfg["drives"].items()}
    now = a.now if a.now is not None else time.time()
    if not a.dry:
        os.makedirs(cfg["state"], exist_ok=True)
    sf = os.path.join(cfg["state"], "STATE.json")
    st = {}
    if os.path.isfile(sf):
        with open(sf, encoding="utf-8") as fh:
            st = json.load(fh)
    log = []
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
    free = free_bytes(cfg["drives"], a.df)
    log.append("free " + " ".join(f"{d}={b / GB:.1f}GB" for d, b in free.items()))
    away = sorted(set(cfg["drives"]) - set(free))
    new = [d for d in away if d not in st.get("away", [])]
    if new:
        send(cfg, f"SAFETY: {', '.join(new)} cannot be read",
             [f"SAFETY ({stamp}): the free space of {d} ({cfg['drives'][d]}) cannot be read. Is the drive there? Whoever writes to it "
              "may be writing somewhere else now." for d in new], log, a.dry)
    st["away"] = away
    # 2. stop scratch
    stop_gb, resume_gb = float(cfg["stop_scratch_gb"]), float(cfg["resume_scratch_gb"])
    flag = cfg["stop_file"]
    low = {d: b for d, b in free.items() if b / GB <= stop_gb}
    if low and not os.path.isfile(flag):
        if not a.dry:
            os.makedirs(os.path.dirname(flag), exist_ok=True)
            with open(flag, "w") as fh:
                fh.write("".join(f"{d}\t{b / GB:.1f} GB free\t{stamp}\tspace_watch\n" for d, b in low.items()))
        send(cfg, f"SAFETY: disk at or under {stop_gb:g} GB, new scratch work stops",
             [f"SAFETY ({stamp}): {d} has {b / GB:.1f} GB free, at or under {stop_gb:g} GB. STOP_SCRATCH.txt written: "
              f"no new scratch or walk job until every drive is above {resume_gb:g} GB." for d, b in low.items()], log, a.dry)
    elif os.path.isfile(flag) and free and not away and all(b / GB > resume_gb for b in free.values()):
        if not a.dry:
            os.remove(flag)
        log.append(f"STOP_SCRATCH removed: every drive above {resume_gb:g} GB")
    # 3. fast fall over the last 60 minutes
    hist = [h for h in st.get("history", []) if now - h["t"] <= 3 * 3600] + [{"t": now, "free": free}]
    old = [h for h in hist if now - h["t"] >= 3600 - 300]
    if old:
        base = old[-1]
        for d, b in free.items():
            lost = (base["free"].get(d, b) - b) / GB
            last = st.get("fall_sent", {}).get(d, 0)
            if lost >= float(cfg["fall_gb"]) and now - last >= 3600:
                send(cfg, f"disk: {d} lost {lost:.1f} GB in an hour",
                     [f"{stamp}: {d} has {b / GB:.1f} GB free and lost {lost:.1f} GB in the last hour "
                      f"({b / GB / max(lost, 1e-9):.1f} hours left at that pace). Nothing was deleted."], log, a.dry)
                st.setdefault("fall_sent", {})[d] = now
    # 4. the hour check
    tm = time.gmtime(now)
    hour = time.strftime("%Y%m%dT%H", tm)
    if cfg["hours_log"] and tm.tm_min >= 55 and st.get("hour_sent") != hour:
        try:
            with open(cfg["hours_log"], encoding="utf-8") as fh:
                have = any(f" {hour} " in x for x in fh)
        except OSError:
            have = False
        if not have and not os.path.isdir(cfg["hour_lock"]):
            send(cfg, f"tidy_program {hour}: no hour ran",
                 [f"{stamp}: tidy_program wrote no line for hour {hour} in {cfg['hours_log']} and no hour is running."],
                 log, a.dry)
            st["hour_sent"] = hour
    st["history"] = hist
    if not a.dry:
        with open(sf + ".n", "w", encoding="utf-8") as fh:
            json.dump(st, fh)
        os.replace(sf + ".n", sf)
        with open(os.path.join(cfg["state"], "space_watch.log"), "a") as fh:
            fh.write("".join(f"{stamp} {x}\n" for x in log))
    print("\n".join(log))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
