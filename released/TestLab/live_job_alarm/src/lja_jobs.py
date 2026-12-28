"""L1: the job table and the refusal rule. The only place where the table's columns are named."""

from pathlib import Path
from typing import NamedTuple

import pyarrow as pa
import pyarrow.parquet as pq

MARGIN_S = 10  # decisions.toml, when a job is late
TEXTS = ("job", "kind", "path")
SECONDS = ("cadence_s", "usual_publish_s", "warmup_s")


class BadTable(Exception):
    """The job table cannot be used; the text names why."""


class Refused(Exception):
    """A job's path is not an output of that job."""


class Job(NamedTuple):
    """One live job, one row of the table."""

    job: str
    kind: str
    path: str
    cadence_s: int
    usual_publish_s: int
    warmup_s: int


def limit_s(job: Job) -> int:
    """The age in seconds above which the job is late."""
    return job.cadence_s + job.usual_publish_s + MARGIN_S


def load(table_path: Path, kinds: frozenset[str]) -> list[Job]:
    """The jobs sorted by name. Raises BadTable when the table is missing, unreadable, empty or wrong in any row."""
    try:
        with pq.ParquetFile(table_path) as f:
            types = {c.name: c.type for c in f.schema_arrow}
            rows = f.read(columns=[*TEXTS, *SECONDS]).to_pylist()
    except (OSError, pa.ArrowException) as e:
        raise BadTable(f"the job table {table_path} cannot be read: {e}") from e
    wrong = [c for c in TEXTS if types.get(c) not in (pa.string(), pa.large_string())]
    wrong += [c for c in SECONDS if not pa.types.is_integer(types.get(c, pa.null()))]
    if wrong or not rows:
        raise BadTable(f"the job table {table_path} has no rows, or lacks these columns with their type: {wrong}")
    names = [r["job"] for r in rows]
    for r in rows:
        if None in r.values() or r["kind"] not in kinds or names.count(r["job"]) > 1 or min(r[c] for c in SECONDS) < 0:
            raise BadTable(f"job {r['job']}: repeated, an empty value, seconds below 0, or a kind not in {sorted(kinds)}")
    return sorted(Job(**r) for r in rows)


def refuse_alert_logs(jobs: list[Job], out: Path) -> None:
    """Raises Refused when a job's path is an alert log, by its name or where it links to, or lies in the out folder."""
    for job in jobs:
        real = Path(job.path).resolve()
        if "alert" in f"{Path(job.path).name} {real.name}".lower() or real.is_relative_to(out.resolve()):
            raise Refused(f"job {job.job}: a job's age is read from its OUTPUT and not from an alert log: {job.path}")
