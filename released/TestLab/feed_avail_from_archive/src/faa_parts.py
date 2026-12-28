"""L3 parts: brings the live parts of the three hours the twin reads into the run's view, from live/, the held folder, a kept hour or the tar.

Every part is checked before the twin sees it. Nothing outside the work folder is written."""
import hashlib
import os
import re
import shutil
import tarfile
from typing import NamedTuple

import zstandard
from faa_base import FAILED, NO_PARTS, REFUSED_TAR, Stop, file_sha256
from faa_inputs import read_receipt
from faa_rules import hour_add, open_word, trio

LOG, ARROW = '.fsync.tsv', '.arrow'
RECEIPT_COPY = 'receipt.tsv'
BLOCK = 1 << 22


class Pick(NamedTuple):
    """where the parts of one stream in one hour come from"""
    hour: str
    place: str
    names: frozenset


class RefusedTar(Exception):
    """a tar that does not hold what its receipt says: the member and why"""


def log_of(name):
    return name.removesuffix(ARROW) + LOG


def member(hour, name):
    return 'live/hour=%s/%s' % (hour, name)


def put(source, target):
    """a second name for the same bytes, or a copy when the work folder is on another disk"""
    os.makedirs(os.path.dirname(target), exist_ok=True)
    try:
        os.link(source, target)
    except OSError:
        shutil.copyfile(source, target)


class Parts:
    """the parts of one run; refused is the store's list of tars that failed (hour: its tar is passed over)"""

    def __init__(self, root, held, work, archive, lists, passed_over):
        self.live = os.path.join(root, 'live')
        self.held = os.path.join(held, 'live') if held else None
        self.kept = os.path.join(work, 'kept')
        self.archive, self.lists, self.passed_over = archive, lists, passed_over
        self.refused = {}                                           # hour: member, for the tars that failed in the last bring

    # ------------------------------------------------------------------------------------------------ where each part is
    def names_in(self, folder, hour, stream):
        path = os.path.join(folder, 'hour=' + hour)
        rule = re.compile(re.escape(stream) + r'(\.b)?\.r\d+(\.arrow|\.fsync\.tsv)')
        return {n for n in (os.listdir(path) if os.path.isdir(path) else []) if rule.fullmatch(n)}

    def receipt(self, hour):
        """the archive's receipt, or the copy kept beside an unpacked hour when the drive is away"""
        copy = os.path.join(self.kept, 'hour=' + hour, RECEIPT_COPY)
        found = self.archive.receipt(hour)
        return read_receipt(copy) if found is None and os.path.isfile(copy) else found

    def listed(self, wanted_hour, hour, stream):
        """{part: least bytes} the signed MANIFEST names for this hour, each with its fsync log"""
        out = {}
        for of in (wanted_hour, hour):
            for row in self.lists.signed(of, hour_add(of, -1)):
                for entry in row.source_parts.split(',') if row.stream == stream else []:
                    path, _, size = entry.rpartition(':')
                    if path.startswith(member(hour, '')):
                        name = os.path.basename(path)
                        out[name] = max(int(size), out.get(name, 0))
                        out[log_of(name)] = 0
        return out

    def in_receipt(self, hour, stream):
        rule = re.compile(re.escape(member(hour, stream)) + r'(\.b)?\.r\d+(\.arrow|\.fsync\.tsv)')
        return {os.path.basename(n) for n in self.receipt(hour) or {} if rule.fullmatch(n)}

    def pick(self, wanted_hour, hour, stream):
        """a Pick, a Stop when a needed part is nowhere, None when no list knows a part of this stream in this hour"""
        archived = self.in_receipt(hour, stream)
        needed = archived | set(self.listed(wanted_hour, hour, stream))
        live = self.names_in(self.live, hour, stream)
        needed_live = needed | {log_of(n) for n in live if n.endswith(ARROW)}
        if live and needed_live <= live:
            return Pick(hour, 'live', frozenset(live))
        receipt = self.receipt(hour)
        held = self.names_in(self.held, hour, stream) if self.held and receipt is not None else set()
        if held and needed <= held:
            return Pick(hour, 'held', frozenset(held))
        if not needed_live:
            return None
        if needed <= self.names_in(self.kept, hour, stream):
            return Pick(hour, 'kept', frozenset(needed))
        lost = member(hour, min(needed_live - live))
        tar = self.archive.tars.get(hour)
        if tar is None or receipt is None:
            return Stop(open_word(hour, self.archive.tars), '%s is in no place, and %s' % (
                lost, 'there is no tar of its hour' if tar is None else 'its tar has no receipt'))
        if not archived:
            return Stop(NO_PARTS, '%s is in no place, and the receipt of %s lists no part of the stream' % (lost, os.path.basename(tar)))
        if hour in self.passed_over:
            return Stop(REFUSED_TAR, '%s: %s, unchanged since it was refused' % (os.path.basename(tar), self.passed_over[hour]))
        return Pick(hour, 'tar', frozenset(needed))

    def plan(self, wanted_hour, stream):
        """the Picks of the three hours, or one Stop; a part that is lost is told before one that is only not there yet"""
        found = [self.pick(wanted_hour, h, stream) for h in trio(wanted_hour)]
        stops = [p for p in found if isinstance(p, Stop)]
        return min(stops, key=lambda s: s.word != NO_PARTS) if stops else [p for p in found if isinstance(p, Pick)]

    # ------------------------------------------------------------------------------------------------ bring and check
    def bring(self, wanted_hour, streams, run):
        """{stream: Stop, or its Picks when every part of it stands checked in run/view}; first what needs no tar"""
        self.refused = {}
        plans = {s: self.plan(wanted_hour, s) for s in streams}
        for place, folder in (('live', self.live), ('held', self.held)):
            for hour in trio(wanted_hour):
                self.check_in(wanted_hour, hour, plans, place, folder, run)
        for hour in trio(wanted_hour):
            places = {p.place for picks in plans.values() if isinstance(picks, list) for p in picks if p.hour == hour}
            if 'tar' in places:
                self.unpack(hour, plans, run)
            if self.check_in(wanted_hour, hour, plans, 'kept', self.kept, run):
                self.drop(hour)                                     # a changed kept hour is unpacked again by the next run
            self.link(hour, plans, run)
        return plans

    def check_in(self, wanted_hour, hour, plans, place, folder, run):
        """links the parts of one hour into the view and checks them there; a part that fails stops its stream. How many streams it stopped"""
        stopped = 0
        for stream, picks in plans.items():
            for pick in [p for p in picks if isinstance(p, Pick) and p.hour == hour and p.place == place]:
                receipt, least = self.receipt(hour), self.listed(wanted_hour, hour, stream)
                for name in sorted(pick.names):
                    target = os.path.join(run, 'view', member(hour, name))
                    put(os.path.join(folder, 'hour=' + hour, name), target)
                    size = os.path.getsize(target)
                    why = ''
                    if size < least.get(name, 0):
                        why = 'has %d bytes, the MANIFEST lists %d' % (size, least[name])
                    elif receipt is not None and file_sha256(target) != receipt.get(member(hour, name), (0, ''))[1]:
                        why = 'differs from its sha256 in the receipt'
                    if why:
                        plans[stream] = Stop(FAILED, 'the %s part %s %s' % (place, member(hour, name), why))
                        stopped += 1
                        break
        return stopped

    def link(self, hour, plans, run):
        """the parts just unpacked: their sha256 was counted while they were written"""
        for picks in plans.values():
            for pick in [p for p in picks if isinstance(p, Pick) and p.hour == hour and p.place == 'tar']:
                for name in pick.names:
                    put(os.path.join(self.kept, 'hour=' + hour, name), os.path.join(run, 'view', member(hour, name)))

    def unpack(self, hour, plans, run):
        """one pass over the hour's tar for every stream that needs it; the kept folder gets the hour whole or not at all"""
        tar = self.archive.tars[hour]
        users = [s for s, picks in plans.items() if isinstance(picks, list) and any(p.hour == hour and p.place in ('tar', 'kept') for p in picks)]
        names = {n for s in users for p in plans[s] if p.hour == hour for n in p.names}
        folder = os.path.join(run, 'unpack')
        os.makedirs(folder)
        try:
            read_members(tar, {member(hour, n): (self.receipt(hour) or {}).get(member(hour, n)) for n in sorted(names)}, folder)
        except RefusedTar as e:
            self.refused[hour] = e.args[0]
            shutil.rmtree(folder)
            for s in users:
                plans[s] = Stop(REFUSED_TAR, '%s: %s %s' % (os.path.basename(tar), *e.args))
            return
        shutil.copyfile(self.archive.receipts[hour], os.path.join(folder, RECEIPT_COPY))
        self.drop(hour)
        os.makedirs(self.kept, exist_ok=True)
        os.rename(folder, os.path.join(self.kept, 'hour=' + hour))
        for s in users:
            plans[s] = [p._replace(place='tar') if p.hour == hour else p for p in plans[s]]

    # ------------------------------------------------------------------------------------------------ kept hours
    def drop(self, hour):
        shutil.rmtree(os.path.join(self.kept, 'hour=' + hour), ignore_errors=True)

    def keep_only(self, hours):
        for name in os.listdir(self.kept) if os.path.isdir(self.kept) else []:
            if name.removeprefix('hour=') not in hours:
                self.drop(name.removeprefix('hour='))


def read_members(tar, lines, folder):
    """writes the named members under their base names while their sha256 is counted; lines is {member: (bytes, sha256) or None}"""
    for name, line in lines.items():
        if line is None:
            raise RefusedTar(name, 'is not in the receipt')
    need, free = sum(line[0] for line in lines.values()), shutil.disk_usage(folder).free
    if need > free:
        raise OSError('the work folder has %d bytes free, the parts of %s need %d' % (free, os.path.basename(tar), need))
    left = dict(lines)
    packed = tar.endswith('.zst')
    try:
        with open(tar, 'rb') as raw:
            stream = zstandard.ZstdDecompressor().stream_reader(raw, read_across_frames=True) if packed else raw
            with tarfile.open(fileobj=stream, mode='r|' if packed else 'r:', bufsize=BLOCK) as t:
                for info in t:
                    source = t.extractfile(info) if info.name in left else None
                    if source is not None:
                        write_member(source, info.name, left[info.name][1], folder)
                        del left[info.name]
                    if not left:
                        break
    except (tarfile.TarError, EOFError, zstandard.ZstdError) as e:
        raise RefusedTar(min(left), 'could not be read, the tar is cut or broken (%s)' % e) from e
    if left:
        raise RefusedTar(min(left), 'is not in the tar')


def write_member(source, name, sha256, folder):
    digest = hashlib.sha256()
    with open(os.path.join(folder, os.path.basename(name)), 'wb') as f:
        for block in iter(lambda: source.read(BLOCK), b''):
            digest.update(block)
            f.write(block)
    if digest.hexdigest() != sha256:
        raise RefusedTar(name, 'differs from its sha256 in the receipt')
