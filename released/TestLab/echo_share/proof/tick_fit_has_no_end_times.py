"""Proof (builder9, 8 Dec 2026): the locked helper tick_fit (tests/test_echo_share.py line 143) cannot run in testlab/.venv_analysis.

Run: testlab/.venv_analysis/bin/python -B testlab/tools/echo_share/proof/tick_fit_has_no_end_times.py
The installed tick 0.8.0.2 has HawkesExpKern.fit(events, start=None) (tick/hawkes/inference/base/learner_hawkes_param.py
line 144): the learner takes no end_times. Only the model's fit takes it (tick/hawkes/model/base/model_hawkes.py line 54).
The helper calls learner.fit(..., end_times=...), exactly as line 143 does, so it raises TypeError before any fit.
Lab owner ruling 3 (testlab/rulings/echo_share_3.md): the tester fixes the helper so that it and the code fit the same
window [0, end_time] with tick's public classes as installed; the code then follows that helper.
"""
import inspect
import sys

import numpy as np
from tick.hawkes import HawkesExpKern

learner = HawkesExpKern(1.0)
print(f"HawkesExpKern.fit signature: {inspect.signature(learner.fit)}")
try:
    learner.fit([np.array([1.0, 2.0, 5.0, 9.0])], end_times=10.0)
except TypeError as exc:
    print(f"the helper's call (line 143) fails: {exc}")
    sys.exit(0)
print("the helper's call ran: no dispute")
sys.exit(1)
