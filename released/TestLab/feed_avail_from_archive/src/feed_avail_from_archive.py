"""L5 entry: writes the arrival times of recorded hours, from their live parts or from their checked tar. ARCHITECTURE.md 7.1 has the command.

The next edition of feed_v17_3_avail.py. It never reads the machine's load. Exit 0: the run ended; 2: refused; 3: another run is at work."""
import argparse
import fcntl
import os
import resource
import shutil
import sys
import time

import faa_base as base
import faa_inputs as inputs
import faa_parts as parts
import faa_process as process
import faa_rules as rules
import faa_store as store

LOCK = '.lock_feed_avail_from_archive'


def say(*words):
    print(*words, flush=True)


def parse(argv):
    p = argparse.ArgumentParser(prog='feed_avail_from_archive', allow_abbrev=False)
    for name, what in (('root', 'the record, with live/ and sealed/'), ('out', 'where the side files and AVAIL.tsv are'), ('archive', 'the hour tars'),
                       ('work', 'the work folder'), ('twin', 'the folder of the released seal twin'), ('streams', 'names, comma separated')):
        p.add_argument('--' + name, required=True, help=what)
    p.add_argument('--held', help='a folder with live/ parts put back earlier')
    p.add_argument('--auto', action='store_true', help='find the missing hours')
    p.add_argument('--hours', help='named hours YYYYMMDDHH, comma separated')
    for name, default, what in (('back-hours', 240, 'how far --auto looks back'), ('live-keep-hours', 3, 'how long live parts stay after their hour'),
                                ('max-hours', 1, 'hours one --auto run makes'), ('max-seconds', 1200, 'no new stream after this in an --auto run')):
        p.add_argument('--' + name, type=int, default=default, help=what)
    p.add_argument('--code-sha16', default='', help="the edition's mark")
    return p.parse_args(argv)


def refusal(a):
    """why this call is refused, before any part is read or anything is written; '' when it is not"""
    if a.auto == bool(a.hours):
        return 'one of --auto and --hours is needed, not both'
    bad = [h for h in (a.hours or '').split(',') if a.hours and not rules.is_hour(h)]
    if bad:
        return 'not an hour YYYYMMDDHH: %r' % bad[0]
    for name, folder in (('--out', a.out), ('--work', a.work)):
        for place in filter(None, (a.root, a.held, a.archive)):
            inner, outer = os.path.realpath(folder), os.path.realpath(place)
            if os.path.commonpath([inner, outer]) == outer:
                return '%s %s is inside the source folder %s' % (name, folder, place)
    if not os.path.isfile(os.path.join(a.twin, base.TWIN_FILE)):
        return '--twin %s has no %s' % (a.twin, base.TWIN_FILE)
    return ''


def main(argv=None):
    a = parse(argv)
    why = refusal(a)
    twin = None if why else base.load_twin(a.twin)
    unknown = [s for s in a.streams.split(',') if s not in twin.B.BLOCKS] if twin else []
    if twin is None or unknown:
        say('REFUSED', why or 'the twin does not know the stream %r' % unknown[0])
        return 2
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(a.work, exist_ok=True)
    with open(os.path.join(a.out, LOCK), 'a') as one, open(os.path.join(a.work, LOCK), 'a') as two:
        try:
            fcntl.flock(one, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(two, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            say('LOCKED another run works on', a.out, 'or', a.work)
            return 3
        Run(a, twin).go()
    return 0


class Run:
    """one run under the lock; the wall clock is read once"""

    def __init__(self, a, twin):
        self.a, self.twin, self.now, self.begin = a, twin, time.time(), time.monotonic()
        self.streams = list(dict.fromkeys(a.streams.split(',')))
        self.lists = inputs.Lists(a.root, a.out)
        self.archive = inputs.Archive(a.archive)
        self.store = store.Store(a.out, self.lists, self.now)
        passed_over = self.store.passed_over(self.archive.tars) if a.auto else {}      # a person who names an hour has its tar read again
        self.parts = parts.Parts(a.root, a.held, a.work, self.archive, self.lists, passed_over)
        self.folder = os.path.join(a.work, 'run_%s_%d' % (time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(self.now)), os.getpid()))
        self.hours_behind = None                                    # not counted when the hours are named
        self.made = 0                                               # hours whose computing began

    def missing(self, hour):
        """{stream: its signed files that have no row with data}; --auto wants a stream only when its main file is one of them"""
        out = {}
        for stream in self.streams:
            files = [s for s in self.lists.signed(hour, rules.hour_add(hour, -1)) if s.stream == stream and not self.lists.has_row(s, with_data=True)]
            if (self.a.hours and files) or any(s.kind == 'main' for s in files):
                out[stream] = files
        return out

    def queue(self):
        """the wanted hours in the order they are tried; says BEHIND"""
        if self.a.hours:
            return [h for h in dict.fromkeys(self.a.hours.split(',')) if self.missing(h)]
        wanted = [h for h in rules.back_hours(self.now, self.a.back_hours) if self.lists.is_sealed(h) and self.missing(h)]
        self.hours_behind = rules.behind(wanted, self.now)
        if self.hours_behind:
            say('BEHIND %d hours, the oldest is %s' % (self.hours_behind, min(wanted)))
        leaving = {h for h in wanted if rules.leaves_soon(h, self.a.live_keep_hours, self.now) and self.is_live(h)}
        failed = self.store.failed_hours(self.now - self.a.back_hours * rules.HOUR_S)
        failed = {h: at for h, at in failed.items() if all(self.archive.changed_s(x) <= at for x in rules.trio(h))}
        return rules.order(wanted, leaving, failed)

    def is_live(self, hour):
        picks = [self.parts.pick(hour, hour, s) for s in self.missing(hour)]
        return all(isinstance(p, parts.Pick) and p.place == 'live' for p in picks)

    def late(self):
        return self.a.auto and self.made > 0 and time.monotonic() - self.begin >= self.a.max_seconds

    def go(self):
        say('TWIN', base.TWIN_FILE, base.file_sha256(os.path.join(self.a.twin, base.TWIN_FILE))[:16])
        for name in os.listdir(self.a.work):
            if name.startswith('run_'):
                shutil.rmtree(os.path.join(self.a.work, name))      # under the lock: the folder of a run that died
        queue = self.queue()
        self.keep_for(queue)
        tried = []
        for hour in queue:
            if self.late() or (self.a.auto and self.made >= self.a.max_hours):
                break
            try:
                if self.hour(hour):
                    tried.append(hour)
            finally:
                shutil.rmtree(self.folder, ignore_errors=True)
            self.keep_for([h for h in queue if h not in tried] + [h for h in tried if self.missing(h)])
        if not queue:
            say(base.NOTHING, 'every sealed hour asked for has its rows with data')
            self.store.run_rows([self.record('', '', 'none', base.Stop(base.NOTHING, ''))])
        self.store.write_runs()

    def keep_for(self, hours):
        """unpacked hours stay only while the next wanted hour reads them"""
        self.parts.keep_only(rules.trio(hours[0]) if hours else [])

    def record(self, stream, hour, source, stop, **more):
        return {'stream': stream, 'hour': hour, 'source': source, 'result': stop.word, 'reason': stop.reason, 'tar_files': '', 'tar_bytes_read': 0,
                'rows': 0, 'keys_missing': 0, 'keys_extra': 0, 'seconds_parts': 0.0, 'seconds_compute': 0.0, 'parts_unchecked': 0,
                'peak_memory_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, 'hours_behind': self.hours_behind,
                'code_sha16': self.a.code_sha16, **more}

    def hour(self, hour):
        """every missing stream of one hour; False when the time of the run was over before the last of them"""
        wanted, begin = self.missing(hour), time.monotonic()
        try:
            plans = self.parts.bring(hour, list(wanted), self.folder)
        except Exception as e:
            plans = dict.fromkeys(wanted, base.Stop(base.FAILED, 'getting the parts: %r' % e))
        seconds = time.monotonic() - begin
        self.note_tars(plans)
        ready = [s for s, plan in plans.items() if isinstance(plan, list)]
        for stream in wanted:
            if stream not in ready:
                self.tell(hour, stream, wanted[stream], 'none', plans[stream], seconds_parts=seconds)
        self.made += bool(ready)
        for n, stream in enumerate(ready):
            if n and self.late():
                say('BUDGET %d s are over: %s and what follows is left to the next run' % (self.a.max_seconds, stream), hour)
                break
            self.stream(hour, stream, wanted[stream], plans[stream], seconds)
        else:
            n = len(ready)
        if ready:
            self.store.write_runs()
        return n == len(ready)

    def note_tars(self, plans):
        """a refused tar is written down; one that was read well comes off the list"""
        for hour, member in self.parts.refused.items():
            self.store.mark_tar(self.archive.tars[hour], member)
        for hour in {p.hour for plan in plans.values() if isinstance(plan, list) for p in plan if p.place == 'tar'}:
            self.store.mark_tar(self.archive.tars[hour], None)

    def stream(self, hour, stream, signed, picks, seconds):
        begin = time.monotonic()
        stop, counts = base.Stop(base.DONE, ''), {}
        try:
            counts = process.make(self.twin, self.store, self.lists.sealed, self.folder, hour, signed, self.a.code_sha16)
        except Exception as e:
            stop = base.Stop(base.FAILED, '%s: %s' % (type(e).__name__, e))
        places = {{'kept': 'tar'}.get(p.place, p.place) for p in picks}
        from_tar = [p for p in picks if p.place in ('tar', 'kept')]
        read = [(self.parts.receipt(p.hour) or {})[parts.member(p.hour, n)][0] for p in picks if p.place == 'tar' for n in p.names]
        unchecked = sum(n.endswith(parts.ARROW) for p in picks if self.parts.receipt(p.hour) is None for n in p.names)
        self.tell(hour, stream, signed, places.pop() if len(places) == 1 else 'mixed', stop, seconds_parts=seconds,
                  seconds_compute=time.monotonic() - begin, tar_files=','.join(os.path.basename(self.archive.tars.get(p.hour, p.hour)) for p in from_tar), tar_bytes_read=sum(read),
                  parts_unchecked=unchecked, **counts)

    def tell(self, hour, stream, signed, source, stop, **more):
        """the log line and the run row of one stream-hour; lost parts are told in red and once in AVAIL.tsv"""
        say(*(['RED'] if stop.word == base.NO_PARTS else []), stop.word, stream, hour, stop.reason or 'from %s, %d rows' % (source, more.get('rows', 0)))
        for s in signed if stop.word == base.NO_PARTS else []:
            if not self.lists.has_row(s, with_data=False):
                self.store.add_row(s, ('-', '-', 0, '-', '-', '-', '-'), self.a.code_sha16, ' ' + base.NO_PARTS)
        self.store.run_rows([self.record(stream, hour, source, stop, **more)])


if __name__ == '__main__':
    sys.exit(main())
