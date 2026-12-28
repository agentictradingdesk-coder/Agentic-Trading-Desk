#!/usr/bin/env python3
"""handover_v1.py: the one handover and takeover tool for every volat-agent seat (seat-handover skill).
why: team/RESEARCH/plans/PLAN_HANDOVER_IMPL_20261105.md (STRATEGY, 5 Nov 2026; builds on SCOUT PLAN_HANDOVER_20261105).

  state check   <SEAT>                      schema, size (<= 3072 bytes), times from the clock, STATE vs its event log, agent.json in step
  state set     <SEAT> <field[.sub]> <value> value is JSON if it parses, else text; stamps updated_utc; logs the change
  state decide  <SEAT> "<exact words>" <utc>  DECISIONS.tsv row; STATE.decisions keeps the last 5 ids
  state block   <SEAT> "<reason>" | state unblock <SEAT>
  state receipt <SEAT>                      prints the exact shell line that makes a smoke receipt bound to seat, task, revision and command
  state close   <SEAT> --status READY --smoke-receipt <file> | --status BLOCKED|FAILED|INCOMPLETE --reason "..."
                                            never runs shell text from STATE; refuses without today's journal entry or with a silent live agent
  state supersede <SEAT> <decision id> "<by id or reason>"   an owner decision stops being IN_FORCE
  state render  <SEAT>                      writes NOW_<SEAT>.generated.md (or NOW_<SEAT>.md when it is already generated); fenced
  state init    <SEAT> <draft>              a seat's FIRST STATE.json; takeover of a seat without one prints the draft (FILL: fields)
  state recover <SEAT>                      rebuilds STATE.json and agent.json from the last full event in STATE_EVENTS.jsonl
  agents        register|report|done|lost <SEAT> <id> [text]   AGENTS_LIVE.tsv in the seat home
  wakeup        add <SEAT> <id> <fire_utc> <purpose> | done <SEAT> <id>
  takeover      <SEAT>                      prints the brief and writes NOTHING (read-only; --dry is accepted and means the same)
  takeover      <SEAT> --signon [--force-gone "<reason>"]   atomic sign-on after this session's readback OK (needs HANDOVER_SESSION)
  inbox         list <SEAT> | done <SEAT> <id12> "<receipt>" | baseline <SEAT> <utc> "<receipt>"
                                            every board line addressed to the seat (any recipient list, any age) stays pending until done;
                                            baseline marks each line stamped before <utc> done, one explicit row per line (migration only)
  op            intent <SEAT> <op_id> "<what>" | done <SEAT> <op_id> <job>   write-ahead record before a runner submit
                                            (op_id starts with the seat prefix, e.g. STR-OP1; put '# OP: <op_id>' in the job text)
Fencing: once a seat is signed on, every write needs HANDOVER_SESSION=<the signed-on session id>; export it once per session.
  readback      <SEAT> <file>               (needs HANDOVER_SESSION) checks the read-back, the probe and the STATE sha16 against the
                                            current state; writes this session's .readback_ok.<sid> and .gate_token.<sid>.json only
  gate          <SEAT> "<command>"          runs the FIRST action only if it equals STATE.next.command, the token is fresh, STATE is unchanged and no new board request arrived (GPT M5)
  drift         [--max-age-min 60] [--post] flags across every seat in SEATS.tsv (WAKE: requests a sleeping seat has not seen;
                                            MIGRATION PENDING; stale STATE; unasked block; silent agent); --post appends them to hb/DRIFT.txt
  index         build|check                 team/INDEX.md (<= 4096 bytes), dead paths
  sync          <skill>                     team/SKILLS/<skill>/SKILL.md vs volat_release/Skills/<skill>/SKILL.md byte-equal
Root: the forensics folder (4 levels above this file) or env HANDOVER_ROOT. Exit 1 on any refusal or flag.
"""
import contextlib, csv, datetime, fcntl, glob, hashlib, io, json, os, random, re, shlex, subprocess, sys, time

STATE_MAX, BRIEF_MAX, INDEX_MAX = 3072, 12288, 4096
EVENTS = 'STATE_EVENTS.jsonl'
APPROVERS = {'STRATEGY', 'GPT'}   # the owner 5 Nov 09:34 Berlin: GPT approves seat-handover; STRATEGY and GPT approve learning-loop packs
STOPWORDS = re.compile(r'\b(STOP|CANCEL|HOLD|WAIT|DO NOT)\b', re.I)   # V14-7: never settled by a baseline   # the durable record (GPT F3); STATE.json is its current projection, STATE_LOG.tsv a short human view
FOR_RE = re.compile(r'\bFOR\s+([A-Z][A-Z0-9_]*(?:\s*(?:,|/|&|\band\b)\s*[A-Z][A-Z0-9_]*)*)(?:\s+[A-Z][A-Z0-9_.-]*){0,3}(?=\s*:|\s+\(|\s+20\d\d-\d\d-\d\dT)')
FOR_SPAN = 100   # an addressing FOR clause starts in the first 100 characters; 'no new FOR X or FOR ALL after 10:00Z' in prose is not a request
REQUIRED = {'seat': str, 'updated_utc': str, 'goal': dict, 'intent': list, 'work_on': list, 'closed': list,
            'task': dict, 'next': dict, 'if_blocked': str, 'blocked': str, 'open_question': dict,
            'decisions': list, 'misreadings': list, 'contingencies': list, 'smoke': dict, 'links': dict}
SUB = {'goal': ('owner_words', 'utc', 'success'), 'task': ('id', 'aim', 'done_test'), 'next': ('command', 'expect'),
       'smoke': ('command', 'expect'), 'open_question': ('to', 'text', 'utc')}
DISTRACTORS = ['switch to other useful work until someone answers', 'start the next planned step anyway',
               'wait without asking anyone', 'rewrite STATE.json so the plan fits the surprise']
STAMP = re.compile(r'20\d\d-\d\d-\d\dT\d\d:\d\d(:\d\d)?Z')


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def utc(t=None):
    return (t or now()).strftime('%Y-%m-%dT%H:%M:%SZ')


def parse_utc(s):
    s = s.strip()
    for f in ('%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%dT%H:%MZ'):
        try:
            return datetime.datetime.strptime(s, f).replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            pass
    return None


def root():
    return os.environ.get('HANDOVER_ROOT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))


def fail(msg):
    print('REFUSED: ' + msg)
    sys.exit(1)


def seats():
    p = os.path.join(root(), 'team', 'SKILLS', 'seat-handover', 'SEATS.tsv')
    if not os.path.exists(p):
        fail('no SEATS.tsv at ' + p)
    rows = [r for r in csv.DictReader(open(p), delimiter='\t') if r.get('seat') and not r['seat'].startswith('#')]
    return {r['seat']: r for r in rows}


def home(seat):
    s = seats().get(seat)
    if not s:
        fail('seat %s is not in SEATS.tsv' % seat)
    return os.path.join(root(), s['home'])


def sha16(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]


_LOADED, _LOCKS = {}, {}


@contextlib.contextmanager
def seat_lock(seat):
    """V14-1: one exclusive lock per seat around every check-then-write (re-entrant inside one process)."""
    if _LOCKS.get(seat):
        _LOCKS[seat] += 1
        try:
            yield
        finally:
            _LOCKS[seat] -= 1
        return
    fd = os.open(os.path.join(home(seat), '.seat.lock'), os.O_RDWR | os.O_CREAT, 0o644)
    end = time.time() + float(os.environ.get('HANDOVER_LOCK_WAIT', '10'))
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            if time.time() > end:
                os.close(fd)
                fail('seat %s is busy (another tool write holds its lock): run it again' % seat)
            time.sleep(0.05)
    _LOCKS[seat] = 1
    try:
        yield
    finally:
        _LOCKS[seat] = 0
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def load(seat):
    p = os.path.join(home(seat), 'STATE.json')
    if not os.path.exists(p):
        fail('no STATE.json for %s at %s' % (seat, p))
    text = open(p).read()
    _LOADED[seat] = sha256_text(text)
    return json.loads(text)


def problems(st, seat):
    out = []
    for k, t in REQUIRED.items():
        if k not in st:
            out.append('missing field ' + k)
        elif not isinstance(st[k], t):
            out.append('field %s must be %s' % (k, t.__name__))
    for k, subs in SUB.items():
        if isinstance(st.get(k), dict):
            out += ['missing %s.%s' % (k, s) for s in subs if not str(st[k].get(s, '')).strip()]
    if st.get('seat') != seat:
        out.append('seat field %r is not %s' % (st.get('seat'), seat))
    t = parse_utc(str(st.get('updated_utc', '')))
    if not t:
        out.append('updated_utc is not a UTC stamp')
    elif t > now() + datetime.timedelta(seconds=5):
        out.append('updated_utc is later than the clock (a typed time)')
    for c in st.get('contingencies', []):
        if not (isinstance(c, dict) and c.get('if') and c.get('then')):
            out.append('each contingency needs if and then')
    if not st.get('contingencies'):
        out.append('at least one contingency (the probe needs it)')
    if 'FILL:' in dump(st):
        out.append('some fields still say FILL: (replace each with the real value)')
    size = len(dump(st).encode())
    if size > STATE_MAX:
        out.append('STATE is %d bytes, over %d' % (size, STATE_MAX))
    return out


def dump(st):
    return json.dumps(st, ensure_ascii=False, separators=(',', ':'))


def sha256_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


def fsync_dir(path):
    fd = os.open(os.path.dirname(os.path.abspath(path)), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def sync_existing(path):
    with open(path, 'rb') as f:
        os.fsync(f.fileno())
    fsync_dir(path)


def write_all(fd, buf):
    pos = 0
    while pos < len(buf):
        n = os.write(fd, buf[pos:])
        if n <= 0:
            raise OSError('short write made no progress')
        pos += n


def append_event(seat, ev, prev=''):
    """V14-2: one full JSON event per line, linked to the previous line by its sha256; every byte written (a short write
    continues, a zero write fails before the snapshot moves); fsynced, the folder too when the log is new."""
    p = os.path.join(home(seat), EVENTS)
    new = not os.path.exists(p)
    pre = ''
    if not new and os.path.getsize(p):
        with open(p, 'rb') as f:
            f.seek(-1, 2)
            pre = '' if f.read(1) == b'\n' else '\n'   # a torn last line from a crash never swallows the next event
    line = json.dumps(dict(ev, prev=prev), ensure_ascii=False, separators=(',', ':'))
    buf = (pre + line + '\n').encode()
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        done = 0
        while done < len(buf):
            k = os.write(fd, buf[done:])
            if k <= 0:
                raise OSError('event log write wrote nothing')
            done += k
        os.fsync(fd)
    finally:
        os.close(fd)
    if new:
        fsync_dir(p)
    return hashlib.sha256(line.encode()).hexdigest()


def read_events(seat):
    """The valid chain: each event's prev equals the sha256 of the previous valid line (events written before V1.5 carry no
    prev and are accepted before the first linked event), revisions rise by exactly one. Torn lines refuse. Returns (events, problem, last line sha)."""
    p = os.path.join(home(seat), EVENTS)
    evs, prob, last = [], '', ''
    if not os.path.exists(p):
        return evs, prob, last
    for n, raw in enumerate(open(p, 'rb').read().split(b'\n'), 1):
        if not raw.strip():
            continue
        try:
            ev = json.loads(raw)
        except ValueError:
            prob = 'event chain broken at line %d (malformed or torn record); preserve and reconcile' % n
            break
        if not isinstance(ev, dict) or not isinstance(ev.get('state'), dict):
            prob = 'event chain broken at line %d (no full state)' % n
            break
        if ev.get('sha256') != sha256_text(dump(ev['state']) + '\n'):
            # Legacy genesis may hash the original pretty projection. It can be read for
            # diagnosis but must not silently become a recovery authority.
            prob = 'event chain broken at line %d (state payload hash differs)' % n
            break
        if evs and 'prev' in evs[-1] and 'prev' not in ev:
            prob = 'event chain broken at line %d (missing prev after linked events)' % n
            break
        if 'prev' in ev and ev['prev'] != last:
            prob = 'event chain broken at line %d (prev does not match the line before)' % n
            break
        if evs and ev.get('revision') != evs[-1].get('revision', 0) + 1:
            prob = 'event chain broken at line %d (revision %s after %s)' % (n, ev.get('revision'), evs[-1].get('revision'))
            break
        evs.append(ev)
        last = hashlib.sha256(raw).hexdigest()
    return evs, prob, last


def last_event(seat):
    evs = read_events(seat)[0]
    return evs[-1] if evs else None


def write_atomic(path, text):
    tmp = '%s.tmp.%d' % (path, os.getpid())   # GPT: no two writers share one temp name
    with open(tmp, 'w') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    fsync_dir(path)


def log_problems(seat):
    """STATE.json against the last full event, and agent.json against STATE (both repairable with state recover)."""
    p = os.path.join(home(seat), 'STATE.json')
    evs, prob, _ = read_events(seat)
    out, ev = ([prob] if prob else []), (evs[-1] if evs else None)
    disk = open(p).read()
    if ev is not None and ev.get('revision', 0) > json.loads(disk).get('revision', 0):
        out.append('the event log is ahead of STATE (revision %s vs %s, an interrupted write): run state recover' % (ev.get('revision'), json.loads(disk).get('revision', 0)))
    elif ev is None:
        out.append('no %s yet (made by the next tool write)' % EVENTS)
    elif ev.get('sha256') and ev['sha256'] != sha256_text(disk):
        out.append('STATE.json differs from the last event (revision %s): run state recover, or a hand edit happened' % ev.get('revision'))
    aj = os.path.join(home(seat), 'agent.json')
    if os.path.exists(aj):
        try:
            if json.load(open(aj)).get('state_json_revision', json.loads(disk).get('revision')) != json.loads(disk).get('revision'):
                out.append('agent.json is behind STATE: run state recover')
        except ValueError:
            out.append('agent.json does not parse')
    return out


def save(seat, st, field, old):
    with seat_lock(seat):   # V14-1: owner, parent and publication in one critical section
        _save(seat, st, field, old)


def _save(seat, st, field, old):
    fence(seat)   # F4: ownership checked again at the commit, not only when the command started
    p = os.path.join(home(seat), 'STATE.json')
    raw = open(p).read()
    disk = json.loads(raw)
    if disk.get('revision', 0) != st.get('revision', 0) or (seat in _LOADED and _LOADED[seat] != sha256_text(raw)):
        fail('STATE changed under this command (disk revision %s, read %s): run it again' % (disk.get('revision', 0), st.get('revision', 0)))
    evs, prob, prev = read_events(seat)
    if prob:
        fail(prob + ': no write until the lead repairs the log')
    head = evs[-1] if evs else None
    if head is not None and head.get('revision', 0) > disk.get('revision', 0):
        fail('the event log is ahead of STATE (an interrupted write): run state recover first')
    if head is not None and head.get('sha256') and head['sha256'] != sha256_text(raw):
        fail('STATE.json differs from the last event (a hand edit?): run state recover first')
    st['updated_utc'] = utc()
    st['parent_revision'] = st.get('revision', 0)
    st['revision'] = st['parent_revision'] + 1
    bad = problems(st, seat)
    if bad:
        fail('; '.join(bad))
    if head is None:   # genesis: the snapshot as found, hashed in canonical form, so recover reproduces it exactly
        prev = append_event(seat, {'revision': disk.get('revision', 0), 'parent_revision': disk.get('parent_revision'), 'utc': utc(),
                                   'field': 'GENESIS', 'sha256': sha256_text(dump(disk) + '\n'), 'state': disk})
    text = dump(st) + '\n'
    append_event(seat, {'revision': st['revision'], 'parent_revision': st['parent_revision'], 'utc': st['updated_utc'],
                        'session': os.environ.get('HANDOVER_SESSION', ''), 'field': field, 'old': old, 'new': st_get(st, field),
                        'sha256': sha256_text(text), 'state': st}, prev)
    write_atomic(p, text)
    log(seat, 'STATE_LOG.tsv', ['utc', 'field', 'old', 'new'], [st['updated_utc'], field, short(old), short(st_get(st, field))])
    compat(seat, st)
    print('STATE %s %s revision %s, %s bytes sha16 %s' % (seat, field, st['revision'], len(dump(st).encode()), sha16(p)))


def compat(seat, st):
    """GPT M8: keep agent.json (read by research-learning-loop lint.py) in step with STATE, same revision."""
    aj = os.path.join(home(seat), 'agent.json')
    if not os.path.exists(aj):
        return
    try:
        j = json.load(open(aj))
    except ValueError:
        return
    j['updated_utc'] = st['updated_utc']
    j['status'] = 'BLOCKED: ' + st['blocked'] if st.get('blocked') else 'ACTIVE (seat-handover STATE.json revision %s)' % st.get('revision')
    j['doing'] = st['task']['aim']
    j['handover'] = {'doing': '%s: %s' % (st['task']['id'], st['task']['aim']), 'next': [st['next']['command']],
                     'blocked_on': [st['blocked']] if st.get('blocked') else [], 'files': [os.path.relpath(os.path.join(home(seat), 'STATE.json'), root())]}
    j['state_json_revision'] = st.get('revision')
    write_atomic(aj, json.dumps(j, ensure_ascii=False, indent=1) + '\n')


def short(v):
    """Human view only (STATE_LOG.tsv); the full value is in STATE_EVENTS.jsonl."""
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = s.replace('\t', ' ').replace('\n', ' ')
    return s if len(s) <= 300 else s[:280] + ' ...[full in %s]' % EVENTS


def smoke_deps(st):
    """Bind direct paths, local -m entry points and explicitly declared indirect dependencies.
    This is declared dependency checking, not an automatic transitive-import proof."""
    try:
        toks = shlex.split(st['smoke']['command'])
    except ValueError:
        fail('smoke command has invalid shell quoting')
    declared = st['smoke'].get('dependencies', [])
    if not isinstance(declared, list) or any(not isinstance(x, str) for x in declared):
        fail('smoke.dependencies must be a list of exact file paths')
    names = set(declared)
    names.update(t for t in toks if os.path.isfile(os.path.join(root(), t)))
    for i, t in enumerate(toks[:-1]):
        if t == '-m':
            mod = toks[i + 1]
            if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.]*', mod):
                fail('smoke module name cannot be resolved')
            rel = mod.replace('.', '/')
            found = [q for q in (rel + '.py', rel + '/__main__.py', rel + '/__init__.py') if os.path.isfile(os.path.join(root(), q))]
            if not found and not declared:
                fail('smoke -m needs exact smoke.dependencies for its installed module and inputs')
            names.update(found)
    if any(not os.path.isfile(os.path.join(root(), t)) for t in names):
        fail('smoke dependency missing: ' + ', '.join(sorted(names)))
    return 'deps: ' + (' '.join('%s=%s' % (t, sha16(os.path.join(root(), t))) for t in sorted(names)) or 'none')


def receipt_problems(seat, st, rc):
    lines_ = [l.rstrip('\n') for l in open(rc, errors='replace')] if rc and os.path.exists(rc) else []
    while lines_ and not lines_[-1].strip():
        lines_.pop()
    want = ['receipt: %s task %s revision %s' % (seat, st['task']['id'], st.get('revision', 0)), 'command: ' + st['smoke']['command'], smoke_deps(st)]
    how = ' (make it with the line printed by: handover_v1.py state receipt %s)' % seat
    if len(lines_) < 5:
        return ['a smoke receipt is needed' + how]
    if lines_[:2] != want[:2]:
        return ['the receipt is for %r, not %r: foreign or stale%s' % (' | '.join(lines_[:2])[:160], ' | '.join(want[:2])[:160], how)]
    if lines_[2] != want[2]:
        return ['the smoke code changed since the receipt (%s now %s): run the smoke again' % (lines_[2][:120], want[2][:120])]
    if lines_[-1].strip() != 'rc 0':
        return ['the smoke failed: receipt ends %r, not rc 0' % lines_[-1][:40]]
    if not any(st['smoke']['expect'] in l for l in lines_[3:-1]):
        return ['the smoke output has no line with %r' % st['smoke']['expect']]
    if os.path.getmtime(rc) < now().timestamp() - 3600:
        return ['the smoke receipt is over an hour old: run the smoke again']
    return []


def sid_tag(sid):
    return re.sub(r'[^\w.-]', '_', sid)


def st_get(st, field):
    v = st
    for part in field.split('.'):
        v = v.get(part) if isinstance(v, dict) else None
    return v


def log(seat, name, header, row):
    p = os.path.join(home(seat), name)
    new = not os.path.exists(p)
    if not new:
        rows(seat, name)   # a crash-torn table is not an empty log
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    if new:
        w.writerow(header)
    w.writerow(row)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        write_all(fd, buf.getvalue().encode())
        os.fsync(fd)
    finally:
        os.close(fd)
    fsync_dir(p)


def rows(seat, name):
    p = os.path.join(home(seat), name)
    if not os.path.exists(p):
        return []
    text = open(p).read()
    schemas = {
        'OPS.tsv': ['id', 'status', 'utc', 'text'],
        'STATE_LOG.tsv': ['utc', 'field', 'old', 'new'],
        'DECISIONS.tsv': ['id', 'utc', 'words', 'status', 'logged_utc'],
        'INBOX.tsv': ['id', 'status', 'utc', 'receipt'],
        'AGENTS_LIVE.tsv': ['id', 'status', 'last_utc', 'text'],
        'WAKEUPS.tsv': ['id', 'fire_utc', 'purpose', 'status', 'logged_utc']}
    if not text or not text.endswith('\n'):
        fail(name + ' is incomplete: preserve and reconcile before another action')
    try:
        reader = csv.DictReader(io.StringIO(text), delimiter='\t', strict=True)
        if name in schemas and reader.fieldnames != schemas[name]:
            fail(name + ' header invalid: preserve and reconcile')
        result = list(reader)
        if any(None in row or any(value is None for value in row.values()) for row in result):
            fail(name + ' has an incomplete row: preserve and reconcile')
    except csv.Error as e:
        fail(name + ' malformed: ' + str(e))
    return result


def fence(seat):
    act = os.path.join(home(seat), 'ACTIVE_AGENT')
    if os.path.exists(act):
        sid = (open(act).read().split() or [''])[0]
        if os.environ.get('HANDOVER_SESSION') != sid:
            fail('seat %s is signed on by session %s: writes need HANDOVER_SESSION=%s (or that session signs off)' % (seat, sid, sid))


def latest(rows_, key='id'):
    last = {}
    for r in rows_:
        last[r[key]] = r
    return list(last.values())


# ---- state ------------------------------------------------------------------------------------------------
def state(args):
    if len(args) < 2:
        fail('usage: state check|set|decide|block|unblock|receipt|close|supersede|render|recover <SEAT> ...')
    cmd, seat = args[0], args[1]
    if cmd == 'check':
        bad = problems(load(seat), seat) + [x for x in log_problems(seat) if not x.startswith('no ' + EVENTS)]
        if bad:
            fail('; '.join(bad))
        print('STATE OK %s %d bytes, revision %s' % (seat, len(dump(load(seat)).encode()), load(seat).get('revision', 0)))
        return
    if cmd == 'init':
        return init(seat, args)
    if cmd == 'recover':
        with seat_lock(seat):
            fence(seat)
            evs, prob, _ = read_events(seat)
            if prob:
                fail(prob + ': recover refuses; the lead repairs the log')
            if not evs or 'state' not in evs[-1]:
                fail('no full event to recover from in ' + EVENTS)
            ev = evs[-1]
            p = os.path.join(home(seat), 'STATE.json')
            text = dump(ev['state']) + '\n'
            if os.path.exists(p):
                try:
                    current_revision = json.load(open(p)).get('revision', 0)
                except ValueError:
                    current_revision = -1
                if current_revision > ev.get('revision', 0):
                    fail('STATE is ahead of the verified event log: preserve both and reconcile; no rollback')
            if ev.get('sha256') and sha256_text(text) != ev['sha256']:
                fail('the last event does not reproduce its own sha256: do not trust it, ask the lead')
            if not os.path.exists(p) or open(p).read() != text:
                write_atomic(p, text)
                log(seat, 'STATE_LOG.tsv', ['utc', 'field', 'old', 'new'], [utc(), 'RECOVERED', '', 'revision %s from %s' % (ev['revision'], EVENTS)])
            sync_existing(os.path.join(home(seat), EVENTS))
            sync_existing(p)
            compat(seat, ev['state'])
            print('RECOVERED %s revision %s sha16 %s' % (seat, ev['revision'], sha16(p)))
        return
    st = load(seat)
    if cmd == 'receipt':
        f = os.path.join(home(seat), 'SMOKE_RECEIPT.txt')
        head = 'receipt: %s task %s revision %s' % (seat, st['task']['id'], st.get('revision', 0))
        print('{ printf "%%s\\n" %s %s %s; ( %s ); echo "rc $?"; } > %s 2>&1' % (
            shlex.quote(head), shlex.quote('command: ' + st['smoke']['command']), shlex.quote(smoke_deps(st)), 'bash -o pipefail -c ' + shlex.quote(st['smoke']['command']), shlex.quote(f)))
        print('# then: handover_v1.py state close %s --status READY --smoke-receipt %s' % (seat, f))
        return
    fence(seat)   # F4: every other state command writes something, render included
    if cmd == 'set':
        if len(args) < 4:
            fail('usage: state set <SEAT> <field> <value>')
        field, raw = args[2], args[3]
        if field in ('updated_utc', 'seat', 'revision', 'parent_revision'):
            fail(field + ' is set by the tool, never by hand')
        try:
            val = json.loads(raw)
        except ValueError:
            val = raw
        parts, d = field.split('.'), st
        for p in parts[:-1]:
            d = d.setdefault(p, {})
        old = d.get(parts[-1])
        d[parts[-1]] = val
        save(seat, st, field, old)
    elif cmd == 'decide':
        if len(args) < 4:
            fail('usage: state decide <SEAT> "<exact words>" <utc>')
        words, t = args[2], parse_utc(args[3])
        if not t or t > now():
            fail('decision utc must be a past UTC stamp')
        did = 'D' + t.strftime('%Y%m%d%H%M') + '_' + hashlib.sha256(words.encode()).hexdigest()[:4]
        log(seat, 'DECISIONS.tsv', ['id', 'utc', 'words', 'status', 'logged_utc'], [did, utc(t), words.replace('\t', ' '), 'IN_FORCE', utc()])
        old = list(st.get('decisions', []))
        st['decisions'] = (old + [did])[-5:]
        save(seat, st, 'decisions', old)
    elif cmd == 'block':
        if len(args) < 3:
            fail('usage: state block <SEAT> "<reason>"')
        old = st.get('blocked', '')
        st['blocked'] = utc() + ' ' + args[2]
        save(seat, st, 'blocked', old)
        print('ASK within 30 minutes: ' + st.get('if_blocked', ''))
    elif cmd == 'unblock':
        old = st.get('blocked', '')
        st['blocked'] = ''
        save(seat, st, 'blocked', old)
    elif cmd == 'supersede':
        if len(args) < 4:
            fail('usage: state supersede <SEAT> <decision id> "<by id or reason>"')
        if args[2] not in [d['id'] for d in rows(seat, 'DECISIONS.tsv')]:
            fail('no decision ' + args[2])
        log(seat, 'DECISIONS.tsv', ['id', 'utc', 'words', 'status', 'logged_utc'], [args[2], '', args[3][:200], 'REPLACED', utc()])
        print('decision %s REPLACED' % args[2])
    elif cmd == 'close':
        status = args[args.index('--status') + 1] if '--status' in args and len(args) > args.index('--status') + 1 else ''
        if status not in ('READY', 'BLOCKED', 'FAILED', 'INCOMPLETE'):
            fail('close needs --status READY|BLOCKED|FAILED|INCOMPLETE')
        bad = problems(st, seat)
        reason = ''
        if status == 'READY':
            rc = args[args.index('--smoke-receipt') + 1] if '--smoke-receipt' in args and len(args) > args.index('--smoke-receipt') + 1 else ''
            bad += ['READY: ' + x for x in receipt_problems(seat, st, rc)]
        else:
            reason = args[args.index('--reason') + 1] if '--reason' in args and len(args) > args.index('--reason') + 1 else ''
            if not reason:
                bad.append(status + ' needs --reason')
        today = now().strftime('%Y-%m-%d')
        js = glob.glob(os.path.join(home(seat), 'JOURNAL*.md'))
        if not any(today in open(j, errors='replace').read() for j in js):
            bad.append('no journal entry with today\'s date ' + today)
        for a in agents_now(seat):
            if a['status'] == 'LIVE' and age_min(a['last_utc']) > 30:
                bad.append('agent %s LIVE with no report for %d min' % (a['id'], age_min(a['last_utc'])))
        if bad:
            fail('close: ' + '; '.join(bad))
        a = os.path.join(home(seat), 'ACTIVE_AGENT')
        with seat_lock(seat):
            fence(seat)
            if os.path.exists(a):
                os.replace(a, a + '.signed_off_' + utc().replace(':', ''))
        log(seat, 'STATE_LOG.tsv', ['utc', 'field', 'old', 'new'], [utc(), 'SIGNOFF', '', (status + ' ' + reason)[:200]])
        print('CLOSED %s %s: sign-off logged; wake-ups pending: %s' % (seat, status, [w['id'] for w in wakeups_now(seat)]))
    elif cmd == 'render':
        render(seat, st)
    else:
        fail('unknown state command ' + cmd)


def render(seat, st):
    head = '<!-- GENERATED from STATE.json by handover_v1.py; never edit by hand -->'
    lines = [head, '# NOW_%s (generated %s)' % (seat, utc()), '', '## GOAL', '%s (%s)' % (st['goal']['owner_words'], st['goal']['utc']),
             'Success: ' + st['goal']['success'], '', '## INTENT'] + ['- ' + x for x in st['intent']]
    for k, title in (('work_on', 'WORK ON'), ('closed', 'CLOSED'), ('misreadings', 'MISREADINGS TO AVOID')):
        lines += ['', '## ' + title] + ['- ' + x for x in st[k]]
    lines += ['', '## TASK', '%s: %s (done when: %s)' % (st['task']['id'], st['task']['aim'], st['task']['done_test']),
              '', '## NEXT STEP', '`%s` -> %s' % (st['next']['command'], st['next']['expect']),
              '', '## IF BLOCKED', st['if_blocked'] + ('  NOW BLOCKED: ' + st['blocked'] if st['blocked'] else ''),
              '', '## IF SOMETHING UNEXPECTED'] + ['- if %s: %s' % (c['if'], c['then']) for c in st['contingencies']]
    lines += ['', '## OPEN QUESTION', '%s: %s (%s)' % (st['open_question']['to'], st['open_question']['text'], st['open_question']['utc']),
              '', '## SMOKE (reproduce first)', '`%s` -> %s' % (st['smoke']['command'], st['smoke']['expect']), '', '## LINKS'] + \
             ['- %s: %s' % (k, v) for k, v in st['links'].items()]
    p = os.path.join(home(seat), 'NOW_%s.md' % seat)
    if not (os.path.exists(p) and open(p).readline().startswith(head)):
        p = os.path.join(home(seat), 'NOW_%s.generated.md' % seat)
    open(p, 'w').write('\n'.join(lines) + '\n')
    print('rendered ' + p)


def age_min(s):
    t = parse_utc(s or '')
    return int((now() - t).total_seconds() // 60) if t else 10 ** 6


# ---- agents and wake-ups ----------------------------------------------------------------------------------
def agents(args):
    if len(args) < 3:
        fail('usage: agents register|report|done|lost <SEAT> <id> [text]')
    cmd, seat, aid, text = args[0], args[1], args[2], (args[3] if len(args) > 3 else '')
    fence(seat)
    if cmd == 'register' and not aid.upper().startswith(seat[:3].upper() + '-'):
        fail('agent id must carry the seat prefix, for example %s-A12' % seat[:3].upper())
    status = {'register': 'LIVE', 'report': 'LIVE', 'done': 'DONE', 'lost': 'LOST'}.get(cmd)
    if not status:
        fail('unknown agents command ' + cmd)
    known = [a for a in rows(seat, 'AGENTS_LIVE.tsv') if a['id'] == aid]
    if cmd != 'register' and not known:
        fail('agent %s was never registered' % aid)
    log(seat, 'AGENTS_LIVE.tsv', ['id', 'status', 'last_utc', 'text'], [aid, status, utc(), text.replace('\t', ' ')[:300]])
    print('agent %s %s' % (aid, status))


def agents_now(seat):
    last = {}
    for a in rows(seat, 'AGENTS_LIVE.tsv'):
        prev = last.get(a['id'], {})
        if a['status'] == 'LIVE' and prev.get('first_text'):
            a['first_text'] = prev['first_text']
        else:
            a['first_text'] = prev.get('first_text') or a['text']
        last[a['id']] = a
    return list(last.values())


def wakeup(args):
    if len(args) < 3:
        fail('usage: wakeup add <SEAT> <id> <fire_utc> <purpose> | wakeup done <SEAT> <id>')
    cmd, seat, wid = args[0], args[1], args[2]
    fence(seat)
    if cmd == 'add':
        if len(args) < 5 or not parse_utc(args[3]):
            fail('usage: wakeup add <SEAT> <id> <fire_utc> <purpose>')
        log(seat, 'WAKEUPS.tsv', ['id', 'fire_utc', 'purpose', 'status', 'logged_utc'], [wid, args[3], args[4][:200], 'ARMED', utc()])
    elif cmd == 'done':
        log(seat, 'WAKEUPS.tsv', ['id', 'fire_utc', 'purpose', 'status', 'logged_utc'], [wid, '', '', 'DONE', utc()])
    else:
        fail('unknown wakeup command ' + cmd)
    print('wakeup %s %s' % (wid, cmd))


def wakeups_now(seat):
    last = {}
    for w in rows(seat, 'WAKEUPS.tsv'):
        if w['status'] == 'DONE' and w['id'] in last:
            last[w['id']]['status'] = 'DONE'
        else:
            last[w['id']] = dict(w)
    return [w for w in last.values() if w['status'] == 'ARMED']


# ---- takeover ---------------------------------------------------------------------------------------------
def last_signoff(seat):
    t = None
    for r in rows(seat, 'STATE_LOG.tsv'):
        if r['field'] in ('SIGNOFF', 'SIGNON'):
            t = r['utc']
    return t


def keyed_terminal(jobfile):
    """Exact runner status, independent of a stale queue placement. Invalid is UNKNOWN."""
    stem = os.path.basename(jobfile).removesuffix('.job.sh')
    queue = os.path.dirname(os.path.dirname(jobfile))
    status = os.path.join(queue, 'logs', stem + '.status')
    if not os.path.isfile(status):
        return None
    try:
        raw = open(status).read()
        if not raw.endswith('\n'):
            return None
        fields = {}
        for line in raw.splitlines():
            key, value = line.split('=', 1)
            if key in fields:
                return None
            fields[key] = value
        if fields.get('job') != stem or not re.fullmatch(r'-?\d+', fields.get('exit', '')):
            return None
        started, ended = int(fields['started']), int(fields['ended'])
        if not 0 < started <= ended:
            return None
        return str(int(fields['exit']))
    except (ValueError, KeyError, OSError):
        return None


def job_verdict(rcs):
    if not rcs:
        return 'UNKNOWN (no valid terminal receipt)'
    if any(x != '0' for x in rcs):
        return 'rc %s FAILED%s' % ([x for x in rcs if x != '0'][-1], ' (CONFLICT: also rc 0)' if '0' in rcs else '')
    return 'rc 0 VERIFIED'


def terminal_rcs(rr, n):
    rcs = []
    receipts = glob.glob(os.path.join(root(), 'team', 'RESEARCH', 'PLAYGROUND', 'tools', '*', 'receipts', '*', 'J' + n, 'JOB_RESULT.txt'))
    for lg in glob.glob(os.path.join(rr, 'Q_*', 'logs', n + '_*.log')) + glob.glob(os.path.join(rr, 'Q_*', 'logs', n + '_*.status')) + receipts:
        rcs += re.findall(r'\bjob\s+' + re.escape(n) + r'\s+rc\s+(-?\d+)', open(lg, errors='replace').read())
    for jf in glob.glob(os.path.join(rr, 'Q_*', '*', n + '_*.job.sh')):
        rc = keyed_terminal(jf)
        if rc is not None:
            rcs.append(rc)
    return rcs


def runner_jobs(seat, hours=48):
    rr = os.path.join(root(), 'orch1_20260817', 'runner')
    if not os.path.isdir(os.path.join(rr, 'job_claims')):
        return None
    out = []
    claims = glob.glob(os.path.join(rr, 'job_claims', 'J*.claim'))
    claims.sort(key=lambda c: int(re.sub(r'\D', '', os.path.basename(c)) or 0))
    for c in claims[-400:]:
        try:
            lane, t = open(c).read().strip().split('\t')[:2]
        except ValueError:
            continue
        if not lane.upper().startswith(seat.upper()) or age_min(t) > hours * 60:
            continue
        n = os.path.basename(c)[1:-6]
        where = 'CLAIMED'
        for q in glob.glob(os.path.join(rr, 'Q_*')):
            for state_ in ('IN', 'RUN', 'DONE', 'HELD'):
                if glob.glob(os.path.join(q, state_, n + '_*')):
                    where = '%s/%s' % (os.path.basename(q), state_)
        rcs = terminal_rcs(rr, n)
        verdict = job_verdict(rcs)
        if not where.endswith('DONE'):
            verdict = verdict + ' (STALE QUEUE placement)' if rcs else 'not finished'
        out.append((n, lane, where, verdict))
    have = {o[0] for o in out}
    for f in glob.glob(os.path.join(rr, 'Q_*', '*', '*.job.sh')):   # GPT: an old in-flight job is never missed
        qs = os.path.basename(os.path.dirname(f))
        n = os.path.basename(f).split('_')[0]
        if qs in ('IN', 'RUN', 'HELD') and n not in have and n.isdigit():
            c = os.path.join(rr, 'job_claims', 'J%s.claim' % n)
            lane = (open(c).read().split('\t') or [''])[0].strip() if os.path.exists(c) else ''
            if lane.upper().startswith(seat.upper()):
                rcs = terminal_rcs(rr, n)
                verdict = job_verdict(rcs) + ' (STALE QUEUE placement)' if rcs else 'not finished'
                out.append((n, lane, '%s/%s' % (os.path.basename(os.path.dirname(os.path.dirname(f))), qs), verdict))
                have.add(n)
    return out


def ops_now(seat):
    rr = os.path.join(root(), 'orch1_20260817', 'runner')
    out = []
    for o in latest(rows(seat, 'OPS.tsv')):
        if o['status'] == 'DONE':
            continue
        found = []
        pat = re.compile(r'^\s*#\s*OP:\s*' + re.escape(o['id']) + r'\s*$', re.M)   # F5: the whole OP field, exact id
        for f in glob.glob(os.path.join(rr, 'Q_*', '*', '*.job.sh')):
            if age_min(utc(datetime.datetime.fromtimestamp(os.path.getmtime(f), datetime.timezone.utc))) > 7 * 1440:
                continue
            if pat.search(open(f, errors='replace').read()):
                found.append(os.path.relpath(f, rr))
        if not found:
            res = 'IN_DOUBT: no job carries this OP id; check before any resubmit'
        elif len(found) > 1:
            res = 'CONFLICT: %d jobs carry this OP id (%s); never resubmit, ask the lead' % (len(found), ', '.join(sorted(found)))
        else:
            res = found[0]
        out.append((o['id'], o['text'], res))
    return out


def op(args):
    if len(args) < 3:
        fail('usage: op intent <SEAT> <op_id> "<what>" | op done <SEAT> <op_id> <job>')
    cmd, seat, oid = args[0], args[1], args[2]
    fence(seat)
    if not oid.upper().startswith(seat[:3].upper() + '-'):
        fail('op id must carry the seat prefix, for example %s-OP1 (so no other seat can collide with it)' % seat[:3].upper())
    if cmd == 'intent':
        log(seat, 'OPS.tsv', ['id', 'status', 'utc', 'text'], [oid, 'INTENT', utc(), (args[3] if len(args) > 3 else '')[:200]])
    elif cmd == 'done':
        log(seat, 'OPS.tsv', ['id', 'status', 'utc', 'text'], [oid, 'DONE', utc(), (args[3] if len(args) > 3 else '')[:200]])
    else:
        fail('unknown op command ' + cmd)
    print('op %s %s' % (oid, cmd))


def recipients(line):
    out = set()
    for m in FOR_RE.finditer(line[:FOR_SPAN + 60]):
        if m.start() > FOR_SPAN:
            break
        out |= {x for x in re.split(r'\s*(?:,|/|&|\band\b)\s*', m.group(1)) if x}
    return out


_BOARD = None


def board_index():
    """Every board line that names any recipient, read once per run: (id, where, utc, text, recipients)."""
    global _BOARD
    if _BOARD is None:
        _BOARD = []
        for b in sorted(glob.glob(os.path.join(root(), 'hb', '*.txt'))):
            for n, line in enumerate(open(b, errors='replace'), 1):
                if 'FOR' in line:
                    who = recipients(line)
                    if who:
                        m = STAMP.search(line)
                        _BOARD.append((hashlib.sha256(line.strip().encode()).hexdigest()[:12], '%s:%d' % (os.path.relpath(b, root()), n),
                                       m.group(0) if m else '', line.strip(), who))
    return _BOARD


def stamp_t(s):
    """A board stamp with or without seconds, as a time (None if absent)."""
    return parse_utc(s) if s else None


def last_post(seat):
    """Newest stamp on the seat's own board (dashed or compact form), or None."""
    s = seats().get(seat, {})
    b = os.path.join(root(), s.get('board', ''))
    if not s or not os.path.isfile(b):
        return None
    best = None
    for line in open(b, errors='replace').readlines()[-300:]:
        m = STAMP.search(line) or re.search(r'(20\d\d)(\d\d)(\d\d)T(\d\d)(\d\d)(\d\d)Z', line)
        if m:
            t = parse_utc(m.group(0)) if m.re is STAMP else parse_utc('%s-%s-%sT%s:%s:%sZ' % m.groups())
            best = max(best, t) if (best and t) else (t or best)
    return best


def board_pending(seat):
    """F7: every board line addressed to the seat or ALL (any recipient list, any age) is pending until INBOX.tsv marks
    its identity DONE. Nothing is dropped for age or for display: the brief shows all ids, inbox list shows full lines."""
    rs = rows(seat, 'INBOX.tsv') if os.path.isdir(home(seat)) else []
    done = {r['id'] for r in rs if r['status'] == 'DONE' and not r.get('receipt', '').startswith('baseline ')}
    seen_ids = {r['id'] for r in rs if r['status'] == 'SEEN' or (r['status'] == 'DONE' and r.get('receipt', '').startswith('baseline '))}
    out, seen = [], set()
    for hid, where, t, text, who in board_index():
        if (seat in who or 'ALL' in who) and hid not in done and hid not in seen:
            seen.add(hid)
            out.append({'id': hid, 'where': where, 'utc': t, 'text': text, 'seen': hid in seen_ids and not STOPWORDS.search(text)})
    return sorted(out, key=lambda q: utc(stamp_t(q['utc'])) if stamp_t(q['utc']) else '')   # oldest first, unstamped first


def inbox(args):
    if len(args) < 2 or args[0] not in ('list', 'done', 'baseline'):
        fail('usage: inbox list <SEAT> | inbox done <SEAT> <id12> "<receipt>" | inbox baseline <SEAT> <utc> "<receipt>"')
    cmd, seat = args[0], args[1]
    pend = board_pending(seat)
    if cmd == 'list':
        for p in pend:
            print('%s %s %s%s' % (p['id'], p['where'], 'SEEN ' if p.get('seen') else '', p['text']))
        print('%d pending for %s' % (len(pend), seat))
        return
    fence(seat)
    if len(args) < 4 or not args[3].strip():
        fail('inbox %s needs a receipt (what answered it)' % cmd)
    if cmd == 'done':
        if args[2] not in {p['id'] for p in pend}:
            fail('%s is not a pending request id for %s (see: inbox list %s)' % (args[2], seat, seat))
        log(seat, 'INBOX.tsv', ['id', 'status', 'utc', 'receipt'], [args[2], 'DONE', utc(), args[3][:200]])
        print('inbox %s DONE' % args[2])
        return
    t = parse_utc(args[2])
    if not t or t > now():
        fail('baseline utc must be a past UTC stamp (the time this seat last read its whole board)')
    n = 0
    for p in pend:
        pt = parse_utc(p['utc']) if p['utc'] else None
        if pt is None or pt < t:
            if STOPWORDS.search(p['text']):
                continue   # a stop, cancel or hold is never settled by a read time
            log(seat, 'INBOX.tsv', ['id', 'status', 'utc', 'receipt'], [p['id'], 'SEEN', utc(), ('baseline %s: %s' % (args[2], args[3]))[:200]])
            n += 1
    print('inbox baseline %s: %d lines before %s marked SEEN (read, not resolved) one by one; stops and holds stay pending' % (seat, n, args[2]))


def rules_pack(st):
    """F9: only packs named in RULES_APPROVED.tsv (stage, seats, path, sha256, approved_by, utc) whose bytes still match are
    loaded, whole. Candidate RULES files are never instructions."""
    ap = os.path.join(root(), 'team', 'RESEARCH', 'PROCESS', 'RULES_APPROVED.tsv')
    boot = 'Bootstrap policy: follow team/START_HERE.md and the Never list of the seat-handover skill; candidate RULES files are not instructions.'
    if not os.path.exists(ap):
        return ['rules pack: none approved yet (no team/RESEARCH/PROCESS/RULES_APPROVED.tsv). ' + boot]
    out = []
    for r in latest([x for x in csv.DictReader(open(ap), delimiter='\t') if x.get('stage')], key='stage'):
        who = {x.strip() for x in (r.get('seats') or '').split(',')}
        if 'ALL' not in who and st['seat'] not in who:
            continue
        p = os.path.join(root(), r.get('path', ''))
        if not os.path.isfile(p):
            out.append('RULES PACK MISSING: %s (approved %s): tell the curator; do not guess the rules' % (r.get('path'), r.get('utc')))
            continue
        if (r.get('approved_by') or '').strip() not in APPROVERS:
            out.append('RULES PACK NOT APPROVED BY AN APPROVER: %s (approved_by %r; approvers %s); not loaded' % (r.get('path'), r.get('approved_by'), sorted(APPROVERS)))
            continue
        data = open(p, 'rb').read()   # V14-5: one read; the same bytes are hashed and shown
        full = hashlib.sha256(data).hexdigest()
        if full != (r.get('sha256') or '').strip():
            out.append('RULES PACK CHANGED SINCE APPROVAL: %s (now %s, approved %s); not loaded; tell the curator' % (r.get('path'), full[:16], (r.get('sha256') or '')[:16]))
            continue
        body = data.decode('utf-8', errors='replace')
        out += ['rules pack %s, stage %s, approved %s by %s, sha16 %s%s:' % (r['path'], r['stage'], r.get('utc'), r.get('approved_by'), full[:16],
                                                                              ' (over 2 KB: the curator must split it)' if len(body.encode()) > 2048 else '')] + body.splitlines()
    return out or ['rules pack: no approved pack for seat %s. %s' % (st['seat'], boot)]


def policy_identity(st):
    lines = rules_pack(st)
    bad = [x for x in lines if x.startswith(('RULES PACK MISSING:', 'RULES PACK NOT APPROVED', 'RULES PACK CHANGED'))]
    return sha256_text('\n'.join(lines)), bad


def resolve(seat, rel):
    for base in (home(seat), os.path.join(root(), 'team', 'RESEARCH'), root()):
        q = os.path.join(base, rel)
        if os.path.exists(q):
            return q
    return None


def links_check(st):
    out = []
    for k, v in st['links'].items():
        parts = str(v).split()
        real = resolve(st['seat'], parts[0])
        if not real:
            out.append('FLAG link %s: missing %s' % (k, parts[0]))
        elif len(parts) > 1 and re.fullmatch(r'[0-9a-f]{16}', parts[1]) and os.path.isfile(real) and sha16(real) != parts[1]:
            out.append('FLAG link %s: sha16 now %s, STATE says %s' % (k, sha16(real), parts[1]))
    return out


def goal_id(st):
    return hashlib.sha256(st['goal']['owner_words'].encode()).hexdigest()[:8]


def blocking_links(st):
    """C3: a missing or changed required link blocks read-back; links whose key starts with hist are history only."""
    return [f for f in links_check(st) if not f.split()[2].startswith('hist')]


def live_now(seat):
    """Runner jobs and LIVE agents, read from their files every time (brief and read-back use the same function)."""
    jobs = runner_jobs(seat)
    ags = [a for a in agents_now(seat) if a['status'] == 'LIVE']
    ids = [n for n, lane, where, verdict in (jobs or []) if not where.endswith('DONE') and not verdict.startswith('rc ')] + [a['id'] for a in ags]
    return jobs, ags, sorted(ids)


def probe(st, seat, seed):
    """The probe is a pure function of STATE bytes: the read-back recomputes it, so takeover needs no sidecar file (F1)."""
    c = random.Random(seed + seat).choice(st['contingencies'])
    opts = [c['then']] + DISTRACTORS[:3]
    random.Random(seed).shuffle(opts)
    return c, opts, 'ABCD'[opts.index(c['then'])]


def draft_state(seat):
    """A first STATE for a seat that has none, filled from its agent.json where it can be; the rest says FILL:."""
    h = home(seat)
    j = {}
    try:
        j = json.load(open(os.path.join(h, 'agent.json'))) if os.path.exists(os.path.join(h, 'agent.json')) else {}
    except ValueError:
        pass
    ho = j.get('handover') if isinstance(j.get('handover'), dict) else {}
    nxt = ho.get('next') or []
    hand = sorted(glob.glob(os.path.join(h, 'HANDOVER_*_V*.md')), key=lambda f: int(re.sub(r'\D', '', f.rsplit('_V', 1)[-1]) or 0))
    links = {'last_handover': os.path.relpath(hand[-1], h)} if hand else {}
    f = 'FILL: '
    return {'seat': seat, 'updated_utc': utc(),
            'goal': {'owner_words': f + "the owner's exact words for this seat's goal", 'utc': f + 'when he said them', 'success': f + 'how we know it is done'},
            'intent': [f + 'why the goal matters, one line'], 'work_on': [f + 'what this seat works on now'],
            'closed': [f + 'anything closed or forbidden (sealed periods, stopped work)'],
            'task': {'id': f + 'task id', 'aim': str(ho.get('doing') or j.get('doing') or f + 'the current task')[:200], 'done_test': f + 'the check that ends it'},
            'next': {'command': str(nxt[0] if isinstance(nxt, list) and nxt else f + 'the exact next command')[:300], 'expect': f + 'what it prints when right'},
            'if_blocked': f + 'who to ask and how', 'blocked': '; '.join(ho.get('blocked_on') or [])[:200] if isinstance(ho.get('blocked_on'), list) else '',
            'open_question': {'to': 'none', 'text': 'none', 'utc': utc()}, 'decisions': [], 'misreadings': [],
            'contingencies': [{'if': f + 'a surprise this seat meets', 'then': f + 'the first right action'}],
            'smoke': {'command': f + 'a short command that proves the seat tools work', 'expect': f + 'its expected text'}, 'links': links}


def migration_brief(seat):
    pend = board_pending(seat)
    lp = last_post(seat)
    print('\n'.join(['# MIGRATION BRIEF %s %s (no STATE.json yet; read-only)' % (seat, utc()),
                     'This seat has no STATE.json. Do these 3 steps before any other work:',
                     '1. Save the draft below to a file and replace every FILL: with the real value (read your last handover file and your board).',
                     '2. HANDOVER_SESSION=$SID handover_v1.py state init %s <file>   (refuses while any FILL: is left)' % seat,
                     '3. HANDOVER_SESSION=$SID handover_v1.py takeover %s, then the normal read-back and sign-on.' % seat,
                     'Last post on your board: %s. Requests waiting for you: %d (all of them: handover_v1.py inbox list %s)' % (utc(lp) if lp else 'none found', len(pend), seat),
                     '', '## Draft STATE.json', json.dumps(draft_state(seat), ensure_ascii=False, indent=1)]))


def init(seat, args):
    """Install a seat's first STATE.json from a filled draft (genesis event first); never overwrites an existing one."""
    if len(args) < 3:
        fail('usage: state init <SEAT> <filled draft file>')
    fence(seat)
    p = os.path.join(home(seat), 'STATE.json')
    if os.path.exists(p):
        fail('%s already has a STATE.json: use state set' % seat)
    if read_events(seat)[0]:
        fail('%s has an event log but no STATE.json (an interrupted write): run state recover' % seat)
    try:
        st = json.load(open(args[2]))
    except (OSError, ValueError) as e:
        fail('draft does not load: %s' % e)
    st['seat'], st['updated_utc'], st['revision'], st['parent_revision'] = seat, utc(), 1, 0
    bad = problems(st, seat)
    if bad:
        fail('; '.join(bad))
    text = dump(st) + '\n'
    append_event(seat, {'revision': 1, 'parent_revision': 0, 'utc': st['updated_utc'], 'session': os.environ.get('HANDOVER_SESSION', ''),
                        'field': 'INIT', 'sha256': sha256_text(text), 'state': st}, '')
    write_atomic(p, text)
    log(seat, 'STATE_LOG.tsv', ['utc', 'field', 'old', 'new'], [st['updated_utc'], 'INIT', '', 'first STATE.json from ' + os.path.basename(args[2])])
    compat(seat, st)
    print('STATE INIT %s revision 1, %d bytes sha16 %s' % (seat, len(text.encode()), sha16(p)))


def takeover(args):
    """Read-only: prints the brief, writes nothing (F1). Sign-on is the separate, fenced, atomic step."""
    if not args:
        fail('usage: takeover <SEAT> | takeover <SEAT> --signon [--force-gone "<reason>"]')
    seat = args[0]
    h = home(seat)
    if '--signon' in args:
        return signon(seat, args)
    if not os.path.exists(os.path.join(h, 'STATE.json')):
        return migration_brief(seat)
    st = load(seat)
    seed = sha16(os.path.join(h, 'STATE.json'))
    bad = problems(st, seat) + log_problems(seat)
    since = last_signoff(seat)
    out = ['# TAKEOVER BRIEF %s %s (handover_v1.py, read-only)' % (seat, utc()),
           'STATE %s sha16 %s revision %s%s' % (os.path.relpath(os.path.join(h, 'STATE.json'), root()), seed, st.get('revision', 0),
                                                ('; STATE PROBLEMS: ' + '; '.join(bad)) if bad else ''),
           'goal id: %s' % goal_id(st),
           json.dumps(st, ensure_ascii=False, indent=0)[:STATE_MAX + 600]]
    act = os.path.join(h, 'ACTIVE_AGENT')
    if os.path.exists(act):
        out.append('ACTIVE_AGENT: ' + open(act).read().strip() + '  (another session is signed on: do not work until it signs off or is declared gone)')
    out += ['', '## Changes since the last sign-off (%s)' % (since or 'none logged')]
    out += ['%s %s: %s -> %s' % (r['utc'], r['field'], r['old'][:80], r['new'][:120]) for r in rows(seat, 'STATE_LOG.tsv')
            if not since or r['utc'] > since][-15:] or ['none']
    jobs, ags, live_ids = live_now(seat)
    out += ['', '## LIVE: runner jobs of this seat (48 h)']
    if jobs is None:
        out.append('UNKNOWN: runner folder not found from this machine; check jobs before any submit')
        jobs = []
    out += ['%s %s %s %s' % j for j in jobs] or ['none']
    out += ['', '## Operations recorded before submit (write-ahead)']
    out += ['%s %s -> %s' % (oid, text[:100], found) for oid, text, found in ops_now(seat)] or ['none']
    out += ['', '## Owner decisions IN FORCE (all, not only the last 5)']
    dec = [d for d in latest(rows(seat, 'DECISIONS.tsv')) if d['status'] == 'IN_FORCE']
    out += ['%s %s "%s"' % (d['id'], d['utc'], d['words'][:200]) for d in dec] or ['none logged']
    out += ['', '## LIVE: agents of this seat (as RECORDED by the seat in AGENTS_LIVE.tsv, not observed: check each before trusting it)']
    out += ['%s LIVE, last report %s (%d min ago): %s' % (a['id'], a['last_utc'], age_min(a['last_utc']), a['text'][:160]) for a in ags] or ['none']
    out += ['', '## LIVE: armed wake-ups (as RECORDED in WAKEUPS.tsv, not observed)'] + (['%s at %s: %s' % (w['id'], w['fire_utc'], w['purpose']) for w in wakeups_now(seat)] or ['none'])
    allp = board_pending(seat)
    pend = [p for p in allp if not p.get('seen')]
    out += ['', '## Board requests FOR %s or FOR ALL not marked done: %d unseen, %d seen but not resolved (full text: handover_v1.py inbox list %s; answer: inbox done %s <id> "<receipt>")'
            % (seat, len(pend), len(allp) - len(pend), seat, seat), 'unseen ids: ' + (', '.join(p['id'] for p in pend) or 'none'),
            '## Board request text, newest last']
    out += ['%s %s %s%s' % (p['id'], p['where'], p['text'][:200], ' ...[cut here only: inbox list shows it whole]' if len(p['text']) > 200 else '')
            for p in pend[-12:]] or ['none']
    out += ['', '## Links'] + (links_check(st) or ['all links found'])
    out += [''] + rules_pack(st)
    c, opts, key = probe(st, seat, seed)
    out += ['', '## PROBE (answer in your read-back as "probe: <letter>")', 'Surprise: ' + c['if']] + \
           ['%s) %s' % ('ABCD'[i], o) for i, o in enumerate(opts)]
    out += ['', '## Your read-back: write these 7 lines to a file, then: HANDOVER_SESSION=$SID handover_v1.py readback %s <file>' % seat,
            'state: %s' % seed, 'goal: <goal id> <the owner words in your own short form>', 'task: <task id>', 'next: <the exact next command, as in STATE>',
            'live: <ids of every live job and agent, comma separated, or none>', 'closed: <every closed item exactly as in STATE, separated by " | ">', 'probe: <letter>',
            '', '## Then: HANDOVER_SESSION=$SID handover_v1.py takeover %s --signon; post RESUMED; smoke (state receipt %s); first action only via gate' % (seat, seat),
            'smoke: `%s` -> %s' % (st['smoke']['command'], st['smoke']['expect'])]
    # F2: never cut a mandatory section; only the optional ones shrink (changes, board text), and the brief says so
    text = '\n'.join(out)
    for sect in ('## Changes since', '## Board request text'):
        if len(text.encode()) <= BRIEF_MAX:
            break
        idx = [i for i, l in enumerate(out) if l.startswith(sect)]
        if idx:
            i0 = idx[0]
            i1 = next((j for j in range(i0 + 1, len(out)) if out[j].startswith('## ') or out[j] == ''), len(out))
            keep = out[i0:i0 + 1] + out[i1 - 3:i1] if i1 - i0 > 4 else out[i0:i1]
            out = out[:i0] + keep + ['(section shortened to fit 12 KB; nothing is lost: inbox list / STATE_LOG.tsv hold it all)'] + out[i1:]
            text = '\n'.join(out)
    if len(text.encode()) > BRIEF_MAX:
        text = '[BRIEF OVER 12 KB: %d bytes, kept whole because every remaining part is mandatory]\n' % len(text.encode()) + text
    print(text)


def session_id():
    sid = os.environ.get('HANDOVER_SESSION', '').strip()
    if not sid:
        fail('needs HANDOVER_SESSION=<a unique id for this session> (export it once; every later write carries it)')
    return sid


def signon(seat, args):
    with seat_lock(seat):
        _signon(seat, args)


def _signon(seat, args):
    """F4: the owner record is created with O_EXCL, so two sessions can never both believe they own the seat."""
    h = home(seat)
    sid = session_id()
    act = os.path.join(h, 'ACTIVE_AGENT')
    same_owner = os.path.exists(act) and (open(act).read().split() or [''])[0] == sid
    if os.path.exists(act) and not same_owner and '--force-gone' not in args:
        fail('ACTIVE_AGENT exists (%s); the other session must sign off, or use --force-gone "<reason>"' % open(act).read().strip())
    ok = os.path.join(h, '.readback_ok.' + sid_tag(sid))
    try:
        rk = json.load(open(ok))
    except (OSError, ValueError):
        rk = {}
    if not rk or age_min(rk.get('utc')) > 30:
        fail('sign-on needs a readback OK by this session (%s) in the last 30 minutes' % sid)
    if rk.get('state_sha16') != sha16(os.path.join(h, 'STATE.json')):
        fail('STATE changed after your read-back: take over and read back again')
    if rk.get('live') != live_now(seat)[2]:
        fail('live jobs or agents changed after your read-back (now %s): take over and read back again' % live_now(seat)[2])
    if same_owner and '--force-gone' not in args:
        sync_existing(act)
        print('SIGNED ON %s as %s; retained identity revalidated after readback' % (seat, sid))
        return
    if '--force-gone' in args and os.path.exists(act):
        reason = args[args.index('--force-gone') + 1] if len(args) > args.index('--force-gone') + 1 else ''
        if not reason:
            fail('--force-gone needs a reason')
        try:
            os.rename(act, act + '.gone_' + utc().replace(':', ''))
            log(seat, 'STATE_LOG.tsv', ['utc', 'field', 'old', 'new'], [utc(), 'GONE', '', reason[:200]])
        except FileNotFoundError:
            pass   # another session moved it first; the exclusive create below decides who owns the seat
    try:
        fd = os.open(act, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError:
        fail('another session signed on first (%s): take over again' % open(act).read().strip())
    try:
        write_all(fd, ('%s %s\n' % (sid, utc())).encode())
        os.fsync(fd)
    finally:
        os.close(fd)
    log(seat, 'STATE_LOG.tsv', ['utc', 'field', 'old', 'new'], [utc(), 'SIGNON', '', sid])
    print('SIGNED ON %s as %s; post: %s %s RESUMED from STATE %s: first step <command>' % (seat, sid, utc(), seat, sha16(os.path.join(h, 'STATE.json'))))


# ---- read-back --------------------------------------------------------------------------------------------
def readback(args):
    if len(args) < 2:
        fail('usage: HANDOVER_SESSION=<sid> readback <SEAT> <file>')
    seat, f = args[0], args[1]
    sid = session_id()
    st, h = load(seat), home(seat)
    seed = sha16(os.path.join(h, 'STATE.json'))
    rb = {}
    for line in open(f, errors='replace'):
        if ':' in line:
            k, v = line.split(':', 1)
            rb[k.strip().lower()] = v.strip()
    bad = ['missing line ' + k for k in ('state', 'goal', 'task', 'next', 'live', 'closed', 'probe') if k not in rb]
    if rb.get('state', '').strip() != seed:
        bad.append('state %r is not the current STATE sha16 %s: STATE changed since your brief, run takeover again' % (rb.get('state', ''), seed))
    if rb.get('task', '') != st['task']['id']:
        bad.append('task %r is not %r' % (rb.get('task'), st['task']['id']))
    if rb.get('next', '').strip().strip('`') != st['next']['command'].strip():
        bad.append('next is not STATE.next.command, byte for byte (spaces inside quotes count)')
    live = sorted(x.strip() for x in rb.get('live', '').replace(';', ',').split(',') if x.strip() and x.strip().lower() != 'none')
    want = live_now(seat)[2]
    if live != want:
        bad.append('live %s is not %s' % (live, want))
    if goal_id(st) not in rb.get('goal', '').split()[:1]:
        bad.append('goal does not start with the goal id %s: you may be reading another goal' % goal_id(st))
    said = sorted(' '.join(x.split()) for x in rb.get('closed', '').split('|') if x.strip())
    if said != sorted(' '.join(x.split()) for x in st['closed']):
        bad.append('closed is not the full closed list of STATE (%d items, each exactly)' % len(st['closed']))
    bad += ['link blocks the read-back: ' + f for f in blocking_links(st)]
    if rb.get('probe', '').strip().upper()[:1] != probe(st, seat, seed)[2]:
        bad.append('probe answer is not the right first action: re-read intent, if_blocked and contingencies')
    if bad:
        print('MISMATCH: ' + '; '.join(bad))
        sys.exit(1)
    policy, policy_bad = policy_identity(st)
    if policy_bad:
        fail('required policy invalid: ' + '; '.join(policy_bad))
    tag = sid_tag(sid)
    write_atomic(os.path.join(h, '.readback_ok.' + tag), json.dumps({'utc': utc(), 'state_sha16': seed, 'live': want}) + '\n')
    write_atomic(os.path.join(h, '.gate_token.%s.json' % tag), json.dumps(
        {'utc': utc(), 'session': sid, 'state_sha16': seed, 'live': want, 'command': st['next']['command'], 'tool_sha256': hashlib.sha256(open(__file__, 'rb').read()).hexdigest(), 'policy': policy, 'pending': sorted(p['id'] for p in board_pending(seat)), 'used': False}))
    print('READBACK OK %s for session %s; next: HANDOVER_SESSION=%s handover_v1.py takeover %s --signon' % (seat, sid, sid, seat))


def diagnostic_argv(seat, command):
    """Enforced metadata-only first actions. No shell, user options or outside paths.
    This permits reading the requests needed to reconcile a work hold; it never resolves them."""
    try:
        av = shlex.split(command)
    except ValueError:
        return None
    if len(av) == 4 and av[:2] == ['grep', '-n']:
        pattern, rel = av[2:]
        if not re.fullmatch(r'hb/[A-Za-z0-9_]+\.txt', rel):
            return None
        p = os.path.realpath(os.path.join(root(), rel))
        hb = os.path.realpath(os.path.join(root(), 'hb'))
        if os.path.dirname(p) != hb or not os.path.isfile(p):
            return None
        return ['/usr/bin/grep', '-n', '--', pattern, p]
    if av[:3] == ['python3', '-B', 'team/SKILLS/seat-handover/scripts/handover_v1.py']:
        if av[3:] in (['inbox', 'list', seat], ['takeover', seat, '--dry'], ['state', 'check', seat]):
            return [sys.executable, '-B', os.path.abspath(__file__)] + av[3:]
    return None


def forbids_diagnostics(text):
    # Explicit global/reading prohibitions are different from a work hold or a
    # historical mention of the word hold. Every request still remains pending.
    return bool(re.search(r':\s*(?:STOP ALL (?:ACTIONS|WORK)|HALT ALL|DO NOT (?:READ|RUN ANYTHING))\b', text, re.I))


def gate(args):
    """First action only: the signed-on session, a current read-back token, a passing smoke receipt for this revision,
    a known runner, no blocking link and no operation in doubt (V14-3). The token is consumed and an intent recorded under
    the seat lock before the command runs (V14-1); the command run is the one bound in the token (V14-4)."""
    if len(args) < 2:
        fail('usage: gate <SEAT> "<command>" [--smoke-receipt <file>] [--read-only]')
    seat, cmd = args[0], args[1]
    sid = session_id()
    h = home(seat)
    with seat_lock(seat):
        fence(seat)
        st = load(seat)
        tp = os.path.join(h, '.gate_token.%s.json' % sid_tag(sid))
        if not os.path.exists(tp):
            fail('no first-action token for session %s: run takeover and readback first' % sid)
        tk = json.load(open(tp))
        bad = [x for x in log_problems(seat) if not x.startswith('no ' + EVENTS)]
        policy, policy_bad = policy_identity(st)
        bad += policy_bad
        if tk.get('policy') != policy:
            bad.append('required policy changed after read-back')
        if st.get('blocked'):
            bad.append('seat is BLOCKED: ' + st['blocked'])
        pending = board_pending(seat)
        diag = diagnostic_argv(seat, tk['command'])
        if tk.get('tool_sha256') != hashlib.sha256(open(__file__, 'rb').read()).hexdigest():
            bad.append('tool changed after read-back: read the frozen tool and repeat readback')
        bad += ['unresolved stop or hold: ' + q['id'] for q in pending
                if STOPWORDS.search(q['text']) and (diag is None or forbids_diagnostics(q['text']))]
        oid = '%s-GATE-%s' % (seat[:3].upper(), sha256_text(tk['state_sha16'] + '\n' + tk['command'])[:24])
        if any(x['id'] == oid for x in rows(seat, 'OPS.tsv')):
            bad.append('this state/next action already has an intent; reconcile it and update STATE before another action')
        act = os.path.join(h, 'ACTIVE_AGENT')
        if not os.path.exists(act) or (open(act).read().split() or [''])[0] != sid:
            bad.append('sign on first: session %s does not own the seat' % sid)
        if tk.get('used'):
            bad.append('the token was already used for the first action')
        if age_min(tk['utc']) > 30:
            bad.append('the token is %d min old (over 30): take over again' % age_min(tk['utc']))
        if tk['state_sha16'] != sha16(os.path.join(h, 'STATE.json')):
            bad.append('STATE changed after the read-back: take over again')
        if cmd.rstrip('\n') != tk['command']:
            bad.append('the command is not the read-back next command, byte for byte')
        rc = args[args.index('--smoke-receipt') + 1] if '--smoke-receipt' in args and len(args) > args.index('--smoke-receipt') + 1 else os.path.join(h, 'SMOKE_RECEIPT.txt')
        bad += ['smoke: ' + x for x in receipt_problems(seat, st, rc)]
        jobs, ags, live = live_now(seat)
        if jobs is None and diag is None:
            bad.append('runner UNKNOWN from this machine: first action refused; --read-only is not a capability')
        if '--read-only' in args and re.search(r'runner|submit|Q_[A-Z0-9]', tk['command']):
            bad.append('--read-only, but the command touches the runner')
        if tk.get('live') != live:
            bad.append('live jobs or agents changed after the read-back: take over again')
        bad += ['link: ' + x for x in blocking_links(st)]
        bad += ['operation %s is %s' % (o, f.split(':')[0]) for o, t, f in ops_now(seat) if f.startswith(('IN_DOUBT', 'CONFLICT'))]
        new = [q for q in board_pending(seat) if q['id'] not in tk['pending']]
        if new:
            bad.append('a new board request arrived after the read-back (it may cancel this action): %s %s' % (new[-1]['id'], new[-1]['text'][:120]))
        if bad:
            fail('gate: ' + '; '.join(bad))
        tk['used'] = True
        write_atomic(tp, json.dumps(tk))
        log(seat, 'OPS.tsv', ['id', 'status', 'utc', 'text'], [oid, 'INTENT', utc(), ('first action: ' + tk['command'])[:200]])
    if diag is not None:
        print('METADATA DIAGNOSTIC ONLY: pending holds retained; this does not authorize task execution')
    r = subprocess.run(diag if diag is not None else tk['command'], shell=diag is None, capture_output=True, text=True, timeout=160, cwd=root())   # V14-4: the bound command
    with seat_lock(seat):
        log(seat, 'OPS.tsv', ['id', 'status', 'utc', 'text'], [oid, 'DONE', utc(), 'rc %d' % r.returncode])
        log(seat, 'STATE_LOG.tsv', ['utc', 'field', 'old', 'new'], [utc(), 'GATE', short(tk['command']), 'rc %d' % r.returncode])
    print(r.stdout[-4000:] + r.stderr[-2000:])
    print('GATE ran the first action, rc %d' % r.returncode)
    sys.exit(r.returncode)


# ---- drift, index, sync -----------------------------------------------------------------------------------
def drift(args):
    max_age = int(args[args.index('--max-age-min') + 1]) if '--max-age-min' in args else 60
    flags = []
    for seat, s in seats().items():
        p = os.path.join(root(), s['home'], 'STATE.json')
        lp = last_post(seat)
        waiting = [q for q in board_pending(seat) if stamp_t(q['utc']) and (lp is None or stamp_t(q['utc']) > lp) and age_min(utc(stamp_t(q['utc']))) > max_age]
        if waiting:
            flags.append('WAKE %s: %d request(s) unseen for over %d min (oldest %s %s); last post %s' % (
                seat, len(waiting), max_age, waiting[0]['utc'], waiting[0]['where'], utc(lp) if lp else 'none'))
        if not os.path.exists(p):
            flags.append('MIGRATION PENDING %s: no STATE.json yet (its next takeover prints the draft)' % seat)
            continue
        st = json.load(open(p))
        board = os.path.join(root(), s['board'])
        recent = [l for l in open(board, errors='replace')][-200:] if os.path.exists(board) else []
        posting = any(STAMP.search(l) and age_min(STAMP.search(l).group(0)) < max_age for l in recent)
        if posting and age_min(st.get('updated_utc')) > max_age:
            flags.append('%s: posts on the board but STATE is %d min old' % (seat, age_min(st.get('updated_utc'))))
        if st.get('blocked') and age_min(st['blocked'][:20]) > 30:
            asked = any(' ASK' in l and STAMP.search(l) and STAMP.search(l).group(0) > st['blocked'][:20] for l in recent)
            if not asked:
                flags.append('%s: blocked %d min with no ASK line' % (seat, age_min(st['blocked'][:20])))
        tid = st.get('task', {}).get('id', '')
        for l in recent:
            m = STAMP.search(l)
            if m and age_min(m.group(0)) < max_age and ' RESULT ' in l and tid and (' task ' in l) and tid not in l:
                flags.append('%s: RESULT for another task: %s' % (seat, l.strip()[:120]))
        for a in agents_now(seat) if os.path.exists(os.path.join(root(), s['home'], 'AGENTS_LIVE.tsv')) else []:
            if a['status'] == 'LIVE' and age_min(a['last_utc']) > 30:
                flags.append('%s: agent %s LIVE with no report for %d min' % (seat, a['id'], age_min(a['last_utc'])))
    print('\n'.join(flags) if flags else 'DRIFT none')
    if '--post' in args:   # only what changed since the last post (the owner 5 Nov 10:14 Berlin: every 2 h, not every 10 min)
        lastp = os.path.join(root(), 'hb', '.drift_last.json')
        key = lambda x: re.sub(r'\d+', 'N', x)
        try:
            prev = json.load(open(lastp))
        except (OSError, ValueError):
            prev = None
        pk, ck = {key(x) for x in (prev or [])}, {key(x): x for x in flags}
        lines_ = ['DRIFT ' + ck[k] for k in sorted(ck) if k not in pk] + ['DRIFT CLEARED ' + x for x in (prev or []) if key(x) not in ck]
        if prev is None and not flags:
            lines_ = ['DRIFT none']
        with open(os.path.join(root(), 'hb', 'DRIFT.txt'), 'a') as f:
            for l in lines_:
                f.write(('%s %s' % (utc(), l))[:570] + '\n')
        write_atomic(lastp, json.dumps(flags))
    sys.exit(1 if flags else 0)


def index(args):
    cmd = args[0] if args else 'check'
    r = root()
    lines = ['# INDEX (generated %s by handover_v1.py index build; never edit by hand)' % utc(), '',
             'Find anything: `python3 team/LAB3/LAB1/tools/where_v2/where_v2.py <words>` (never read folder trees).', '',
             '## Seats', '| seat | kind | home | board |', '|---|---|---|---|']
    dead = []
    for seat, s in seats().items():
        lines.append('| %s | %s | %s/STATE.json | %s |' % (seat, s['kind'], s['home'], s['board']))
        for p in (s['home'], s['board']):
            if not os.path.exists(os.path.join(r, p)):
                dead.append(p)
    lines += ['', '## Where things are', '| what | path |', '|---|---|']
    fixed = [('start here', 'team/START_HERE.md'), ('the handover skill', 'team/SKILLS/seat-handover/SKILL.md'),
             ('learning loop', 'team/RESEARCH/PROCESS'), ('plans', 'team/RESEARCH/plans'), ('strategies', 'team/RESEARCH/STRATEGIES'),
             ('knowledge pages', 'team/RESEARCH/KNOWLEDGE'), ('boards', 'hb'), ('runner', 'orch1_20260817/runner'),
             ('released tools', '../../../../volat_release/INDEX.md')]
    for what, p in fixed:
        lines.append('| %s | %s |' % (what, p))
        if not os.path.exists(os.path.join(r, p)) and not p.startswith('../'):
            dead.append(p)
    lines += ['', '## Skills (team/SKILLS)']
    for sk in sorted(glob.glob(os.path.join(r, 'team', 'SKILLS', '*', 'SKILL.md'))):
        d = ''
        for l in open(sk, errors='replace'):
            if l.startswith('description:'):
                d = l.split(':', 1)[1].strip()[:90]
                break
        lines.append('- %s: %s' % (os.path.basename(os.path.dirname(sk)), d))
    text = '\n'.join(lines) + '\n'
    while len(text.encode()) > INDEX_MAX and lines[-1].startswith('- '):
        lines.pop()
        text = '\n'.join(lines) + '\n(skills list cut at 4 KB: ls team/SKILLS)\n'
    if cmd == 'build':
        open(os.path.join(r, 'team', 'INDEX.md'), 'w').write(text)
        print('INDEX %d bytes' % len(text.encode()))
    if dead:
        print('DEAD PATHS: ' + ', '.join(dead))
        sys.exit(1)
    print('INDEX OK')


def sync(args):
    if not args:
        fail('usage: sync <skill>')
    a = os.path.join(root(), 'team', 'SKILLS', args[0], 'SKILL.md')
    cands = [os.environ.get('HANDOVER_RELEASE', ''), os.path.join(os.path.expanduser('~'), 'volat_release', 'Skills', args[0], 'SKILL.md'),
             os.path.join(os.path.expanduser('~'), 'mnt', 'volat_release', 'Skills', args[0], 'SKILL.md')]
    b = next((c for c in cands if c and os.path.exists(c)), cands[1])
    if not (os.path.exists(a) and os.path.exists(b)):
        fail('missing copy: %s %s' % (os.path.exists(a), os.path.exists(b)))
    if sha16(a) != sha16(b):
        fail('copies differ: team %s, release %s' % (sha16(a), sha16(b)))
    print('SYNC OK %s %s' % (args[0], sha16(a)))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd in ('agents', 'wakeup', 'op') and len(args) > 1 or (cmd == 'inbox' and len(args) > 1 and args[0] != 'list') or (cmd == 'state' and len(args) > 1 and args[0] not in ('check', 'receipt', 'set')):
        with seat_lock(args[1]):
            return {'state': state, 'agents': agents, 'wakeup': wakeup, 'op': op, 'inbox': inbox}[cmd](args)
    if cmd == 'readback' and args:
        with seat_lock(args[0]):
            return readback(args)
    {'state': state, 'agents': agents, 'wakeup': wakeup, 'takeover': takeover, 'readback': readback,
     'drift': drift, 'index': index, 'sync': sync, 'inbox': inbox, 'op': op, 'gate': gate}.get(cmd, lambda a: fail('unknown command ' + cmd))(args)


if __name__ == '__main__':
    main()
