# The screen

One local page, three tabs, served on 127.0.0.1 only. why: ~/volat_lab/ONE_PLACE/plans/PLAN_BOOK_PART5_WHAT_PEOPLE_SEE_PRO_PRACTICE_20261203.md

| tab | route | what it prints | from |
|---|---|---|---|
| Day | /day, /day?date=YYYY-MM-DD | each coin's row of the day table | data/tables/day_YYYY-MM.csv (tools/build_day.py) |
| Live | /live | each live reading's newest value, its age and its status; today's gaps | the live helper's snapshot; data/live/gaps_<day>.csv |
| Chat | /chat | the chat's questions and answers, each number traced | chat/THREAD.jsonl (tools/chat.py) |

Files: server.py (serves the pages, starts the live helper), pages.py (draws the pages), readers.py (one reader per
store), live_helper.py (the snapshot of the live record), static/style.css (the one style sheet).

## Rules every change keeps (checked by the gate, the page check and the tracer; a release fails without them)
1. The screen prints stored values. It computes, fills, averages and renames nothing; the one thing it works out is a
   live number's age. A number the table does not hold cannot be on the screen: ask for the column first.
2. Every number is drawn with num() in pages.py: a span with class "num", its source in data-src ("<table>|<key>|<column>")
   and on the hover. A plain name and its unit in the column's header (docs/DATA_DICTIONARY.tsv). Every empty value a
   named word: ABSENT, NOT_YET.
3. Colours by role, never green or red, and a symbol and a word beside each colour (status() in pages.py): ON_TIME,
   LATE, NOT_YET, BREAK. Text reaches 4.5 to 1 against its background.
4. A live number always shows its age; older than its limit (team.toml [screen.freshness]) it says LATE.
5. The page check and the gate judge a change; the one who made it does not. The owner releases it (tools/release_screen.py).

## Run it
- python3 screen/server.py --lab . --data data --render /day      one page, printed (no server)
- python3 tools/serve_screen.py test                               the test copy on 127.0.0.1:<test_port> (owner)
- python3 tools/serve_screen.py live                               the live edition on 127.0.0.1:<live_port> (owner)
