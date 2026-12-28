"""Run by Python itself before a rule: puts the cut reader in place of onefmt_open and lists every file the rule opens.

Python's own opens reach the audit hook. A library that opens files in native code (pyarrow, duckdb) does not: its
openers are wrapped when it is imported, and each path they are given is listed. What cannot be seen is not allowed to the
rule's own program (LAB_RULE_FOLDER): the imports of UNSEEN and arrow's file systems. This is no wall against an
ill-meaning program; it finds the careless one. The list is LAB_OPENED_LIST, one [kind, text] a line: mark, open, start
(a program), uncut (a reader call), folder (one of the reader's own), unseen.
"""
import builtins
import functools
import glob
import importlib
import importlib.util
import json
import os
import re
import sys
import threading
import types
from collections.abc import Callable, Iterable
from typing import Any

HERE = os.path.dirname(os.path.realpath(__file__))
READER_NAME = "onefmt_open"
STARTS = ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn", "os.fork", "pty.spawn")
PLACED = {READER_NAME: os.path.join(HERE, "cut_reader.py")}
NATIVE = {
    "pyarrow": ("OSFile", "memory_map", "input_stream"),
    "pyarrow.parquet.core": ("read_table", "read_pandas", "read_metadata", "read_schema", "ParquetFile", "ParquetDataset"),
    "pyarrow.dataset": ("dataset", "parquet_dataset"),
    "pyarrow.csv": ("read_csv", "open_csv"),
    "pyarrow.json": ("read_json", "open_json"),
    "pyarrow.feather": ("read_feather", "read_table", "FeatherDataset"),
    "pyarrow.ipc": ("open_file", "open_stream", "RecordBatchFileReader", "RecordBatchStreamReader"),
    "pyarrow.orc": ("read_table", "ORCFile"),
    "pyarrow.fs": ("copy_files",),
    "duckdb": (),
}
QUOTED = re.compile(r"'([^']+)'|\"([^\"]+)\"")
PYTHON_CLASS = 1 << 9  # a class whose methods can be set
UNSEEN = ("polars", "duckdb", "ctypes", "cffi", "subprocess")
FILE_SYSTEMS = ("FileSystem", "AbstractFileSystem")
RULE_FOLDER = os.environ.get("LAB_RULE_FOLDER", "")
LIBRARIES = tuple(os.path.realpath(p) + os.sep for p in (sys.prefix, sys.base_prefix, os.path.dirname(os.__file__), HERE))

_list = os.environ.get("LAB_OPENED_LIST", "")
_written: set[tuple[str, str]] = set()
_depth = threading.local()


class at_work:
    """While the cut reader itself works, the files it opens are its own."""

    def __enter__(self) -> None:
        _depth.n = getattr(_depth, "n", 0) + 1

    def __exit__(self, *_: object) -> None:
        _depth.n -= 1


def note(kind: str, text: str) -> None:
    """One line of the list, once."""
    if _list and (kind, text) not in _written:
        _written.add((kind, text))
        with at_work(), open(_list, "ab") as fh:
            fh.write(json.dumps([kind, text]).encode() + b"\n")


def note_path(path: Any) -> None:
    """One opened file, unless the cut reader is at work."""
    if not getattr(_depth, "n", 0) and isinstance(path, str | bytes | os.PathLike):
        note("open", os.path.realpath(os.fsdecode(path)))


def is_rules(frame: types.FrameType) -> bool:
    """Whether this frame runs the rule's own program: a file in its folder that is no library and not the reader's."""
    if not RULE_FOLDER or getattr(_depth, "n", 0):
        return False
    path = os.path.realpath(str(frame.f_globals.get("__file__") or frame.f_code.co_filename))
    return path.startswith(RULE_FOLDER + os.sep) and not path.startswith(LIBRARIES) and "site-packages" not in path


def unseen(name: str) -> RuntimeError:
    """The refusal of a way to read files that no list can hold; listed, so that hiding the error hides nothing."""
    note("unseen", name)
    return RuntimeError(f"cannot be seen: {name}")


def watch_imports(call: Callable) -> Callable:
    """The same way to import; what cannot be seen is listed when the rule's own program asks for it."""
    @functools.wraps(call)
    def importing(name: str, *args: Any, **more: Any) -> Any:
        top = str(name).partition(".")[0]
        if top in UNSEEN and is_rules(sys._getframe(1)):
            note("unseen", top)
        return call(name, *args, **more)
    return importing


def refuse_filesystem(frame: types.FrameType, args: tuple, more: dict[str, Any]) -> None:
    """Refuse a file system that the rule hands to an arrow reader."""
    handed = any(c.__name__ in FILE_SYSTEMS for x in args for c in type(x).__mro__)
    if (handed or more.get("filesystem") is not None) and is_rules(frame):
        raise unseen("filesystem")


def stand_in(name: str) -> type:
    """A class in place of an arrow file system: every use of it is refused."""
    class Refusing(type):
        def __call__(cls, *_: Any, **__: Any) -> Any:
            raise unseen(name)

        def __getattr__(cls, _: str) -> Any:
            raise unseen(name)
    return Refusing(name, (), {})


class FileSystems(types.ModuleType):
    """pyarrow.fs as the rule gets it: no file system. Libraries get the real one."""

    def __getattribute__(self, name: str) -> Any:
        if name.endswith("FileSystem") and is_rules(sys._getframe(1)):
            return stand_in(f"pyarrow.fs.{name}")
        return super().__getattribute__(name)


def hook(event: str, args: tuple) -> None:
    """Python's audit hook: the files opened and the programs started."""
    if event == "open" or (event == "sqlite3.connect" and args[0] != ":memory:"):
        note_path(args[0])
    elif event in STARTS and not getattr(_depth, "n", 0):
        note("start", str(args[0]) if args else event)


def note_named(values: Iterable[Any]) -> None:
    """Every existing file that a value given to a native opener names, also quoted inside a query."""
    for value in values:
        if isinstance(value, list | tuple | set):
            note_named(value)
        elif isinstance(value, str | bytes | os.PathLike):
            text = os.fsdecode(value)
            for part in [text, *(a or b for a, b in QUOTED.findall(text))]:
                plain = part.removeprefix("file://")
                for path in glob.glob(plain) if re.search(r"[*?\[]", plain) else [plain]:
                    if os.path.exists(path):
                        note_path(path)


def watch(call: Callable) -> Callable:
    """The same call, its paths listed first."""
    @functools.wraps(call)
    def seen(*args: Any, **more: Any) -> Any:
        refuse_filesystem(sys._getframe(1), args, more)
        note_named([*args, *more.values()])
        return call(*args, **more)
    return seen


def watched_class(found: type) -> type:
    """The same class, the paths of each new object listed: set in place, or a class of its own for a native one."""
    if found.__flags__ & PYTHON_CLASS:
        setattr(found, "__init__", watch(found.__init__))  # noqa: B010
        return found

    def begin(self: Any, *args: Any, **more: Any) -> None:
        refuse_filesystem(sys._getframe(1), args, more)
        note_named([*args, *more.values()])
    return type(found.__name__, (found,), {"__init__": begin})


def watch_all(owner: Any) -> None:
    """Every public call of duckdb's module or connection."""
    for name in [n for n in dir(owner) if not n.startswith("_")]:
        call = getattr(owner, name, None)
        if callable(call) and not isinstance(call, type):
            try:
                setattr(owner, name, watch(call))
            except (AttributeError, TypeError):
                continue  # one that cannot be set


def watch_module(module: Any, names: tuple[str, ...]) -> None:
    """Wrap the openers of a library that was just imported."""
    for name in names:
        call = getattr(module, name, None)
        if call is not None:
            setattr(module, name, watched_class(call) if isinstance(call, type) else watch(call))
    if not names:
        watch_all(module)
        for name in ("DuckDBPyConnection", "DuckDBPyRelation"):
            watch_all(getattr(module, name, None))
    if getattr(module, "__name__", "") == "pyarrow.fs":
        module.__class__ = FileSystems


class Finder:
    """First on sys.meta_path: the cut reader by its name, and the native libraries wrapped once imported."""

    def find_spec(self, name: str, path: Any = None, target: Any = None) -> Any:
        """The spec of a module this file places or wraps; None for any other."""
        if name in PLACED:
            return importlib.util.spec_from_file_location(name, PLACED[name])
        if name not in NATIVE:
            return None
        for other in sys.meta_path:
            spec = None if other is self else other.find_spec(name, path, target)
            if spec is not None:
                self.wrap(spec.loader, NATIVE[name])
                return spec
        return None

    def wrap(self, loader: Any, names: tuple[str, ...]) -> None:
        """Make the loader wrap the module's openers after it has run."""
        run = loader.exec_module

        def run_and_watch(module: Any) -> None:
            run(module)
            watch_module(module, names)
        loader.exec_module = run_and_watch


if _list:
    sys.addaudithook(hook)
    sys.meta_path.insert(0, Finder())  # type: ignore[arg-type]
    builtins.__import__ = watch_imports(builtins.__import__)
    importlib.import_module = watch_imports(importlib.import_module)
    note("mark", "")
