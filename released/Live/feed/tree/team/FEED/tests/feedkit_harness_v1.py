"""feedkit_harness_v1: the shared harness of the feed tests (TEST1, ARCH_FEED_V3 s7).

A test drives the implementation as a BLACK BOX through one mapping file IMPL_<NAME>_V<n>.json:
commands (record, seal, catalog), a settings template, stream and column names, file layout.
The harness never imports the implementation's internals, except the reader the document names (feed_v2_read).

Every test prints ONE line:
  T<n> PASS|FAIL <name> <k>=<v> ... (bar: <bar>) impl=<impl> mutant=<m> [<section>]
and appends it to <root>/RESULTS.tsv. Exit code 0 PASS, 1 FAIL, 2 ERROR (could not run).
Mutants: 'toy:<name>' = a code mutant of the toy reference (env TOYMUT); any other name = an output or
environment mutant the test applies itself, so it works on any implementation.
"""
import argparse, glob, hashlib, importlib.util, json, os, shutil, signal, subprocess, sys, tempfile, time, traceback

import pyarrow as pa
import pyarrow.ipc as ipc
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from feedkit_fakex_v1 import FakeExchange  # noqa: E402


def sha16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def utc_hour(t=None):
    return time.strftime("%Y%m%d%H", time.gmtime(t if t is not None else time.time()))


class Impl:
    def __init__(self, name):
        p = os.path.join(HERE, name if name.endswith(".json") else f"IMPL_{name.upper()}_V1.json")
        self.path = p
        self.j = json.load(open(p))
        self.name = self.j["name"]

    def _fill(self, x, v):
        if isinstance(x, str):
            for k, val in v.items():
                tok = "{" + k + "}"
                if x == tok and not isinstance(val, str):
                    return val
                x = x.replace(tok, str(val))
            return x
        if isinstance(x, list):
            return [self._fill(i, v) for i in x]
        if isinstance(x, dict):
            return {k: self._fill(i, v) for k, i in x.items()}
        return x

    def cmd(self, kind, **v):
        v.setdefault("PY", self.j.get("python") or sys.executable)
        v.setdefault("TESTS", HERE)
        c = self._fill(self.j[f"{kind}_cmd"], v)
        return [c[0] if c[0] != "{PY}" else sys.executable] + c[1:]

    def settings(self, **v):
        s = self._fill(self.j["settings"], v)
        return s

    def stream(self, s):
        return self.j["streams"].get(s, s)

    def col(self, c):
        return self.j.get("columns", {}).get(c, c)

    def kind(self, k):
        return self.j.get("mark_kinds", {}).get(k, k)

    def reader(self):
        r = self.j["reader"]
        path = self._fill(r["module"], {"TESTS": HERE})
        spec = importlib.util.spec_from_file_location("impl_reader", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return getattr(m, r["func"])


class Ctx:
    """One test run: a temp root, a fake exchange, recorder processes, views of what was written."""

    def __init__(self, impl, test_id, mutant, base, keep):
        self.impl, self.test_id, self.mutant, self.keep = impl, test_id, mutant, keep
        os.makedirs(base, exist_ok=True)
        self.base = base
        self.root = tempfile.mkdtemp(prefix=f"{test_id}_{(mutant or 'control').replace(':', '_')}_", dir=base)
        self.rec_root = os.path.join(self.root, "rec")
        self.health = os.path.join(self.root, "health")
        os.makedirs(self.rec_root)
        os.makedirs(self.health)
        self.fx = None
        self.procs = []
        self.env = dict(os.environ)
        if mutant and mutant.startswith("toy:"):
            self.env["TOYMUT"] = mutant[4:]
        else:
            self.env.pop("TOYMUT", None)
        self.settings_path = None
        self.sv = {}
        self.sv_by_path = {}

    # ----- fixtures
    def fake(self, **kw):
        self.fx = FakeExchange(**kw).start()
        return self.fx

    def write_settings(self, coins, **over):
        v = dict(ROOT=self.rec_root, HEALTH=self.health, WS_URL=self.fx.ws_url if self.fx else over.get("WS_URL"),
                 REST_URL=self.fx.rest_url if self.fx else over.get("REST_URL"),
                 COINS=list(coins), LAB_COINS=list(coins), LOCK=os.path.join(self.root, "feed.lock"),
                 ROSTER_FILE=None, BATCH_MS=100, FSYNC_MS=1000, ROTATE_S=82800, ROTATE_OVERLAP_S=60, SILENT_S=10,
                 FILL_MAX_AGE_S=172800, DEDUPE_WINDOW_S=120, QUEUE_ROWS={}, DISK_ALARM_B=100 * 10**9,
                 DISK_STOP_B=20 * 10**9, RAM_CEILING_MB=1024, HEALTH_S=60, WEIGHT_HOLD_AT=2000, SEAL_GRACE_S=60,
                 SEAL=False, WALL_OFFSET_FILE=None, ROTATE_STAGGER_S=20, ROSTER_DIR=None)
        v.update(over)
        v["COINS_CSV"] = ",".join(v["COINS"])
        # the lab's coin list as a file too (IMPLs that take a list file, e.g. LIVE4 B7d lab_coins_file; TEST1 13:45Z)
        n_l = len(glob.glob(os.path.join(self.root, "lab_coins*.txt")))
        v["LAB_COINS_FILE"] = os.path.join(self.root, f"lab_coins{n_l}.txt")
        with open(v["LAB_COINS_FILE"], "w") as f:
            f.write("".join(c + "\n" for c in v["LAB_COINS"]))
        v["BATCH_S"] = v["BATCH_MS"] / 1000
        v["FSYNC_S"] = v["FSYNC_MS"] / 1000
        v["QUEUE_CAPS"] = ({self.impl.stream(k): n for k, n in v["QUEUE_ROWS"].items()} if v["QUEUE_ROWS"]
                           else self.impl.j.get("default_queue_caps", {}))
        self.sv = v
        s = self.impl.settings(**v)
        n = len(glob.glob(os.path.join(self.root, "settings*.json")))
        self.settings_path = os.path.join(self.root, f"settings{n}.json")
        json.dump(s, open(self.settings_path, "w"), indent=1, sort_keys=True)
        self.sv_by_path[self.settings_path] = dict(v)
        return self.settings_path

    def run_env(self, settings_path=None):
        """The process env: this run's env + the IMPL's 'env' template (e.g. FEEDV2_WS_BASE) filled from the values of
        the SAME settings file the process gets (an env override wins over the file: it must never point elsewhere)."""
        env = dict(self.env)
        sv = self.sv_by_path.get(settings_path or self.settings_path, self.sv)
        for k, v in self.impl.j.get("env", {}).items():
            val = self.impl._fill(v, sv)
            if val in ("", None, [], "None"):
                env.pop(k, None)          # an empty override must not win over the settings file
                continue
            env[k] = val if isinstance(val, str) else json.dumps(val)
        return env

    def start(self, settings_path=None, tag="rec"):
        log = open(os.path.join(self.root, f"{tag}_{len(self.procs)}.log"), "w")
        sp = settings_path or self.settings_path
        p = subprocess.Popen(self.impl.cmd("record", SETTINGS=sp), stdout=log,
                             stderr=subprocess.STDOUT, env=self.run_env(sp), start_new_session=True)
        p.log_path = log.name
        p.t_start = time.time()
        self.procs.append(p)
        return p

    def kill9(self, p):
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        p.wait(5)
        return time.time()

    def term(self, p, wait=10):
        if p.poll() is None:
            try:
                os.killpg(p.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                p.wait(wait)
            except subprocess.TimeoutExpired:
                self.kill9(p)

    def seal(self, hour, settings_path=None, env_extra=None):
        sp = settings_path or self.settings_path
        env = self.run_env(sp)
        env.update(env_extra or {})
        r = subprocess.run(self.impl.cmd("seal", SETTINGS=sp, HOUR=hour),
                           capture_output=True, text=True, env=env, timeout=600)
        return r

    def close(self):
        for p in self.procs:
            self.term(p, 5)
        if self.fx:
            self.fx.stop()
        # Never rm (seat rule): every run's temp root is kept under --base; the OS clears /tmp at boot.

    # ----- views (live segments, sealed files, marks)
    def segs(self, stream, root=None):
        s = self.impl.stream(stream)
        return sorted(glob.glob(os.path.join(root or self.rec_root, "live", "hour=*", f"{s}.r*.arrow")))

    def live(self, stream, root=None):
        """All rows of a stream from the live segments, read batch by batch (torn tails tolerated, counted)."""
        parts, errs = [], []
        for p in self.segs(stream, root):
            bs, err = read_segment(p)
            if err:
                errs.append((p, err))
            if bs:
                parts.append(pa.Table.from_batches(bs))
        t = pa.concat_tables(parts, promote_options="default") if parts else None
        return t, errs

    MARK_FIELDS = ("kind", "of_stream", "coin", "from_id", "to_id", "n", "detail")

    def mark_files(self, root=None):
        return sorted(glob.glob(os.path.join(root or self.rec_root, self.impl.j["marks"]["glob"])))

    def marks(self, root=None):
        """Every mark row (GAP, FILLED, UNFILLABLE, RESYNC, SHED, SPOOL, ROSTER ...) as dicts with the contract names."""
        cm = self.impl.j["marks"]["cols"]
        out = []
        for p in self.mark_files(root):
            lines = open(p).read().splitlines()
            if not lines:
                continue
            head = lines[0].split("\t")
            for l in lines[1:]:
                r = dict(zip(head, l.split("\t")))
                m = {k: r.get(cm.get(k, k)) for k in self.MARK_FIELDS}
                for k in ("from_id", "to_id", "n"):
                    try:
                        m[k] = int(m[k])
                    except (TypeError, ValueError):
                        m[k] = None
                out.append(m)
        return out

    def rewrite_marks(self, root, fn):
        """Output mutant helper: rewrite every marks file of a COPY through fn(list of raw row dicts)->list."""
        for p in self.mark_files(root):
            lines = open(p).read().splitlines()
            head = lines[0].split("\t")
            rows = fn([dict(zip(head, l.split("\t"))) for l in lines[1:]])
            with open(p, "w") as f:
                f.write("\t".join(head) + "\n")
                for r in rows:
                    f.write("\t".join(str(r.get(c, "")) for c in head) + "\n")

    def mcol(self, k):
        return self.impl.j["marks"]["cols"].get(k, k)

    def fsync_lines(self, seg):
        """[(batches_through, wall_ns)] from the segment's fsync log (INTERFACE_FEED_V2 row 6); None if absent."""
        fl = self.impl.j["fsync_log"]
        p = seg[:-len(".arrow")] + fl["suffix"]
        if not os.path.exists(p):
            return None
        lines = open(p).read().splitlines()
        head = lines[0].split("\t") if lines else []
        bi, wi = head.index(fl["batches_col"]), head.index(fl["wall_col"])
        return [(int(x.split("\t")[bi]), int(x.split("\t")[wi])) for x in lines[1:] if x.strip()]

    def alarms_text(self):
        return "".join(open(p).read() for p in glob.glob(os.path.join(self.health, self.impl.j["alarms_glob"])))

    def health_rows(self, path_glob=None):
        hf = self.impl.j["health_fields"]
        rows = []
        for p in sorted(glob.glob(path_glob or os.path.join(self.health, self.impl.j["health_glob"]))):
            for line in open(p):
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                rows.append({k: r.get(v) for k, v in hf.items()})
        return rows

    def key_cols(self, stream):
        return self.impl.j["keys"][stream]

    def ids(self, stream, coin, idcol, root=None, src=None):
        t, _ = self.live(stream, root)
        if t is None:
            return []
        c = t.column(self.impl.col("coin")).to_pylist()
        v = t.column(self.impl.col(idcol)).to_pylist()
        s = t.column(self.impl.col("src")).to_pylist() if src else [None] * len(v)
        return [x for cc, x, ss in zip(c, v, s) if cc == coin and (src is None or ss == src)]

    def wait_for(self, fn, timeout, step=0.25):
        t0 = time.time()
        while time.time() - t0 < timeout:
            r = fn()
            if r:
                return r
            time.sleep(step)
        return fn()


def read_segment(path):
    """(batches, error). Arrow IPC stream read to its last complete batch."""
    out, err = [], ""
    try:
        with open(path, "rb") as fh:
            r = ipc.open_stream(fh)
            while True:
                try:
                    out.append(r.read_next_batch())
                except StopIteration:
                    break
    except Exception as e:
        err = f"{type(e).__name__}: {str(e)[:120]}"
    return out, err


def rewrite_segment(path, fn, out_path=None):
    """Output mutant helper: rewrite one IPC segment through fn(table)->table."""
    bs, _ = read_segment(path)
    t = fn(pa.Table.from_batches(bs))
    with open(out_path or path, "wb") as fh:
        w = ipc.new_stream(fh, t.schema)
        w.write_table(t)
        w.close()


def copy_root(src, dst):
    shutil.copytree(src, dst)
    return dst


def continuity(ids, lo=None, hi=None):
    """ids of one coin: (missing count, duplicate count, first, last)."""
    if not ids:
        return 0, 0, None, None
    s = set(ids)
    lo = min(s) if lo is None else lo
    hi = max(s) if hi is None else hi
    missing = sum(1 for i in range(lo, hi + 1) if i not in s)
    dup = len(ids) - len(s)
    return missing, dup, lo, hi


def pctl(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    k = min(len(xs) - 1, max(0, int(round(p / 100 * (len(xs) - 1)))))
    return xs[k]


def emit(test_id, name, ok, meas, bar, impl, mutant, section, root):
    kv = " ".join(f"{k}={v}" for k, v in meas.items())
    line = f"{test_id} {'PASS' if ok else 'FAIL'} {name} {kv} (bar: {bar}) impl={impl} mutant={mutant or 'none'} [{section}]"
    print(line, flush=True)
    try:
        with open(os.path.join(root, "RESULTS.tsv"), "a") as f:
            f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{line}\n")
    except Exception:
        pass
    return line


def main(test_id, name, section, bar, run, toy_mutant=None, out_mutant=None):
    ap = argparse.ArgumentParser(description=f"{test_id} {name} [{section}]")
    ap.add_argument("--impl", default="toy")
    ap.add_argument("--mutant", default="", help="'toy' = the toy code mutant, 'out' = the output/env mutant, or a name")
    ap.add_argument("--base", default=os.environ.get("FEEDTEST_BASE", os.path.join(tempfile.gettempdir(), "feedtest_TEST1")))
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    mutant = a.mutant
    if mutant == "toy":
        mutant = f"toy:{toy_mutant}" if toy_mutant else ""
    elif mutant == "out":
        mutant = out_mutant or ""
    impl = Impl(a.impl)
    ctx = Ctx(impl, test_id, mutant, a.base, a.keep)
    try:
        ok, meas = run(ctx, mutant)
    except Exception as e:
        traceback.print_exc()
        emit(test_id, name, False, {"error": f"{type(e).__name__}:{str(e)[:80]}".replace(" ", "_")}, bar, impl.name,
             mutant, section, a.base)
        ctx.keep = True
        ctx.close()
        return 2
    emit(test_id, name, ok, meas, bar, impl.name, mutant, section, a.base)
    if not ok:
        ctx.keep = True
    ctx.close()
    return 0 if ok else 1
