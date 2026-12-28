"""A purge without waiting (PURGE_NOW) once deleted a test recording that was the last copy (23 Dec 2026). This must not happen again.
N1: PURGE_NOW alone no longer purges early: the hold waits and says which path has no checker YES.
N2: a checker YES for a DIFFERENT path (the parent folder) does not count: exact path only.
N3: with a checker YES for the exact path the hold goes now; a 6 MB .tgz capture goes back, a 6 MB .bin is deleted.
N4: the normal purge after hold_hours is unchanged (no checker needed; the .tgz is deleted then).
N5-N8 and N20-N22: a planted last copy (tools/last_copy.py).   N9-N19: keep lists, drives that are away, what must stay.
usage: python3 test_no_hold_block.py [<tidy_drive.py> [<last_copy.py>]]   exit 0 when all pass."""
import os, shutil, subprocess, sys, tempfile, time

TOOL = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "disk", "tidy_drive.py")
fails = []


def lab():
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="td_block_"))
    lab, drv = os.path.join(tmp, "lab"), os.path.join(tmp, "drive")
    for d in ("tools", "approved/tidy", "ops/tidy/checks", "ops/tidy/receipts"):
        os.makedirs(os.path.join(lab, d))
    shutil.copy(TOOL, os.path.join(lab, "tools", "tidy_drive.py"))
    os.makedirs(os.path.join(tmp, "hist"))
    with open(os.path.join(tmp, "MUST_STAY.tsv"), "w") as f:      # without this list nothing is held at all
        f.write("pattern\tsaid_by\tsaid_utc\treason\n")
    with open(os.path.join(lab, "team.toml"), "w") as f:
        f.write(f'[tidy_drive]\nmust_stay = "{tmp}/MUST_STAY.tsv"\nreach = ["{drv}"]\nhold_hours = 24\nkeep_small_mb = 5\nnever = []\nnever_words = []\n'
                f'watch_files = []\ntrees = {{ d = "{tmp}/T.tsv" }}\ntree_history = "{tmp}/hist"\ntree_roots = {{ d = "{drv}" }}\n'
                f'ledger = "{tmp}/LEDGER.tsv"\n')
    return tmp, lab, drv


def plant(drv, name):
    d = os.path.join(drv, "scratch", name, "wip")
    os.makedirs(d)
    for f in ("capture.tgz", "big.bin"):
        with open(os.path.join(d, f), "wb") as fh:
            fh.write(os.urandom(6_000_000))
    return os.path.join(drv, "scratch", name)


def td(lab, *a):
    return subprocess.run([sys.executable, os.path.join(lab, "tools", "tidy_drive.py"), *a], capture_output=True, text=True)


def yes(lab, name, path, now_word=True):
    p = os.path.join(lab, "approved", "tidy", name)
    with open(p, "w") as f:
        f.write("path\towner\tsaid_utc\tsaid_by\tsource\tkeep\n" f"{path}\ttidy\t2026-12-23T22:00:00Z\ttestlab\ttest\tsmall\n")
    if now_word:
        open(os.path.join(lab, "approved", "tidy", f"PURGE_NOW_{name[:-4]}.txt"), "w").write("word\n")
    return p


def verdict(lab, path):
    with open(os.path.join(lab, "ops", "tidy", "checks", "VERDICT_test.tsv"), "a") as f:
        if f.tell() == 0:
            f.write("path\tverdict\treason\n")
        f.write(f"{path}\tYES\tchecked\n")


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)
        print("   ", info[-600:])


tmp, L, drv = lab()
a = plant(drv, "a")
h = td(L, "hold", yes(L, "YES_a.tsv", a))
p1 = td(L, "purge")
check("N1 PURGE_NOW without a checker YES waits, naming the path",
      h.returncode == 0 and "WAIT" in p1.stdout and "no checker YES" in p1.stdout and not os.path.exists(f"{a}/wip/big.bin")
      and any(x.startswith("_HOLD_TIDY_") for x in os.listdir(drv)), h.stdout + p1.stdout)
verdict(L, os.path.join(drv, "scratch"))
p2 = td(L, "purge")
check("N2 a checker YES for the parent folder is not a YES for the exact path", "WAIT" in p2.stdout and "no checker YES" in p2.stdout,
      p2.stdout)
verdict(L, a)
p3 = td(L, "purge")
check("N3 exact checker YES: purged now; the .tgz capture is put back, the .bin deleted",
      "NOW" in p3.stdout and os.path.isfile(f"{a}/wip/capture.tgz") and not os.path.exists(f"{a}/wip/big.bin")
      and "archives put back" in p3.stdout, p3.stdout + p3.stderr)

tmp2, L2, drv2 = lab()
b = plant(drv2, "b")
td(L2, "hold", yes(L2, "YES_b.tsv", b, now_word=False))
rp = os.path.join(L2, "ops", "tidy", "receipts")
st = [f[5:-4] for f in os.listdir(rp) if f.startswith("HOLD_")][0]
old = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(time.time() - 30 * 3600))
for f in os.listdir(rp):                       # age the hold by 30 h: rename receipt and folder to an older stamp
    os.rename(os.path.join(rp, f), os.path.join(rp, f.replace(st, old)))
txt = open(os.path.join(rp, f"HOLD_{old}.tsv")).read().replace(st, old)
open(os.path.join(rp, f"HOLD_{old}.tsv"), "w").write(txt)
os.rename(os.path.join(drv2, "_HOLD_TIDY_" + st), os.path.join(drv2, "_HOLD_TIDY_" + old))
p4 = td(L2, "purge")
check("N4 after hold_hours the normal purge needs no checker and deletes the archive too",
      "PURGED" in p4.stdout and not os.path.exists(f"{b}/wip/capture.tgz") and not os.path.exists(f"{b}/wip/big.bin"),
      p4.stdout + p4.stderr)
# N5-N7 (23 Dec 2026): a planted last copy. LASTCOPY is tools/last_copy.py (argv[2]).
LASTCOPY = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.path.dirname(TOOL), "last_copy.py")
tmp3, L3, drv3 = lab()
c = plant(drv3, "c")                                      # wip/capture.tgz (6 MB) and wip/big.bin: the capture has no copy
raw = os.path.join(tmp3, "RAW_NAMES.tsv")
open(raw, "w").write("name\tpath\tbytes\n")
vf = os.path.join(L3, "ops", "tidy", "checks", "VERDICT_lastcopy.tsv")
lc = subprocess.run([sys.executable, LASTCOPY, c, "--raw-names", raw, "--out", vf], capture_output=True, text=True)
check("N5 last_copy says NO for a folder holding a capture with no other copy, and names the file",
      lc.returncode == 1 and "NO" in lc.stdout and "capture.tgz" in lc.stdout and "\tNO\t" in open(vf).read(), lc.stdout + lc.stderr)
verdict(L3, c)                                            # an agent's YES for the same exact path
td(L3, "hold", yes(L3, "YES_c.tsv", c))
p5 = td(L3, "purge")
check("N6 a last-copy NO wins over a checker YES: the no-hold purge waits, nothing is deleted",
      "WAIT" in p5.stdout and "no checker YES" in p5.stdout and any(x.startswith("_HOLD_TIDY_") for x in os.listdir(drv3)), p5.stdout)
d2 = plant(drv3, "d")
store = os.path.join(tmp3, "raw", "store")
os.makedirs(store)
with open(os.path.join(store, "capture.tgz"), "wb") as fh:
    fh.write(os.urandom(6_000_000))
open(raw, "a").write(f"capture.tgz\t{store}/capture.tgz\t6000000\n")
lc2 = subprocess.run([sys.executable, LASTCOPY, d2, "--raw-names", raw], capture_output=True, text=True)
check("N7 the same capture with a same-name same-size copy in the raw store is LASTCOPY_OK",
      lc2.returncode == 0 and "LASTCOPY_OK" in lc2.stdout, lc2.stdout + lc2.stderr)
# N20-N22 (24 Dec 2026): three ways in which a copy looks like another copy and is none
os.remove(os.path.join(store, "capture.tgz"))
lc3 = subprocess.run([sys.executable, LASTCOPY, d2, "--raw-names", raw], capture_output=True, text=True)
check("N20 the list still names a copy that has been deleted since: it does not count, NO", lc3.returncode == 1 and "LAST COPY" in lc3.stdout, lc3.stdout + lc3.stderr)
twin = plant(drv3, "twin")
os.link(f"{twin}/wip/capture.tgz", f"{twin}/wip/same_file.tgz")
lc4 = subprocess.run([sys.executable, LASTCOPY, twin, "--raw-names", raw], capture_output=True, text=True)
os.link(f"{twin}/wip/capture.tgz", os.path.join(store, "outside.tgz"))
lc5 = subprocess.run([sys.executable, LASTCOPY, twin, "--raw-names", raw], capture_output=True, text=True)
check("N21 a second name of the same file inside the same folder is no copy, NO; a second name outside is one",
      lc4.returncode == 1 and "LAST COPY" in lc4.stdout and lc5.returncode == 0, lc4.stdout + lc5.stdout)
one, two = plant(drv3, "one"), plant(drv3, "two")
for x in (one, two):
    with open(raw, "a") as fh:
        fh.write(f"capture.tgz\t{x}/wip/capture.tgz\t6000000\n")
alone = subprocess.run([sys.executable, LASTCOPY, one, "--raw-names", raw], capture_output=True, text=True)
both = subprocess.run([sys.executable, LASTCOPY, one, two, "--raw-names", raw], capture_output=True, text=True)
check("N22 two folders that hold each other's copy: asked about both together, both are NO",
      alone.returncode == 0 and both.returncode == 1 and both.stdout.count("NO  ") == 2, alone.stdout + both.stdout)
tmp4, L4, drv4 = lab()
e = plant(drv4, "e")
open(os.path.join(tmp4, "R.tsv"), "w").write("name\tpath\tbytes\n")
subprocess.run([sys.executable, LASTCOPY, e, "--raw-names", os.path.join(tmp4, "R.tsv"), "--out",
                os.path.join(L4, "ops", "tidy", "checks", "VERDICT_lastcopy.tsv")], capture_output=True, text=True)
td(L4, "hold", yes(L4, "YES_e.tsv", e, now_word=False))
rp4 = os.path.join(L4, "ops", "tidy", "receipts")
st4 = [f[5:-4] for f in os.listdir(rp4) if f.startswith("HOLD_")][0]
old4 = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(time.time() - 30 * 3600))
os.rename(os.path.join(rp4, f"HOLD_{st4}.tsv"), os.path.join(rp4, f"HOLD_{old4}.tsv"))
open(os.path.join(rp4, f"HOLD_{old4}.tsv"), "w").write(open(os.path.join(rp4, f"HOLD_{old4}.tsv")).read().replace(st4, old4)) if False else None
t4 = open(os.path.join(rp4, f"HOLD_{old4}.tsv")).read().replace(st4, old4)
open(os.path.join(rp4, f"HOLD_{old4}.tsv"), "w").write(t4)
os.rename(os.path.join(drv4, "_HOLD_TIDY_" + st4), os.path.join(drv4, "_HOLD_TIDY_" + old4))
p8 = td(L4, "purge")
held = os.path.join(drv4, "_HOLD_TIDY_" + old4)
check("N8 a last-copy NO keeps the hold after hold_hours too: nothing of it is deleted",
      "PURGED" in p8.stdout and any(f == "capture.tgz" for _d, _ds, fs in os.walk(held) for f in fs)
      and any(f == "big.bin" for _d, _ds, fs in os.walk(held) for f in fs), p8.stdout + p8.stderr)
# N9-N10 (24 Dec 2026): a path on a keep list is refused by hold, and so is a folder that holds one (KEEP_SAID.tsv).
tmp5, L5, drv5 = lab()
k = plant(drv5, "k")
keepf = os.path.join(tmp5, "KEEP_SAID.tsv")
open(keepf, "w").write(f"path\tsaid_utc\tsaid_by\twhy\n{k}/wip\t2026-12-11T06:16Z\tlabowner\tnightly chain folder\n")
tt = open(os.path.join(L5, "team.toml")).read().replace("never = []", f'never = []\nnamed_in = ["{keepf}"]')
open(os.path.join(L5, "team.toml"), "w").write(tt)
h9 = td(L5, "hold", yes(L5, "YES_k1.tsv", k + "/wip"))
check("N9 a yes for a path on the keep list is refused: nothing is held",
      h9.returncode != 0 and os.path.isfile(f"{k}/wip/capture.tgz") and not any(x.startswith("_HOLD_TIDY_") for x in os.listdir(drv5)),
      h9.stdout + h9.stderr)
h10 = td(L5, "hold", yes(L5, "YES_k2.tsv", k))
check("N10 a yes for the folder holding a keep path is refused too",
      h10.returncode != 0 and os.path.isfile(f"{k}/wip/capture.tgz") and not any(x.startswith("_HOLD_TIDY_") for x in os.listdir(drv5)),
      h10.stdout + h10.stderr)
# N11-N12 (24 Dec 2026): a drive that is not mounted. Its root is gone, as when a disk is unplugged.
tmp6, L6, drv6 = lab()
m = plant(drv6, "m")
away = drv6 + "_unplugged"
os.rename(drv6, away)
h11 = td(L6, "hold", yes(L6, "YES_m.tsv", m))
check("N11 a yes for a path on a drive that is not mounted is refused: nothing is made, nothing moves",
      h11.returncode != 0 and not os.path.exists(drv6) and os.path.isfile(f"{away}/scratch/m/wip/capture.tgz"),
      h11.stdout + h11.stderr)
os.rename(away, drv6)
h12a = td(L6, "hold", yes(L6, "YES_m2.tsv", m, now_word=False))
rp6 = os.path.join(L6, "ops", "tidy", "receipts")
s6 = [f[5:-4] for f in os.listdir(rp6) if f.startswith("HOLD_")][0]
o6 = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(time.time() - 30 * 3600))
os.rename(os.path.join(rp6, f"HOLD_{s6}.tsv"), os.path.join(rp6, f"HOLD_{o6}.tsv"))
_t6 = open(os.path.join(rp6, f"HOLD_{o6}.tsv")).read().replace(s6, o6)
open(os.path.join(rp6, f"HOLD_{o6}.tsv"), "w").write(_t6)
os.rename(os.path.join(drv6, "_HOLD_TIDY_" + s6), os.path.join(drv6, "_HOLD_TIDY_" + o6))
st6 = [x for x in os.listdir(drv6) if x.startswith("_HOLD_TIDY_")]
os.rename(drv6, away)
p12 = td(L6, "purge")
os.rename(away, drv6)
check("N12 a due hold on a drive that is not mounted: purge deletes nothing and does not crash; the hold is whole again on return",
      h12a.returncode == 0 and len(st6) == 1 and p12.returncode in (0, 1) and "Traceback" not in p12.stderr
      and any(f == "capture.tgz" for _d, _ds, fs in os.walk(os.path.join(drv6, st6[0])) for f in fs)
      and any(f == "big.bin" for _d, _ds, fs in os.walk(os.path.join(drv6, st6[0])) for f in fs), p12.stdout + p12.stderr)
# N13-N18 (24 Dec 2026): the must-stay list. 1,032 files inside a must-stay folder were deleted under a yes that named them.
tmp7, L7, drv7 = lab()
keep = plant(drv7, "keepme")                      # folder row
f1 = plant(drv7, "f1")                            # file row: f1/wip/capture.tgz
sealed = plant(drv7, "SEALED_A")                  # name start row: .../scratch/SEALED_
free = plant(drv7, "free")
ms = os.path.join(tmp7, "MUST_STAY.tsv")
open(ms, "w").write("pattern\tsaid_by\tsaid_utc\treason\n"
                    f"{keep}/\tlabowner\t2026-12-24T12:56Z\tfolder\n{f1}/wip/capture.tgz\tlabowner\t2026-12-24T12:56Z\tfile\n"
                    f"{drv7}/scratch/SEALED_\tlabowner\t2026-12-24T12:56Z\tname start\n")
none_held = lambda: not any(x.startswith("_HOLD_TIDY_") for x in os.listdir(drv7))
h13 = td(L7, "hold", yes(L7, "YES_n13.tsv", keep + "/wip/big.bin"))
check("N13 a file inside a must-stay folder is refused, whoever said yes", h13.returncode != 0 and none_held()
      and os.path.isfile(f"{keep}/wip/big.bin") and "must-stay" in h13.stdout + h13.stderr, h13.stdout + h13.stderr)
h14 = td(L7, "hold", yes(L7, "YES_n14.tsv", os.path.join(drv7, "scratch")))
check("N14 a folder that holds a must-stay folder is refused", h14.returncode != 0 and none_held(), h14.stdout + h14.stderr)
h15 = td(L7, "hold", yes(L7, "YES_n15.tsv", f1 + "/wip"))
check("N15 a folder that holds a must-stay file is refused", h15.returncode != 0 and none_held()
      and os.path.isfile(f"{f1}/wip/capture.tgz"), h15.stdout + h15.stderr)
h16 = td(L7, "hold", yes(L7, "YES_n16.tsv", sealed))
check("N16 a path a must-stay name start begins is refused", h16.returncode != 0 and none_held(), h16.stdout + h16.stderr)
os.rename(ms, ms + ".away")
h17 = td(L7, "hold", yes(L7, "YES_n17.tsv", free))
os.rename(ms + ".away", ms)
check("N17 with the must-stay list unreadable every path is refused", h17.returncode != 0 and none_held()
      and os.path.isfile(f"{free}/wip/big.bin"), h17.stdout + h17.stderr)
h18 = td(L7, "hold", yes(L7, "YES_n18.tsv", free, now_word=False))
held18 = [x for x in os.listdir(drv7) if x.startswith("_HOLD_TIDY_")]
open(ms, "a").write(f"{free}/\tlabowner\t2026-12-24T13:30Z\tlisted after the hold\n")
rp7 = os.path.join(L7, "ops", "tidy", "receipts")
s7 = [f[5:-4] for f in os.listdir(rp7) if f.startswith("HOLD_")][0]
o7 = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(time.time() - 30 * 3600))
os.rename(os.path.join(rp7, f"HOLD_{s7}.tsv"), os.path.join(rp7, f"HOLD_{o7}.tsv"))
_t7 = open(os.path.join(rp7, f"HOLD_{o7}.tsv")).read().replace(s7, o7)
open(os.path.join(rp7, f"HOLD_{o7}.tsv"), "w").write(_t7)
os.rename(os.path.join(drv7, "_HOLD_TIDY_" + s7), os.path.join(drv7, "_HOLD_TIDY_" + o7))
p18 = td(L7, "purge")
hd = os.path.join(drv7, "_HOLD_TIDY_" + o7)
check("N18 a due hold whose path was listed must-stay after it was held is kept, nothing of it deleted",
      h18.returncode == 0 and len(held18) == 1 and any("KEPT_IN_HOLD (must stay" in open(os.path.join(rp7, f)).read() for f in os.listdir(rp7) if f.startswith("PURGE_"))
      and any(f == "big.bin" for _d, _ds, fs in os.walk(hd) for f in fs), p18.stdout + p18.stderr)
h19 = td(L7, "hold", yes(L7, "YES_n19.tsv", plant(drv7, "other"), now_word=False))
check("N19 a path outside every must-stay row is still held as before", h19.returncode == 0, h19.stdout + h19.stderr)
for t in (tmp, tmp2, tmp3, tmp4, tmp5, tmp6, tmp7):
    shutil.rmtree(t, ignore_errors=True)
print(f"{22 - len(fails)} of 22 pass")
sys.exit(1 if fails else 0)
