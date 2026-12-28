# PREP_SH_DIGEST: the card of the prep member (edition 1)

A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE. The prepare step of STREAM_HEALTH (registers/CARD_STREAM_HEALTH_V4.md, its first paragraph: THE DIGEST). It makes, for the build of D, the digests SHD_<D-1>_<Monday of D> (when not there) and SHD_<D>_<Monday of D> in {CACHE}/sh_digest_v1 through code/prod_STREAM_HEALTH_v5.py digest() (edition 4's coin_day and market_day: the same readers and packs), each checked with --check against an independent numpy read of the packs and raw logs and moved in only with 0 differences; never over a file. No value of its own: the card of the values is CARD_STREAM_HEALTH_V4.

Tests: job 8893 made and checked the digests of 19, 20 and 21 Jul (0 differences each); the builds of 20 and 21 Jul from them alone (jobs 8893, 8898) wrote bodies EQUAL to 20 Jul r7 (1326fc0bb76b93dc) and 21 Jul r7 (758d814a882055e0), T3 0 differences, T4 0 faults.

INSTALL PASS PREP_SH_DIGEST prod_STREAM_HEALTH_v5.py c8c42187315ea9a7 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8893,8898
