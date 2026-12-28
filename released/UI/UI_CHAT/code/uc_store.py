"""uc_store.py (UI_CHAT V1_3, UI seat): saved chats. A chat is a folder <work_root>/chats/<id>/ holding events.jsonl (one event per line, numbered n=1,2,...),
meta.json (title, session = a UUID, times) and work/ (the only folder claude may write in). Appends are single writes; meta is replaced atomically."""
import json, os, re, secrets, time, uuid

ID = re.compile(r'^c\d{14}[0-9a-f]{4}$')


def chats_dir(work_root):
    return os.path.join(work_root, 'chats')


def valid(chat_id):
    return bool(ID.match(chat_id or ''))


def new_session():
    """a session id claude accepts: a UUID. One is never used twice: claude remembers an id even after a turn that failed"""
    return str(uuid.uuid4())


def new_chat(work_root, title=''):
    cid = 'c' + time.strftime('%Y%m%d%H%M%S', time.gmtime()) + secrets.token_hex(2)
    d = os.path.join(chats_dir(work_root), cid)
    os.makedirs(os.path.join(d, 'work'))
    save_meta(work_root, cid, {'id': cid, 'title': title, 'created': time.time(), 'updated': time.time(), 'session': new_session(), 'turns': 0})
    return cid


def _meta_path(work_root, cid):
    return os.path.join(chats_dir(work_root), cid, 'meta.json')


def save_meta(work_root, cid, meta):
    p = _meta_path(work_root, cid)
    with open(p + '.tmp', 'w') as f:
        json.dump(meta, f)
    os.replace(p + '.tmp', p)


def load_meta(work_root, cid):
    with open(_meta_path(work_root, cid)) as f:
        return json.load(f)


def append(work_root, cid, ev):
    """adds one event, numbering it; returns n"""
    p = os.path.join(chats_dir(work_root), cid, 'events.jsonl')
    n = 1
    if os.path.exists(p):
        with open(p, 'rb') as f:
            n = sum(1 for _ in f) + 1
    ev = dict(ev, n=n, at=round(time.time(), 3))
    with open(p, 'a') as f:
        f.write(json.dumps(ev) + '\n')
        f.flush(); os.fsync(f.fileno())
    return n


def events(work_root, cid, since=0):
    p = os.path.join(chats_dir(work_root), cid, 'events.jsonl')
    if not os.path.exists(p):
        return []
    out = []
    with open(p) as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue                     # a half-written last line is read next time
            if e.get('n', 0) > since:
                out.append(e)
    return out


def list_chats(work_root, limit):
    d = chats_dir(work_root)
    rows = []
    for cid in os.listdir(d) if os.path.isdir(d) else []:
        if valid(cid):
            try:
                m = load_meta(work_root, cid)
            except (OSError, ValueError):
                continue
            rows.append({'id': cid, 'title': m.get('title') or 'New chat', 'updated': m.get('updated', 0)})
    return sorted(rows, key=lambda r: -r['updated'])[:limit]
