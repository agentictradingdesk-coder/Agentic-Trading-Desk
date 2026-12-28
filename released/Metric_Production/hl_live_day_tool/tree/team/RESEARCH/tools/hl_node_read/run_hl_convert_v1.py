"""run_hl_convert_v1.py (BUILD1, 24 Oct 2026; README V1.3 DATA FLOW, the owner 07:30:14Z / 07:31:08Z / 07:31:52Z): THE ONE COMMAND that converts
a range of days, in the year build's pattern (team/LAYERS/scripts/year_v1/prefetch_raw_ahead_v1.py: copy ahead, .part then rename, no
waiting between days; the run_day RUN.log protocol: 'DAY <D> START', 'RAWCHECK <D> PASS', 'DAY <D> END', 'ONE COMMAND HL END').
Three stages at once, one day each:
  STAGE-IN (a thread, up to 2 days ahead): the day's hour files of both raw streams (+ D+1/0.lz4, the edge file) copied SEAGATE8 -> WDBLACK
           <work>/<run>/raw/..., each as .part, its sha16 compared with the source's, then renamed ('RAWCHECK <D> PASS')
  PROCESS: hl_node_read.convert(D, stream) for each stream from the staged copy into --out
  VERIFY + CLEAN: each written part re-read whole and its sha16 compared with its manifest; only then D's staged copies are REMOVED (LAB1
           ruling 09:42:33Z, the owner's data flow 07:30Z 'the data moved to WDBLACK gets deleted': the one exception to never-rm, for a
           staged copy whose SEAGATE8 original had the same sha16 at stage-in; each removal is logged with that sha16 in REMOVED.tsv);
           a failed day keeps its staged files for the rerun
At most 3 days sit on WDBLACK at once. The receipt (RECEIPT.tsv) has each day's seconds per stage and the idle seconds between days.
Before each day: labcore.jobgate.gate_wait (BACKFILL_GATE), and no day starts inside 23:30-00:15Z.
--out is REQUIRED and must not be the store until the release review (README section 8): a test root or scratch on WDBLACK.
USE (analyst venv, nice 10 WITHOUT taskpolicy -b, LAB1 08:25:35Z; 3 runs on disjoint day ranges, each its own --run): run_hl_convert_v1.py --first D --last D --out OUT [--streams fills,positions,ledger]
     [--raw /Volumes/SEAGATE8/volat_archive/hl_node_data] [--work ${DATA_DRIVE}/judge_scratch/work_HL] [--run ID]"""
import argparse, datetime as dt, hashlib, os, shutil, sys, threading, time

HERE = os.path.dirname(os.path.realpath(__file__)); TOOLS = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, TOOLS)
import hl_node_read as HL                                                        # noqa: E402

STORE = os.path.realpath(HL.OUT_ROOT)


from labcore.ids import sha16_file as sha16


def day_files(raw, day):
    """(relative path, source path) of the day's hour files of both raw streams and of D+1/0.lz4 (the edge file), those that exist"""
    out = []; nd = HL.next_day(day)
    for sd in sorted(set(HL.RAW_DIR.values())):
        for h in range(24):
            rel = os.path.join(sd, day, '%d.lz4' % h)
            if os.path.isfile(os.path.join(raw, rel)):
                out.append(rel)
        rel = os.path.join(sd, nd, '0.lz4')
        if os.path.isfile(os.path.join(raw, rel)):
            out.append(rel)
    return out


def quiet(now=None):
    n = now or dt.datetime.now(dt.timezone.utc); m = n.hour * 60 + n.minute
    return m >= 23 * 60 + 30 or m < 15


class Run(object):
    def __init__(self, o):
        self.o = o; self.dir = os.path.join(o.work, o.run); self.raw = os.path.join(self.dir, 'raw'); os.makedirs(self.raw, exist_ok=True)
        self.log = open(os.path.join(self.dir, 'RUN.log'), 'a', buffering=1); self.lock = threading.Lock()
        self.staged = {}; self.cv = threading.Condition(); self.t = {}; self.sha = {}

    def say(self, s):
        with self.lock:
            line = '%s %s' % (dt.datetime.now(dt.timezone.utc).strftime('%H:%M:%SZ'), s); self.log.write(line + '\n'); print(line, flush=True)

    def stage(self, day):
        t0 = time.time(); n = nb = 0
        for rel in day_files(self.o.raw, day):
            src = os.path.join(self.o.raw, rel); out = os.path.join(self.raw, rel)
            if os.path.isfile(out) and sha16(out) == sha16(src):
                self.sha[out] = sha16(out); continue                          # D+1/0 staged with D, or a rerun
            os.makedirs(os.path.dirname(out), exist_ok=True); part = out + '.part'
            with open(src, 'rb') as fi, open(part, 'wb') as fo:
                shutil.copyfileobj(fi, fo, 16 << 20)
            if sha16(part) != sha16(src):
                raise IOError('RAWCHECK %s FAIL: %s copy differs from the source' % (day, rel))
            os.replace(part, out); n += 1; nb += os.path.getsize(out)
            self.sha[out] = sha16(out)
        self.t.setdefault(day, {})['stage_s'] = time.time() - t0
        self.say('RAWCHECK %s PASS (%d files, %.2f GB staged)' % (day, n, nb / 1e9))

    def stager(self, days):
        for d in days:
            with self.cv:
                while len([x for x in self.staged if self.staged[x] != 'cleaned']) >= 3:     # at most 3 days on WDBLACK
                    self.cv.wait(5)
            try:
                self.stage(d); st = 'ok'
            except Exception as e:                                             # noqa: BLE001
                self.say('STAGE %s FAILED: %s' % (d, e)); st = 'failed'
            with self.cv:
                self.staged[d] = st; self.cv.notify_all()

    def clean(self, day):
        """remove D's staged copies (LAB1 09:42:33Z): only files checked by sha16 against their SEAGATE8 original at stage-in are removed,
        each logged (utc, path, sha16) in REMOVED.tsv; anything else is left and named"""
        rec = os.path.join(self.dir, 'REMOVED.tsv')
        for sd in sorted(set(HL.RAW_DIR.values())):
            p = os.path.join(self.raw, sd, day)
            if not os.path.isdir(p):
                continue
            for name in sorted(os.listdir(p)):
                f = os.path.join(p, name); h = self.sha.get(f)
                if h is None or not os.path.isfile(f) or sha16(f) != h:
                    self.say('CLEAN %s: %s kept (no stage-in sha16 match)' % (day, f)); continue
                os.remove(f)                                                   # the one exception to never-rm (LAB1 09:42:33Z)
                with open(rec, 'a') as r:
                    r.write('%s\t%s\t%s\n' % (dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), f, h))
                self.sha.pop(f, None)
            if not os.listdir(p):
                os.rmdir(p)

    def go(self, days):
        th = threading.Thread(target=self.stager, args=(days,), daemon=True); th.start(); prev_end = None; failed = 0
        for d in days:
            if failed >= 3:                                                   # LAB1 08:30Z MUST: kept failures fill the 3 staged slots
                self.say('ONE COMMAND HL FAILED: 3 failed days kept staged; stop (rerun after the cause is fixed)'); break
            with self.cv:
                while d not in self.staged:
                    self.cv.wait(5)
                st = self.staged[d]
            if st != 'ok':
                self.say('DAY %s SKIPPED: staging failed (kept for the rerun)' % d); failed += 1; continue
            while quiet():
                self.say('quiet window (day seal): waiting'); time.sleep(300)
            try:
                from labcore.jobgate import gate_wait
                gate_wait(job_id=os.environ.get('RUNNER_JOB_ID', 'hl_%s' % self.o.run))
            except ImportError as e:
                raise RuntimeError('NO_GATE: '+str(e)) from e
            t0 = time.time(); idle = 0.0 if prev_end is None else t0 - prev_end
            self.say('DAY %s START' % d); ok = True; mans = {}
            try:
                mans = HL.convert_many(d, self.o.streams, self.raw, self.o.out)
            except Exception as e:
                self.say('DAY %s FAILED: %s' % (d,e)); ok=False
            t1 = time.time()
            for s, m in mans.items():
                pp = os.path.join(self.o.out, s, 'day=%s' % d, 'part.parquet')
                if sha16(pp) != m['part_sha16']:
                    self.say('VERIFY %s %s FAIL: part differs from its manifest' % (d, s)); ok = False
            t2 = time.time()
            if ok:
                self.clean(d)
            else:
                failed += 1
            t3 = time.time(); prev_end = t3
            with self.cv:
                self.staged[d] = 'cleaned' if ok else 'failed'; self.cv.notify_all()
            r = self.t.setdefault(d, {})
            r.update(process_s=t1 - t0, verify_s=t2 - t1, clean_s=t3 - t2, idle_s=idle, ok=ok,
                     rows=';'.join('%s=%d' % (s, m['rows']) for s, m in mans.items()), holes=';'.join('%s=%s' % (s, m['hole_hours']) for s, m in mans.items()))
            with open(os.path.join(self.dir, 'RECEIPT.tsv'), 'a') as f:
                if f.tell() == 0:
                    f.write('day\tok\tstage_s\tprocess_s\tverify_s\tclean_s\tidle_s\trows\tholes\n')
                f.write('%s\t%s\t%.1f\t%.1f\t%.1f\t%.1f\t%.1f\t%s\t%s\n' % (d, ok, r.get('stage_s', -1), r['process_s'], r['verify_s'], r['clean_s'],
                                                                         r['idle_s'], r['rows'], r['holes']))
            self.say('DAY %s END %s (process %.0f s, idle %.0f s)' % (d, 'OK' if ok else 'FAILED (staged files kept)', r['process_s'], idle))
        last_next = HL.next_day(days[-1]) if days else None                    # LAB1 SHOULD: the last day's D+1/0.lz4 leaves WDBLACK too
        if last_next and failed == 0:
            self.clean(last_next)
        succeeded=sum(bool(r.get('ok')) for r in self.t.values())
        failed=len(days)-succeeded
        self.say('ONE COMMAND HL END ok=%d failed=%d' % (succeeded,failed))
        return 1 if failed else 0


def main(a):
    ap = argparse.ArgumentParser()
    ap.add_argument('--first', required=True); ap.add_argument('--last', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--streams', default='fills,positions,ledger'); ap.add_argument('--raw', default=HL.RAW_ROOT)
    ap.add_argument('--work', default='${DATA_DRIVE}/judge_scratch/work_HL'); ap.add_argument('--run', default=time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()))
    o = ap.parse_args(a); o.streams = o.streams.split(',')
    for endpoint in (o.first,o.last):
        for stream in o.streams:HL.preflight(endpoint,stream,o.raw,o.out)
    days = []; d = o.first
    while d <= o.last:
        days.append(d); d = HL.next_day(d)
    if not days:raise ValueError('BAD_DAY: empty/reversed range')
    for day in days:
        for stream in o.streams:HL.preflight(day,stream,o.raw,o.out)
    return Run(o).go(days)


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
