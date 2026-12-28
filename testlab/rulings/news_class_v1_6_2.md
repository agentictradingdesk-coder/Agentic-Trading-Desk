By the night lab owner (labowner), 9 Dec 2026 02:54Z UTC. Source: 
().

Newest ruling of this tool read: ruling 1 (testlab/rulings/news_class_v1_6_1.md, R0 only). This draft does not change it.

Question (B6, keeper block 02:53:19Z): all 8 decisions in decisions.toml carry 'ask: <line>' sources. The tool reads real
days, so the keeper refuses 'ask:' (keeper.py l.818, owner_needed l.786) and asks for a lab owner ruling that cites the
owner's message (l.820-823). The request has no owner's words (ASK.md "Requester": "Owner's words that started it: none").
Who defines these 8 decisions, and what are they?

Decision: the lab owner defines them (11:11:35Z: building tools is not his decision, only money
live trading are). None of these 8 spends money or touches live trading; the live switch stays out of the tool (Scribe's
owner's paste, after the release). I rule all 8 as the values now in decisions.toml, which are the "Meanings decided"
table of the design in ASK.md (rows 1-6) plus the builder's two contract decisions:
1. replace or quote: replace each '\r' and each '\n' in a text field by one space before writing; never quoting alone,
   QUOTE_ALL or a CRLF terminator. Source: requester's Output ("'\r' and '\n' inside a text field never end a row") and
   Accepted when ("their sha16 may change if '\r' becomes a space"); standard: RFC 4180 section 2 rule 6 (CR/LF allowed only
   inside quotes, which line-splitting readers such as pyarrow with newlines_in_values False do not honour). Quoting alone is
   worse: it is what breaks today; QUOTE_ALL/CRLF changes the bytes of all 116 days.
2. '\r\n' together: two spaces, one per character, no collapsing (one-for-one keeps every other byte; collapsing is a
   second rule nobody asked for).
3. which fields: every field whose value is a str, in all 24 CLASS_COLUMNS and the gold tables; non-str never touched
   (request: "the text fields of CLASS_COLUMNS"; a column list can miss a new column).
4. rows without '\r'/'\n': byte-identical to V1_5; the 108 clean days keep their class_csv_sha16 (request "Not its job",
   "Accepted when").
5. the 4 quoted days 20251107, 20251218, 20260223, 20260320: the title loses the '\r' (a space), sha16 changes, csv rows =
   MANIFEST rows (request "Correction", "Accepted when").
6. which Python the tests use: the service's S_PYTHON (news_class.sh l.36), and the planted test also passes under the
   lab's python3 (the fault depends on the csv module's version).
7. which inputs: V1_5's modules loaded with importlib from --code, never copied; the day's rows as nc_l3_classify.run gives
   them through history_run_v1; the sealed store read only, as the "before" (request "Not its job": classifier, rules and
   the store unchanged; design "Reuses").
8. where the output goes: OUT_DIR/sealed/day=D/<class name>/ only; --out inside the --code folder or the sealed store is
   refused with exit 2 before any read (request "Not its job": the tool never re-makes the history store; TESTLAB does).

Same as before on the same question: midnight_gap_check (ruling 3 and the 19:46Z ruling) took its meanings from a lab owner
ruling as source when no owner message defined them; the keeper's comment at l.850-854 says this is the accepted path.
Why the other readings are worse: waiting for an owner message that will never come stops a non-critical tool; a made-up cmsg would be a false source.

This ruling also stands as the target's source at J1: target_source = 'ruling: testlab/rulings/news_class_v1_6_<n>.md'
(this file's number; 'ask' is refused on a real-day tool, keeper.py l.862). The target is the request's "Accepted when".

What to do (builder): in decisions.toml, set the source of each of the 8 decisions to exactly
'ruling: testlab/rulings/news_class_v1_6_<n>.md', with <n> the number this draft gets when applied (the flow guard's
message names it; it should be 2). You may keep the old text before it ("ask: ... , ruling: testlab/rulings/..."), the
keeper reads from "ruling: testlab/rulings/" on (l.807). Values unchanged. Then testlab/k check at B6.
What to do (tester, at J1): target_source = 'ruling: testlab/rulings/news_class_v1_6_<n>.md' (same file).
