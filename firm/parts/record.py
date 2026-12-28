"""The record: everything that happens at the desk, one line each, in the order in which it happened. Nothing else is the truth.

Each line carries the fingerprint of the line before it, so nobody can change, remove or slip in a line without breaking all that follow. The fingerprint of
the last line stands in a file of its own. People sign with their key what stood in the record up to then, so even somebody who writes the whole file anew
cannot write their yes anew. A record that is broken stops the desk: no order, no step up, until people have looked.
"""
import contextlib
import datetime
import hashlib
import json
import os
import time

END = "the_end.txt"


class Broken(Exception):
    """The record cannot be trusted any more."""


def clock():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def sha_file(path):
    with open(path, "rb") as fh:
        return sha(fh.read())


class Record:
    def __init__(self, folder, clock=clock, copy=""):
        self.folder, self.clock, self.copy = folder, clock, copy
        self.lines, self.last, self.size = [], "", {}
        self.told, self.inside = lambda line: None, False                      # who wants to hear of every line
        self.read()

    def files(self):
        return sorted(f for f in os.listdir(self.folder) if f.endswith(".jsonl")) if os.path.isdir(self.folder) else []

    def read(self):
        """reads what is new since the last time, and makes sure that it fits what was there before"""
        files = self.files()
        for f, was in self.size.items():
            if f not in files or os.path.getsize(os.path.join(self.folder, f)) < was:
                raise Broken(f"{f} is shorter than it was. Somebody took lines out of the record.")
        for f in files:
            with open(os.path.join(self.folder, f), "rb") as fh:
                fh.seek(self.size.get(f, 0))
                new = fh.read()
            if new and not new.endswith(b"\n"):
                raise Broken(f"The last line of {f} is not complete. If the power went off while it was written, take this half line out by hand and note why.")
            for raw in new.splitlines():
                try:
                    line = json.loads(raw)
                    fits = line["n"] == len(self.lines) + 1 and line["before"] == self.last
                except (ValueError, KeyError, TypeError):
                    raise Broken(f"Line {len(self.lines) + 1} in {f} cannot be read. Somebody changed it by hand.") from None
                if not fits:
                    raise Broken(f"Line {len(self.lines) + 1} in {f} does not fit the line before it. Somebody changed the record.")
                self.last = sha(raw)
                self.lines.append(line)
                self.told(line)
            self.size[f] = self.size.get(f, 0) + len(new)
        self.look_at_the_end()

    def look_at_the_end(self):
        try:
            with open(os.path.join(self.folder, END), encoding="utf-8") as fh:
                n, last = fh.read().split()[:2]
        except (OSError, ValueError):
            n, last = "0", ""
        if (int(n), last) != (len(self.lines), self.last) and int(n) != len(self.lines) + 1:       # one line less: the power went off between the two
            raise Broken("The record does not end where it should. Somebody took the last lines away, or wrote some.")
        if self.copy and self.lines:
            for f in self.files():
                one, two = os.path.join(self.folder, f), os.path.join(self.copy, f)
                if not os.path.isfile(two) or os.path.getsize(one) != os.path.getsize(two) or sha_file(one) != sha_file(two):
                    raise Broken(f"The record and its copy in {self.copy} are not the same ({f}). If the power went off between the two, one has a line more at its end: copy that one over the other.")

    @contextlib.contextmanager
    def alone(self):
        """one hand at a time, and always on the newest line"""
        if self.inside:
            yield
            return
        os.makedirs(self.folder, exist_ok=True)
        lock, end = os.path.join(self.folder, "lock"), time.time() + 20
        while True:
            try:
                os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
                break
            except FileExistsError:
                age = 0
                with contextlib.suppress(OSError):
                    age = time.time() - os.path.getmtime(lock)
                if age > 60:                                                   # nobody needs a minute for one line: whoever had it is gone
                    with contextlib.suppress(OSError):
                        os.unlink(lock)
                elif time.time() > end:
                    raise Broken("Somebody else has been writing into the record for 20 seconds. Try again in a moment.") from None
                time.sleep(0.02)
        try:
            self.inside = True
            self.read()
            yield
        finally:
            self.inside = False
            with contextlib.suppress(OSError):
                os.unlink(lock)

    def write(self, who, what, **more):
        """one line. Call it inside alone()"""
        when = self.clock()
        line = {"n": len(self.lines) + 1, "time": when, "who": who, "what": what, **more, "before": self.last}
        raw = json.dumps(line, ensure_ascii=False).encode()
        file = f"{when[:7]}.jsonl"
        if self.lines and file < self.files()[-1]:                              # a clock that was set back does not open an older month again
            file = self.files()[-1]
        last = sha(raw)
        for folder in [self.folder] + ([self.copy] if self.copy else []):
            os.makedirs(folder, exist_ok=True)
            for name, how, text in ((END, "wb", f"{line['n']} {last}".encode()), (file, "ab", raw)):
                with open(os.path.join(folder, name), how) as fh:
                    fh.write(text + b"\n")
                    fh.flush()
                    os.fsync(fh.fileno())
        self.lines.append(json.loads(raw))
        self.last = last
        self.size[file] = self.size.get(file, 0) + len(raw) + 1
        self.told(self.lines[-1])
        return self.lines[-1]
