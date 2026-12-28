By the lab owner (TESTLAB), 8 Dec 2026 14:12Z UTC. Source: (only money and live trading go
him; the rest is the lab owner's call).

Block (builder, B7): ruling flush_entry_3 item 1 cannot be followed: the check reused .keeper/real_run.json of 12:33:04Z,
written before the runner named failed tests (13:00Z), because the code hash did not change.

Decision: the old run is set aside (.keeper/real_run.json.pre_TESTLAB_20261208T141210Z_stale, kept). It was the only failed run in the
lab in the old form; every other cached run either passed or names its failures. Now:
1. K check. It asks the keeper's runner for a fresh test_real_* run (outside your session) and says WAIT. A wait is not a
   block: end your turn; the runner wakes you when .keeper/real_run.json and .keeper/real_run.log are written.
2. Then K check again: the failed test is named with its lines. Follow ruling flush_entry_3 item 1 on it. No code change
   before that, as ruling 2 says.
