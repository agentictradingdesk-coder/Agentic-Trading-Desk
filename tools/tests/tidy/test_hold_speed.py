"""tidy_drive: one hold of many files (Tidy, 24 Dec 2026, ruling 21). The rules and refusals must stay exactly as they were.
S1: UseChecks (all paths at once) gives use_reason's answer, word for word, for 3,000 planted paths against planted open files,
    job texts and keep lists, in both orders of precedence.
S2: 8,000 files are held; the time of the version before and of this one is printed; this one must be under 60 s and leave the
    same receipt (every column but the stamp).
S3: a hold killed half way: the next restore reads its move log back and every file is where it was, none lost.
S4: the owner's opening lifts the never list for exactly the names he opened, directly in that folder, with his message id;
    never for the folder itself, another name, a deeper path, a row without his message, or a must-stay path.
usage: python3 test_hold_speed.py [<new tidy_drive.py> [<old tidy_drive.py>]]   exit 0 when all pass. Without the older version S1 still
compares the fast answer with the slow one of the same file, and S2 holds the 8,000 files twice."""
import csv, importlib.util, os, random, shutil, signal, subprocess, sys, tempfile, time

_mine = [os.path.abspath(x) for x in sys.argv[1:3]] or [os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "disk", "tidy_drive.py")]
NEW, OLD = _mine[0], _mine[-1]
fails = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {info}" if info else ""))
    if not ok:
        fails.append(name)


def load(path):
    spec = importlib.util.spec_from_file_location("td_" + os.path.basename(os.path.dirname(path)), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def lab(tool, extra=""):
    tmp = os.path.realpath(tempfile.mkdtemp(prefix="td_speed_"))
    root, drv = os.path.join(tmp, "lab"), os.path.join(tmp, "drive")
    for d in ("tools", "approved/tidy", "ops/tidy/checks", "ops/tidy/receipts"):
        os.makedirs(os.path.join(root, d))
    os.makedirs(drv)
    shutil.copy(tool, os.path.join(root, "tools", "tidy_drive.py"))
    must = os.path.join(tmp, "MUST_STAY.tsv")
    open(must, "w").write("pattern\tsaid_by\n")
    with open(os.path.join(root, "team.toml"), "w") as f:
        f.write(f'[tidy_drive]\nreach = ["{drv}"]\nhold_hours = 24\nkeep_small_mb = 5\nmust_stay = "{must}"\n'
                + (extra or 'never = []\n').replace("DRV", drv) + 'never_words = []\nwatch_files = []\n' if "[[" not in extra else
                f'[tidy_drive]\nreach = ["{drv}"]\nhold_hours = 24\nkeep_small_mb = 5\nmust_stay = "{must}"\nnever_words = []\nwatch_files = []\n'
                + extra.replace("DRV", drv))
    return tmp, root, drv, must


def td(root, *a, **kw):
    return subprocess.run([sys.executable, "-B", os.path.join(root, "tools", "tidy_drive.py"), *a], capture_output=True, text=True, **kw)


def yes(root, paths, name="YES_x.tsv"):
    p = os.path.join(root, "approved", "tidy", name)
    with open(p, "w") as f:
        f.write("path\towner\tsaid_utc\tsaid_by\tsource\tkeep\n" + "".join(f"{x}\tbaker\t2026-12-24T13:29:11Z\tbaker\trule\t\n" for x in paths))
    return p


# S1 ---------------------------------------------------------------------------------------------
new, old = load(NEW), load(OLD)
rng = random.Random(24)
dirs = [f"/Volumes/D/{a}/{b}" for a in ("w1", "w2", "w10", "feed") for b in ("day", "day_2", "x", "x.y", "runs")]
paths = sorted({f"{rng.choice(dirs)}/{rng.choice(('a', 'ab', 'a.b', 'run', 'run_1'))}{rng.choice(('', '_1', '.gz', '/deep', '/deep/er'))}" for _ in range(9000)}
               | set(dirs))
while len(paths) < 3000:
    paths = sorted(set(paths) | {f"{rng.choice(dirs)}/f{rng.randrange(10**6)}{rng.choice(('', '.csv.gz', '/in'))}" for _ in range(500)})
paths = paths[:3000]
opened = [rng.choice(paths) + rng.choice(("", "/open.bin", "x", "/a/b.log")) for _ in range(60)]
forms = (lambda p: p, lambda p: f"BASE + '/{p.split('/')[-1]}'", lambda p: "/".join(p.split("/")[-2:]), lambda p: f"$ROOT/{p.split('/')[-1]} ",
         lambda p: p + "_longer", lambda p: f'"{p}"')
texts = [(f"/jobs/j{i}.sh", "\n".join(rng.choice(forms)(rng.choice(paths)) for _ in range(12))) for i in range(15)]
texts += [(f"/lab/approved/tidy/KEEP_{i}.tsv", "path\twhy\n" + "\n".join(rng.choice([p for p in paths if p.count("/") > 4]) + rng.choice(("", "/", "/deeper", "\twhy")) for _ in range(15)))
          for i in range(4)] + [("/lab/other/KEEP_9.tsv", rng.choice(paths) + "\twhy"),
                                ("/lab/ops/tidy/KEEP_SAID.tsv", "path\n/Volumes/D/w10/x.y\t2026\n/Volumes/D/w10/x.y/a\n/Volumes/D/feed/runs/\twhy")]
rng.shuffle(texts)
batch = new.UseChecks(set(paths), opened, texts)
diff = [(p, a, b) for p in paths for a, b in [(old.use_reason(p, {}, opened, texts), batch.why(p))] if a != b]
kinds = {}
for p in paths:
    k = (batch.why(p) or "free")[:14]
    kinds[k] = kinds.get(k, 0) + 1
check("S1 the answers for 3,000 paths are the same, word for word, and every kind of answer occurs", not diff and len(kinds) == 4,
      str(diff[:2]) if diff else str(kinds))


# S2 ---------------------------------------------------------------------------------------------
def big(tool, n):
    tmp, root, drv, _m = lab(tool)
    d = os.path.join(drv, "a", "files")
    os.makedirs(d)
    ps = []
    for i in range(n):
        p = os.path.join(d, f"book_ticker_C{i:05d}_2026-12-05.csv.gz")
        with open(p, "wb") as fh:
            fh.write(b"x" * 64)
        os.utime(p, (1.7e9, 1.7e9))
        ps.append(p)
    t = time.time()
    r = td(root, "hold", yes(root, ps), timeout=3600)
    secs = time.time() - t
    rec = [x for x in os.listdir(os.path.join(root, "ops/tidy/receipts")) if x.startswith("HOLD_") and x.endswith(".tsv")]
    with open(os.path.join(root, "ops/tidy/receipts", rec[0]), newline="") as fh:
        rows = [[v.replace(tmp, "").replace(rec[0][5:-4], "STAMP") for v in x.values()] for x in csv.DictReader(fh, delimiter="\t")]
    left = len(os.listdir(d))
    shutil.rmtree(tmp)
    return secs, rows, left, r


s_new, rows_new, left_new, r_new = big(NEW, 8000)
s_old, rows_old, left_old, r_old = big(OLD, 8000)
check("S2 8,000 files held: the same receipt, all moved, under 60 s", rows_new == rows_old and left_new == left_old == 0 and s_new < 60,
      f"before {s_old:.0f} s, now {s_new:.1f} s")

# S3 ---------------------------------------------------------------------------------------------
tmp, root, drv, _m = lab(NEW)
d = os.path.join(drv, "a")
os.makedirs(d)
ps = [os.path.join(d, f"f{i:05d}.bin") for i in range(6000)]
for p in ps:
    open(p, "wb").write(b"x")
proc = subprocess.Popen([sys.executable, "-B", os.path.join(root, "tools", "tidy_drive.py"), "hold", yes(root, ps)], stdout=subprocess.DEVNULL)
rdir = os.path.join(root, "ops/tidy/receipts")
t = time.time()
while time.time() - t < 60 and not [x for x in os.listdir(rdir) if x.endswith(".moves") and os.path.getsize(os.path.join(rdir, x)) > 20000]:
    time.sleep(0.002)
proc.send_signal(signal.SIGKILL)
proc.wait()
moved = 6000 - len(os.listdir(d))
log = [x for x in os.listdir(rdir) if x.endswith(".moves")]
if log:
    os.utime(os.path.join(rdir, log[0]), (time.time() - 100,) * 2)
    r = td(root, "restore", log[0][5:-6])
    check("S3 a hold killed half way is put back whole from its move log", 0 < moved < 6000 and len(os.listdir(d)) == 6000,
          f"killed after {moved} moves; {r.stdout.strip().splitlines()[-1]}")
else:
    check("S3 a hold killed half way is put back whole from its move log", False, "the hold was over before the kill")
shutil.rmtree(tmp)

# S4 ---------------------------------------------------------------------------------------------
open_row = ('never = ["DRV/union"]\n[[tidy_drive.opened]]\nunder = "DRV/union/day_files"\nname = "book_[A-Z]+_2026-12-05[.]bin"\nsaid = "yes"\n'
            'msg = "cmsg_000000000000000000000000Planted0001"\n')
tmp, root, drv, must = lab(NEW, open_row)
u = os.path.join(drv, "union", "day_files")
os.makedirs(os.path.join(u, "sub"))
names = {"ok": "book_AAA_2026-12-05.bin", "name": "trades_AAA_2026-12-05.bin", "deep": "sub/book_AAA_2026-12-05.bin", "stay": "book_KEEP_2026-12-05.bin"}
for n in names.values():
    open(os.path.join(u, n), "wb").write(os.urandom(100))
open(must, "a").write(os.path.join(u, names["stay"]) + "\tlabowner\n")
r = td(root, "hold", yes(root, [os.path.join(u, n) for n in names.values()] + [u]))
there = {k: os.path.exists(os.path.join(u, n)) for k, n in names.items()}
check("S4 only the opened name goes; another name, a deeper path, the folder and a must-stay path stay",
      there == {"ok": False, "name": True, "deep": True, "stay": True}, str(there))
shutil.rmtree(tmp)
tmp, root, drv, must = lab(NEW, open_row.replace('msg = "cmsg_000000000000000000000000Planted0001"\n', 'msg = "he said so"\n'))
u = os.path.join(drv, "union", "day_files")
os.makedirs(u)
f = os.path.join(u, names["ok"])
open(f, "wb").write(b"x")
td(root, "hold", yes(root, [f]))
check("S4b an opening without the owner's message id opens nothing", os.path.exists(f))
shutil.rmtree(tmp)

print(f"{'ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
