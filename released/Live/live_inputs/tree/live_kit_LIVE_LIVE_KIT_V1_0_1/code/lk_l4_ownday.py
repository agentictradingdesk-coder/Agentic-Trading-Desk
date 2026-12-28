"""lk_l4_ownday.py (Live/live_kit V1.0 R1, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L4): a live tool's OWN day store (the owner
D202611061410_b4e8 ): the days it sealed and its carry files, never lab_days or a research
store. Imports lk_l0_proc only. The writer of live_inputs' own days (ll_ownday_v1 a9966fd02ae87ea3: root/day=<D>/ARRAYS.npz) and of
fdaoi's carries (fd_live_source.carry: P['liqx_carry']/<D>.npz, liqx_carry = out/carry/LIQX). What a day holds is the TOOL's: the
export minute parse stays with its reader, live_inputs ll_ownday_v1.parse_day (REVIEW_R1 A6; REGISTER LK-R5).
  OwnDays(root, carry_root): root/day=<D>/<name>.npz (a sealed day); carry_root/<D>.npz (a carry: the carry root is a named setting of the
      tool, fdaoi's out/carry/LIQX: D20)
    .path(D, name='ARRAYS') / .carry_path(D); .days() -> the sealed days, sorted
    .write(D, arrays, name='ARRAYS') -> path. Written whole and published once (A8): a temp file opened O_EXCL, np.savez, flush, fsync, then
        lk_l0_proc.publish_once (atomic no-replace: of two writers at once one day is kept, never rewritten, nothing removed). A loser's
        temp is kept as <path>.dup_<pid>_<ns>.npz
    .read(D, name='ARRAYS') -> {key: array} or None; .write_carry(D, arrays) / .read_carry(D): the same rules for the carry"""
import os, time
import numpy as np
from lk_l0_proc import publish_once


class OwnDays(object):
    def __init__(self, root, carry_root):
        self.root = root; self.carry_root = carry_root

    def path(self, D, name='ARRAYS'):
        return os.path.join(self.root, 'day=%s' % D, '%s.npz' % name)

    def carry_path(self, D):
        return os.path.join(self.carry_root, '%s.npz' % D)

    def days(self):
        if not os.path.isdir(self.root):
            return []
        return sorted(n[4:] for n in os.listdir(self.root) if n.startswith('day=') and n[4:].isdigit())

    @staticmethod
    def _write(p, arrays):
        if os.path.exists(p):
            return p                                   # sealed once: kept, never rewritten
        os.makedirs(os.path.dirname(p), exist_ok=True); tag = '%d_%d' % (os.getpid(), time.time_ns())
        tmp = p[:-4] + '.tmp_%s.npz' % tag
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        with os.fdopen(fd, 'wb') as f:
            np.savez(f, **arrays); f.flush(); os.fsync(f.fileno())
        if publish_once(tmp, p) == 'EXISTS':
            os.rename(tmp, p[:-4] + '.dup_%s.npz' % tag)                   # another writer published first: its day kept, these bytes aside
        return p

    @staticmethod
    def _read(p):
        if not p or not os.path.exists(p):
            return None
        z = np.load(p, allow_pickle=False)
        return {k: z[k] for k in z.files}

    def write(self, D, arrays, name='ARRAYS'):
        return self._write(self.path(D, name), arrays)

    def read(self, D, name='ARRAYS'):
        return self._read(self.path(D, name))

    def write_carry(self, D, arrays):
        return self._write(self.carry_path(D), arrays)

    def read_carry(self, D):
        return self._read(self.carry_path(D))
