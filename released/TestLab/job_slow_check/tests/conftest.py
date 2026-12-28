import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))


# The keeper's file. Under mutation testing (KEEPER_MUTATION=1) every property test runs at most 3 examples, whatever
# its own @settings says: the suite runs once per mutant, so it must be cheap (7 Dec 2026: compare's 42 tests took 182 s,
# 140 s of it in three property tests, and mutmut could not finish in 900 s). The normal run keeps each test's own count.
def pytest_collection_modifyitems(config, items):
    if os.environ.get("KEEPER_MUTATION") != "1":
        return
    # 7 Dec 2026 20:45Z: speed tests time the tool, they catch no planted fault; under mutation they are left out.
    items[:] = [it for it in items if not it.name.startswith("test_speed_")]
    try:
        from hypothesis import settings
    except ImportError:
        return
    for it in items:
        f = getattr(it, "obj", None)
        s = getattr(f, "_hypothesis_internal_use_settings", None)
        if s is not None:
            f._hypothesis_internal_use_settings = settings(s, max_examples=min(s.max_examples, 3), deadline=None)
