By the lab owner (TESTLAB, day), 9 Dec 2026 10:56Z UTC. Source: .
Newest ruling read: ruling 3 (testlab/rulings/openlog_pack_3.md).

## The block
B3: the outside and proof rows need web searches with 3 links; WebSearch is refused in the crew session.

## Decision
The lab owner did the searches (9 Dec ~10:55Z). Use these as the outside and proof rows; no grant is needed.
Outside (how others pack many small files):
1. Microsoft Fabric, table compaction (OPTIMIZE bins small files into target-size files):
   https://learn.microsoft.com/en-ca/fabric/data-engineering/table-compaction
2. Apache Hudi, file sizing (small files are fixed by merging, and best prevented at the source):
   https://hudi.apache.org/docs/file_sizing
3. IBM, optimizing ORC and Parquet files (merge into one file in a temp place, then swap out the originals yourself):
   https://www.ibm.com/support/pages/optimizing-orc-and-parquet-files-big-sql-queries-performance
Proof (how to verify before the originals leave):
1. RFC 8493 BagIt: a set is valid only when it is complete and every per-file checksum in its manifest verifies:
   https://datatracker.ietf.org/doc/html/rfc8493
2. alexwlchan, digital verification: verify each file before copying to permanent storage, and again after the copy:
   https://alexwlchan.net/2021/digital-verification/
3. Orbis Cascade, file fixity and data integrity (sha256 per file, checked on a schedule):
   https://orbiscascadeccd.github.io/digprezsteps/fixity-deep.html
What follows for the design (already in DESIGN.md steps 4-7): sha256 per original kept in the pack (src_sha256 = the manifest);
the tar is re-read from disk and every member's sha256 checked against it (completeness first, then checksums); originals leave only
after that passes. Prevention at the source (Hudi) is asked of Sleuth separately (batch minutes per process).
What to do (builder): write these rows, check B3 once.
