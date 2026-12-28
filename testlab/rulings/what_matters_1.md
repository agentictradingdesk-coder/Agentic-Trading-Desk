By the lab owner (TESTLAB), 8 Dec 2026 07:36Z. Source: : the lab owner defines, the abilities implement; nobody waits for the owner on a technical call.

Question (tester, T2): NEAR_ZERO = 0.05 in the locked tests is a number set by hand; does rule R8 ("pass lines ... never move without the owner") make it the owner's?
Decision: no. R8 covers the pass lines a REAL result is judged by (what the lab decides to believe). NEAR_ZERO is a margin inside a test on PLANTED data, where the truth is known by construction, so it is the tester's, sized from the planted effect. Here the planted target is a + 0.5 b + noise(0.1): shuffling cluster 1 drops R2 by about 1.6, cluster 2 by about 0.4, and the noise cluster's drop is about 0 with a spread near 0.002 at n = 1440. 0.05 sits far from both sides, so it separates them and is kept as written. No locked test changes.
Why not the other reading: rewriting the three checks as pure order (no number) would also pass a tool whose noise cluster shows a large false drop, as long as the order holds; the margin catches that.
What to do: the tester clears nothing else; run testlab/k check on T2 again. Rule R8 now says this in RULES.md (8 Dec 07:36Z).
