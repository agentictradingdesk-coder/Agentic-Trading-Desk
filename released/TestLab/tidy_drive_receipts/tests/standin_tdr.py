"""The live tools/disk/tidy_drive.py, standing in as "today" in the comparisons, and how a file of the lab is found."""
import importlib.util
import pathlib


def find_up(rel):
    """A file of the lab, found by looking in each folder above this one (the keeper runs copies deeper down)."""
    for p in pathlib.Path(__file__).resolve().parents:
        if (p / rel).exists():
            return p / rel
    raise AssertionError(f"not found above the tests: {rel}")


def live_module():
    """The live tools/disk/tidy_drive.py, the base of this edition, loaded under another name."""
    spec = importlib.util.spec_from_file_location("tidy_drive_live", find_up("tools/disk/tidy_drive.py"))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
