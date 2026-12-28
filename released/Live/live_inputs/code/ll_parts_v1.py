"""ll_parts_v1.py (live_inputs V0_14, LIVE4 lane KIT2, 6 Nov 2026; layer L4; design B of the LIVE4 judge 22:4xZ): the SEALED-PART store of a
live_inputs process. A part is what the process holds for one SEALED hour or one SEALED day (C4 samples and held tops of an hour, the ctx
past-day caches of a day): it never changes once the hour or day is over, so it is written ONCE, by a child, and every later start reads it
instead of rebuilding it (the live layer's pattern: checkpoint + TRANSPORT frames of the values as used; UNDERSTAND_LIVE_LAYER_V1 s2).
The small, live, unsealed rest goes into the kit's slots (lk_l4_slots.Slots) every SLOT_S.
Built on the kit (vendored tree/live_kit_LIVE_LIVE_KIT_V1_0_1): lk_l0_proc.publish_once (atomic no-replace), the slot's file discipline
(pickle protocol 4, flush, fsync). A MOVE_TO_KIT candidate (kit V1.1 lk_l4_parts): the kit's OwnDays holds npz without pickle, a part holds
the producers' cache objects too.
  Parts(root): root/<kind>=<key>/<name>.pkl (kind 'hour' key 'YYYYMMDDHH', kind 'day' key 'YYYYMMDD')
    .path(kind, key, name)
    .have(kind, key, name) -> True when the part file exists
    .put(kind, key, name, obj) -> 'WRITTEN' | 'KEPT' (a part already there is never rewritten) ; temp opened O_EXCL, pickle, flush, fsync,
        publish_once; a loser of two writers keeps its bytes aside as <path>.dup_<pid>_<ns>; nothing is ever removed
    .get(kind, key, name) -> the object, or None when absent; a part that does not load whole (torn, damaged, another edition's class)
        is named in .seen and treated as absent (the start rebuilds that part, as a COLD start does), never raised
    .keys(kind, name) -> the keys that hold that part, sorted"""
import os, pickle, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tree', 'live_kit_LIVE_LIVE_KIT_V1_0_1', 'code'))
from lk_l0_proc import publish_once


class Parts(object):
    def __init__(self, root):
        self.root = root; self.seen = []

    def path(self, kind, key, name):
        return os.path.join(self.root, '%s=%s' % (kind, key), '%s.pkl' % name)

    def have(self, kind, key, name):
        return os.path.exists(self.path(kind, key, name))

    def put(self, kind, key, name, obj):
        p = self.path(kind, key, name)
        if os.path.exists(p):
            return 'KEPT'
        os.makedirs(os.path.dirname(p), exist_ok=True); tag = '%d_%d' % (os.getpid(), time.time_ns()); tmp = p[:-4] + '.tmp_%s.pkl' % tag
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        with os.fdopen(fd, 'wb') as f:
            pickle.dump(obj, f, protocol=4); f.flush(); os.fsync(f.fileno())
        if publish_once(tmp, p) == 'EXISTS':
            os.rename(tmp, p[:-4] + '.dup_%s.pkl' % tag)
            return 'KEPT'
        return 'WRITTEN'

    def get(self, kind, key, name):
        p = self.path(kind, key, name)
        if not os.path.exists(p):
            return None
        try:
            with open(p, 'rb') as f:
                return pickle.load(f)
        except Exception as ex:
            self.seen.append('%s=%s/%s unreadable %s' % (kind, key, name, type(ex).__name__))
            return None

    def keys(self, kind, name):
        if not os.path.isdir(self.root):
            return []
        pre = kind + '='
        return sorted(n[len(pre):] for n in os.listdir(self.root) if n.startswith(pre) and os.path.exists(os.path.join(self.root, n, name + '.pkl')))
