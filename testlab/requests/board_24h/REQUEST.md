# Procedure change request: board feed keeps every message of the last 24 h

from: Scribe through the coordinator, 2026-12-09T11:39Z
file: tools/crew/board.py
why: feed() kept only the newest 300 messages and read only task folders started on the owner's day, so the KanBan count stayed at 300 and missed yesterday's folders; there are about 1,700 messages a day.
evidence: ops/board/crew.json
what changes: feed() lists every message sent in the last 24 hours (task folders started in that window included), no cap; crew.json gets "messages_hours": 24 (Scribe's UI V2.95 reads it). Tasks are unchanged.
how we will know it works: testlab/requests/board_24h/test_board_24h.py on real lab data: the feed's message ids equal every message (inbox and task folders) sent in the last 24 h, no repeats, and messages_hours is 24. Before: want 1703 got 300 FAIL; after: 1703 = 1703 PASS; feed time 0.8 s both.
