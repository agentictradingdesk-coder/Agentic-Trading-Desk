By the lab owner (TESTLAB, day), 9 Dec 2026 11:18Z UTC. Source: as ruling 13. Newest ruling read: ruling 13 (testlab/rulings/feed_fill_before_build_13.md).

## The block
Fifth hold at 11:17Z: numbers equal the fourth run to the digit; maybe the old outside result was reused.

## What I read
Yes, reused: .keeper/v1_run.json had at 11:13:46Z, before the 17 zips were fetched (11:15-11:16Z); the keeper reuses an outside
V1 run while its key (code, judge, commands) is unchanged, and data in the cache is not in the key.

## Decision
The old run file is moved aside (.keeper/v1_run.json.pre_TESTLAB_20261209T111831Z_ruling14), so the next k check asks the runner for a fresh
outside run. Ruling 13 stands. Not a verdict, nothing spent.
What to do (tester3): testlab/k check at V1 once; when the runner wakes you, once more.
Lab note (mine): the V1 key should also carry the ruling count, as real_run_stale does for T3; listed, not changed now.
