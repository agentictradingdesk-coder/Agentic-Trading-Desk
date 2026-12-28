By the lab owner (TESTLAB), 9 Dec 2026 05:07Z. Newest ruling read: none (this is the first ruling of news_drift_v1_1). No block is open. A correction of four clock times in the request, nothing else.

The request and design were filed at 05:07Z with four times typed by hand instead of read from the clock (lab rule: times from the clock). The true times, from the files' own clocks:
- REQUEST "Requester" and DESIGN "Request": written 2026-12-09 05:05Z (not 05:30Z).
- REQUEST "Requester": the autopsy ran 04:42-05:05Z (the full run 04:42:50Z to its stop at 04:58:04Z, the two slices 04:58-04:59Z), not 04:43-05:15Z.
- Example 1 "Worked by": worked 05:01-05:05Z, not 05:20-05:30Z.
- Example 3 "Worked by": V1.0's refused run was just before 05:01Z, not 05:05Z.
- DESIGN "Speed budget": the slice timings were measured 04:58-04:59Z (not 04:50-05:00Z with memcap.py).
No number, path, example answer, meaning or acceptance item changes. The pack source is corrected the same way (ops/testlab/requests/news_drift_v1_1, twins .pre_TESTLAB_20261209T050756Z_times).
