# TOOL_CHECKLIST: Live/news_class V1.2 (ARCHITECTURE.md section 20; research-tool-design V4.18)

Ticked only with evidence. Pending items say what proves them.
- [x] Every section of ARCHITECTURE.md filled or N/A with its reason; facts with sources (DRAFT 31 Oct)
- [x] Requirements F1-F17 tested in the workspace: TEST1's 67 pass, the 4 script tests pass but test_fast_path_v1 (it reads WDBLACK by Mac path: the Mac run proves it)
- [x] Guards of 12.3 pass in the workspace: S01-S07, path scan (62 files), pyright code/ 0 errors, the 37 mutants (36 KILLED, 1 EQUIVALENT, the same killers as V1.1), verbatim 81/22/0
- [x] Change gate vs V1.1 in the workspace: 1,799 files, 1,261 byte-identical, 538 equal but the code identity, 0 different
- [ ] The same from the install with the dev tree and GitHub forbidden: check, units, equal vs LIVE_NEWS_CLASS_V1_1, ISOLATION OK (job)
- [ ] A real run from the install (5 min, the real feed, a test root): runs, CPU, RSS (job)
- [ ] Docs of section 16 in this edition; TOOL_CARD.md and TOOL.json read by a blind agent (H23)
- [ ] 2 reviews answered point by point (REVIEW ASK on the board)
- [ ] Release json; install; RUN_PROOF.md; the same RELEASE sha16 in home, install and GitHub; the owner's install and commit
