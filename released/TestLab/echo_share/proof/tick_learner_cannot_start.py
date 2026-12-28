"""Proof (builder9, 8 Dec 2026): in testlab/.venv_analysis, tick's HawkesExpKern cannot be constructed at all.

Run: testlab/.venv_analysis/bin/python -B testlab/tools/echo_share/proof/tick_learner_cannot_start.py
tick/hawkes/inference/base/learner_hawkes_param.py line 133 sets self.events, and tick/base/base.py line 464 refuses it
("'HawkesExpKern' object has no settable attribute 'events'"). The tool must fit with HawkesExpKern (ask, B4), and the
locked tests' own recount helper (tick_fit) builds the same learner, so no code can pass until the package works.
The simulator (SimuHawkesExpKernels) does start, which is why the refusal tests pass and the fit tests fail.
"""
import sys

from tick.hawkes import HawkesExpKern, SimuHawkesExpKernels

SimuHawkesExpKernels(adjacency=[[0.5]], decays=[[1.0]], baseline=[0.1], end_time=10.0, verbose=False)
print("SimuHawkesExpKernels: starts")
try:
    HawkesExpKern(1.0)
    print("HawkesExpKern(1.0): starts")
except AttributeError as exc:
    print(f"HawkesExpKern(1.0) cannot start: {exc}")
    print(f"python {sys.version.split()[0]}; the installed tick does not work with it")
    sys.exit(1)
