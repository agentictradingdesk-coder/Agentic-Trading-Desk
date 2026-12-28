"""Settings, release pins, runtime identity and completion verification."""
import datetime as dt
import hashlib
import importlib.metadata as metadata
import json
from pathlib import Path
import re
import shutil
import sys

HOME = Path(__file__).resolve().parent
DEFAULT = HOME / "SETTINGS_EXAMPLE.env"


class Refusal(ValueError):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def canonical(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def dump(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def settings(path=DEFAULT):
    path = Path(path).resolve()
    if not path.is_file():
        raise Refusal("SETTINGS", f"missing settings file {path}")
    values = {}
    for line in path.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition("=")
        if not sep or key in values:
            raise Refusal("SETTINGS", "malformed or repeated setting")
        values[key] = value.strip()
    if values.keys() != {"PYTHON","SEAL_UTC","REPLAY_ROOT","RECORDER_STATE"}:
        raise Refusal("SETTINGS", "use the keys in SETTINGS_EXAMPLE.env")
    try:
        seal = dt.datetime.strptime(values["SEAL_UTC"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        ceiling = json.loads((HOME/"TOOL.json").read_text())["approved_seal_utc"]
        if seal.timestamp() <= 0 or values["SEAL_UTC"] > ceiling:
            raise ValueError
    except ValueError as exc:
        raise Refusal("SEAL", "invalid or outside the approved data period") from exc
    py = values["PYTHON"]
    exe = (path.parent / py if "/" in py else shutil.which(py))
    if not exe or Path(exe).resolve() != Path(sys.executable).resolve() or sys.version_info[:2] != (3, 11):
        raise Refusal("PYTHON", "invoke the configured Python 3.11 interpreter")
    return dict(path=path, sha256=digest(path), seal=int(seal.timestamp()),
                replay=(path.parent/values["REPLAY_ROOT"]).resolve() if values["REPLAY_ROOT"] else None,
                gate=(path.parent/values["RECORDER_STATE"]).resolve() if values["RECORDER_STATE"] else None)


def gate(config):
    path = config["gate"]
    if path is None:
        return None
    data = path.read_bytes()
    if data.splitlines()[:1] != [b"RUN"]:
        raise Refusal("RECORDER_PAUSED", "recorder must report RUN before this workload starts")
    return hashlib.sha256(data).hexdigest()


def check_home():
    manifest = json.loads((HOME/"RELEASE.json").read_text())
    for name, expected in manifest.items():
        if digest(HOME/name) != expected:
            raise Refusal("RELEASE_HASH", name)
    actual = {str(p.relative_to(HOME)) for p in HOME.rglob("*.py")}
    if actual != {name for name in manifest if name.endswith(".py")}:
        raise Refusal("MODULE_ROSTER", "bundled code differs from the release manifest")
    versions = {}
    for line in (HOME/"requirements.txt").read_text().splitlines():
        name, pinned = line.split("==")
        versions[name] = metadata.version(name)
        if versions[name] != pinned:
            raise Refusal("PACKAGE_VERSION", f"{name} requires {pinned}")
    return digest(HOME/"RELEASE.json"), versions


def runtime_modules():
    # Include file-backed Python and native modules, independently of the project manifest.
    # Built-in/frozen modules are bound by the interpreter hash.
    records = {}
    files = {}
    for name, mod in sorted(sys.modules.copy().items()):
        file = getattr(mod, "__file__", None)
        if not file:
            continue
        path = Path(file).resolve()
        if not path.is_file():
            continue
        if path not in files:
            files[path] = digest(path)
        records[name] = files[path]
    return records


def check_question(declared, actual):
    if actual != declared:
        raise RuntimeError("CARD_QUESTION: the card returned a different owner question")


def new_output(directory):
    try:
        directory.mkdir(parents=True, exist_ok=False)
    except FileExistsError as exc:
        raise Refusal("OUTPUT_EXISTS", str(directory)) from exc


def read_run(directory):
    marker = directory/"COMPLETE.json"
    if not marker.is_file():
        raise Refusal("INCOMPLETE", "completion marker missing")
    data = json.loads(marker.read_text())
    if not isinstance(data, dict) or data.get("format") != 2:
        raise Refusal("INCOMPLETE", "invalid completion record")
    if data.get("receipt_sha256") != canonical({k:v for k,v in data.items() if k != "receipt_sha256"}):
        raise Refusal("RECEIPT_HASH", "completion record changed")
    if data["release_sha256"] != digest(HOME/"RELEASE.json"):
        raise Refusal("RELEASE_HASH", "different kit edition")
    outputs = data["outputs"]
    if set(outputs) != {p.name for p in directory.iterdir() if p.name != marker.name} or not {"REPORT.md","SCORES.tsv","LEDGER.jsonl"} <= outputs.keys():
        raise Refusal("OUTPUT_ROSTER", "missing or extra outputs")
    for name, value in outputs.items():
        p = directory/name
        if p.is_symlink() or not p.is_file() or digest(p) != value:
            raise Refusal("OUTPUT_HASH", name)
    return data
