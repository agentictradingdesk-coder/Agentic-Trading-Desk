# UI2: tool card

V2.116 (9 Dec 2026, Scribe): tables and charts on a phone, after the common mobile patterns: a wide table slides inside its own box with its first column held and its right edge faded while columns are hidden (u2.css, u2.js more-r), one line per row, tighter boxes; the Live and Day chart is drawn at the phone's own width instead of a 560 px drawing shrunk to fit (dayone.js), and under 480 px the kit chart keeps at most 4 time labels, drops pin labels, puts each chart's value on its own line and leaves out gap labels that would overlap (u2chart.js); nothing changes above 760 px.
V2.115 (9 Dec 2026, Scribe): on a phone, Live and Day open on the chart; the controls, the search and sets, the metric list and the readings follow below it (static/u2.css).
V2.114 (9 Dec 2026, Scribe): the phone layout, second pass: the Live and Day control rows wrap instead of running off the screen, the News calendar fits the screen, the Dashboard no longer sits 5 px past each side (static/u2.css).
V2.113 (9 Dec 2026, Scribe): the phone top bar names the open tab again (V2.112 read the tab list from inside the shell, where this part cannot see it, so the name stayed blank); the name now comes from the menu's lit link (static/u2.js).
V2.112 (9 Dec 2026, Scribe; V2.111, a swipe row of tabs, was held and never went live): the phone layout: under 760 px the menu hides behind a ☰ button and slides in when tapped, the top bar names the tab, the page takes the whole width, wide tables slide in their own box, the KanBan lanes stand one under the other (static/u2.css, u2.html, u2.js).
V2.110 (9 Dec 2026, Scribe): The Project first in the menu and the opening page, then Dashboard and Live (static/u2.js FACES and the bare address).
V2.109 (V2.107 and V2.108 stopped at the install tests: pinned copies under tree/ edited, a ruling cell emptied): no name, no quoted requests and no message ids anywhere in the home outside the pinned copies under tree/ (Scribe, 9 Dec 2026): about 1,000 comment lines in 150 files cleaned (code unchanged: every Python file's syntax tree equal apart from comments and docstrings, every JS file parses); new release guard G16 tests/test_no_owner_v1.py fails on a name, an attributed quote, a time-stamped quote or a message id (allow list docs/NO_OWNER_ALLOW.tsv); hist_keep_v1.py: the yes flag is named after the role.
V2.106: no "with you" tag on the members (Scribe, 9 Dec 2026): static/project.js (cards) and static/teamphoto.js (name plates).
V2.105: the group photo is no longer drawn on The Project (Scribe, 9 Dec 2026): static/project.js; each member keeps its portrait, and the portrait loads static/teamphoto.js itself.
V2.104: each member is introduced with its own portrait (Scribe, 9 Dec 2026): static/teamphoto.js adds U2P.portrait (one robot, large, under a spotlight in its colour, no name plate); static/project.js shows the portrait on the left and the member's card on the right.
V2.103: an example metric card in How the agents read the market (Scribe, 9 Dec 2026): code/u2_readers/project.py adds the real card A1.S01 (long liquidations, last 5 s) as metric_brief_v3.py printed it, in plain words: means, unit, read it as, empty means, never read as; static/project.js draws it as a card under the chapter header.
V2.102: Meet the crew moves to the bottom, one member at a time (Scribe, 9 Dec 2026): static/project.js puts How the lab works second and Meet the crew last (buttons in the same order), keeps the photo, then a name switcher in the page's segment style and one full card: name, role, its abilities, its daily jobs and who it calls on; the four check lines and the grid of small cards are no longer drawn.
V2.101: How the lab works, chapters 2 to 9 written like chapter 1 (Scribe, 9 Dec 2026): code/u2_readers/project.py CHAPTERS 2-9 (risk, answer, three facts, a flowchart each; So far as a board of proven, still open, and went wrong with its lock), from the lab's procedure pages, team.toml, the metric registers and the lessons; static/project.js draws the board, a legend of only the kinds a chart uses and a "you" colour; the earlier part cards are no longer drawn.
V2.100: no "Chapter 1" written above the chapter title (Scribe, 9 Dec 2026): static/project.js.
V2.99: chapter 1 flowcharts run left to right (Scribe, 9 Dec 2026): static/project.js lays the steps in one row with arrows (two rows past six steps, the last row padded to the same step width), the outcomes hang under their step; under 1000 px it stacks.
V2.98: chapter 1 presented better (Scribe, 9 Dec 2026): the chapter buttons use the page's own segment style (chapters not written yet greyed, "soon"); one chapter at a time with a header card (the risk, how the lab answers it, three facts); one flowchart at a time picked by "See it run", drawn as a spine of steps with arrows and the outcomes branching to the right (keeper steps gold with a diamond); code/u2_readers/project.py adds risk, answer and facts to chapter 1.
V2.97: How the lab works becomes nine chapters, chapter 1 "Real work, no wandering" with three flowcharts (Scribe, 9 Dec 2026): code/u2_readers/project.py CHAPTERS (from testlab/PROCEDURE_TOOL_V1.md, FLOW.md, tools/inbox.py and team.toml [inbox], CREW_PROCEDURES); static/project.js draws a chapter strip, chapter 1 with the flows a new tool, a daily job and asking another area (keeper steps in gold, outcomes as green, amber and red pills), and keeps the earlier part cards folded.
V2.96: no owner name on any page, a smaller crew photo and short member cards (Scribe, 9 Dec 2026): static/u2.js draws "the owner" wherever the owner's first name stands, on every tab and inside the Dashboard's day frame (only what is drawn changes); static/project.js: the photo at most 720 px wide, centred; member cards smaller: name, a one-line role (code/u2_readers/project.py ROLE shortened) and one count line (daily jobs, abilities), the job lists and ability chips no longer drawn.
V2.95: the KanBan messages list stays in its box and its title tells the truth (Scribe, 9 Dec 2026): static/u2.css lets the list scroll inside its box (70% of the window at most); static/crew.js titles it "Messages, last N hours · count" when the feed states its window (new field messages_hours, read by code/u2_readers/crew.py), else "Messages · count, since HH:MM" (the feed keeps the newest 300; the 24-hour window is asked of the lab owner, whose tools/crew/board.py writes the feed); test crew_page updated.
V2.94: Last day as wide as Last hour (Scribe, 9 Dec 2026): the day skin lifts the day page's 1,240 px cap and sets its side padding to 24 px (the frame is 48 px wider), so both parts' cards line up edge to edge (measured: 240-967 px both).
V2.93: the Dashboard's Last day in The Project's designed look too (Scribe, 9 Dec 2026): static/dashboard.js lays a skin (DAYSKIN, skinDay) over the day page in the frame when it loads: the same palette, a hero card for the day's line, cards for each section and key number, blue group titles and a coloured mark by each section title; static/intel_v10.html is untouched (it is made by tools/make_intel_v10_v3.py, never hand-edited); drawing only, the page's value colours kept.
V2.92: the Dashboard's Last hour in The Project's designed look (Scribe, 9 Dec 2026): static/dashboard.js ICSS gains The Project's palette, a hero card for the hour's verdict and headlines, cards for the four key numbers and for each section, blue eyebrow labels and a coloured mark by each section title; partTitle drawn by the new .ptitle class. Drawing only, no value changed; the Last day frame (intel_v10.html) is not restyled yet.
V2.91: The Project's V2.88 look back (Scribe, 9 Dec 2026): static/project.js is V2.88's again (the V2.89 plain look undone); the V2.90 team photo (shorter, no flash) stays. V2.90 was installed HELD and never live.
V2.90: a shorter team photo with no flash (Scribe, 9 Dec 2026): static/teamphoto.js draws the scene 960 x 320 (was 390), the rows closer and a little smaller, and no camera flash.
V2.89: The Project in the Dashboard's style (Scribe, 9 Dec 2026): static/project.js uses the Dashboard's colours, flat sections under thin lines with its section titles, its headline rows (label column, text) and key tiles split by thin lines, and plain cards for the members and the book's parts; no gradients, glows or numbered badges.
V2.88: The Project's section buttons under the header, in the Dashboard's style (Scribe, 9 Dec 2026): static/project.js puts the sticky row after the header box, with the Dashboard's button colours, size and corners.
V2.87: section buttons at the top of The Project (Scribe, 9 Dec 2026): static/project.js draws a sticky row of buttons (The project, How it runs, The goal, Meet the crew, How the lab works) above the title, as the Dashboard's; a click scrolls, the button of the section in view is lit; the old row of pills under the goal is gone.
V2.86: a new top for The Project (Scribe, 9 Dec 2026): code/u2_readers/project.py ABOUT holds the text the owner read at 10:55Z; static/project.js draws a hero (title, lead, the agents do 100% of the work beside the human decides two things: direction and money), How it runs with no one watching (four cards) and a goal band; the three old pillars are no longer drawn.
V2.85: the News intro names the coin notices now in the crypto calendar (Scribe, 9 Dec 2026; news_class V1.6 live 07:34Z feeds Binance and Bybit delistings, contract closes and network upgrades): code/u2_faces/news.py SUB.
V2.84: the Trading page: demo trades, made up, not results. Its code is not in this copy.
V2.83: the Trading page: demo trades, made up, not results. Its code is not in this copy.
V2.82: the Trading page: demo trades, made up, not results. Its code is not in this copy.
V2.81: Day back in the menu, after Live (Scribe, 9 Dec 2026): static/u2.js FACES.
V2.80: no hover pop-ups (Scribe, 9 Dec 2026): static/u2.js removes every title attribute and SVG title the pages draw, now and on every redraw (a MutationObserver), and U2untitle does the same inside the Dashboard's Last day frame; kept only a chart column's own numbers and why a button is off; static/u2.html logo title gone.
V2.79: The Project (Scribe, 9 Dec 2026): static/project.js rewritten: hero with the goal and three pillars, sticky section pills, framed team photo, member cards in their colour with ability chips, the book's sections as numbered cards. static/teamphoto.js global renamed U2T to U2P.
V2.78: the floor back on the KanBan and a team photo on The Project (Scribe, 9 Dec 2026): static/crew.js draws the floor again; new static/teamphoto.js (U2T, an illustration, census svg 29): the members posing in two rows, each with the tool of its job and a name plate, blinking, swaying, a wave and the camera flash; static/project.js draws it under Meet the crew.
V2.77: The Project gains How the lab works (Scribe, 8 Dec 2026; ability\" of the agents ... We added the communication system"): code/u2_readers/project.py GUIDE, one section per part of the book (~/volat_lab/BOOK/BOOK_MAP.md): its lesson, then how it runs here today from the crew procedures of 8 Dec (keepers for every ability, the inbox and one-minute tick, the tool request and flow guard, data, research, decisions, screens, reliability, running on its own); static/project.js draws them under Meet the crew with a row of buttons that scroll to each.
V2.76: one Dashboard page, a new menu and The Project (Scribe, 8 Dec 2026): static/dashboard.js draws Last hour then Last day (the intel_v10 frame sized to its content) under titles, with a sticky bar whose buttons scroll; the poll redraws only the hour part and reloads the frame when the day file changes. static/u2.js menu: Dashboard, Live, News, KanBan (the Crew board, renamed), The Project, Live Metrics; Day and Chat leave the menu and still open by address. New face code/u2_faces/project.py, reader code/u2_readers/project.py (the members' MEMBER_<NAME>.md pages under the new setting U2_SEATS), page static/project.js: what the project is about, Meet the crew (the crew floor, moved here from the board, and one card per member).
V2.75: Run health and Previous version taken off the Dashboard's buttons (Scribe, 8 Dec 2026): static/dashboard.js keeps Last hour and Last day; the two views stay in the code and open only by address (/dashboard/?view=health, /dashboard/?v=3).
V2.74: the Last hour gains headlines and three sections (Scribe, 8 Dec 2026): code/u2_readers/last_hour.py adds history (the 24 closed hours, each from its own stored last minute: BTC move, middle coin, open interest of all coins, liquidation dollars summed over coins), standouts (every coin with a reading in its own top or bottom 10%, most extreme first), next (the news calendar's next 24 h) and headlines (market, who moved it by price against open interest, liquidations against the 23 hours before, leaders, top 3 standouts, funding, next event); static/dashboard.js draws the headlines under the sky and the sections The last 24 hours (U2C.columns halves), What stands out, Next hours. Values as stored; an hour where the live layer stored no value shows a dot and says so.
V2.73: the market sky over the Last hour (Scribe, 8 Dec 2026): the new static/dashfloor.js (U2S), drawn the Crew floor's way from the last hour itself: a night harbour city, your five coins as balloons (high when the coin rose in the hour, low when it fell, capped at +-1.5%; blue up, orange down, an amber ring when unusual), orange embers falling for longs liquidated and blue sparks rising for shorts (none under $10k, more for each tenfold, at most 8), an astronomer robot on the observatory roof following them with its telescope, a blimp with the hour's newest P1 (else P2) headline, a ticker of every coin's hour; a Hide the sky button remembers the choice. Models tested by verify/dash_floor_v1 (4 of 4); its SVG is counted in docs/KIT_CENSUS_V3.tsv (svg 31), as the Crew floor's.
V2.72: the Trading page: demo trades, made up, not results. Its code is not in this copy.
V2.71: the Dashboard opens on LAST HOUR (Scribe, 8 Dec 2026): the live layer's newest closed hour, read at its last stored minute by the new code/u2_readers/last_hour.py: BTC's move, coins up and down, the middle coin, the biggest and weakest mover, market open interest change, funding (middle, highest, lowest coin); per coin (your five BTC ETH SOL HYPE ZEC first, then the 10 biggest movers) the 1 h move, open interest change, taker balance, long and short liquidations in dollars, each with its place in the coin's own past (unusual at 90+ or 10-); the P1 and P2 news of the hour. Sources: export_coin and export_inputs (MARKET rows) of the live layer, news now.json; one computation, said on the page: liquidation dollars = stored bp x stored start open interest / 10,000. The daily page is one click away (Last day, ?view=day); the table is the kit's U2C.table.
V2.70: News intro text true again (Scribe, 8 Dec 2026): it said the rest is behind "more" (gone in V2.68/V2.69) and that the crypto calendar holds listings, delistings, upgrades and unlocks (only the CME and Deribit expiries are fed); it now says the newest 400 stories and the expiries.

V2.69: crypto news back in Live news (Scribe, 8 Dec 2026): V2.68 took away the 'more' fold and with it every market-wide crypto, tradfi and political story (P3, and P2 over the hourly limit); they are rows of the one story table again, newest first, 400 at most, with no fold line.

V2.68: four lines out of Live news (Scribe, 8 Dec 2026): no 'sources not answering' line, no 'shadow mode' line, no 'more: N other stories' fold and no 'from <file> (classifier, rules)' line; NEWS DOWN still shows when the news process stops writing.

V2.67: the live news table no longer runs over the lines below it (Scribe, 8 Dec 2026): the kit gives the story table a 520 px box whose scroll rule was never on the News page, so 82 rows spilled over the 'more' line and the source line; the box now scrolls with its header row kept on top; the browser tab's alert titles say Kuroko AI (News, Live layer).

V2.66: the UI is named Kuroko AI (Scribe, 8 Dec 2026): the menu's top shows KUROKO AI beside its mark, a candlestick drawn as a hooded stagehand with a lit visor (inline SVG in static/u2.html, no new file); the browser tab title is Kuroko AI. The tool, its folders and editions keep the name UI2.

V2.65: the Live metrics tab capped and centered, no compute column (Scribe, 8 Dec 2026): the page is 1,500 px at most, centered in the window; the metrics tables have no 'compute per tick' column.

V2.64: the Live metrics tab at full width (Scribe, 8 Dec 2026): its page has no 1,220 px cap (main.lm-main, as the Crew tab) and its tables fill their card.

V2.63: no home folder on screen and the Live metrics inputs lines gone (Scribe, 8 Dec 2026): static/u2.js draws every /Users/<name>/ in a hover or a line of any tab as ~/ (one watcher on the page; the payloads keep the whole path); the Live metrics inputs table has no title and no 'LIVE4 inputs, top 52 coins' line (a card still says why).

V2.62: the Live top in one line and the Live metrics tab in names (Scribe, 8 Dec 2026): on Live the candles, grain and window sit in the first control line; the Live metrics tables have no metric code column (the code is in the row's hover), every name shows with spaces for '_', the market and coin context readings take their name from settings/LIVE_CTX_NAMES_V1.tsv, the live engine's own rows (alarms C0, A01, A02, price bins, state) from words written from the meanings of the LIVELAYER catalogues (code/u2_faces/livemetrics.py ENGINE_WORDS); the per-coin table is titled by the name.

V2.61: the Live tab cleaned again (Scribe, 8 Dec 2026): the CHAIN badge and the 'as of day | chain | LIVE: built of declared' strip are not shown on any tab (the STALE SERVER word still shows when it applies); Live has no heading, no sub line and no 'New live metrics: ...' line (the section stays below the chart); the '● LIVE · newest minute · producers' line, the HEALTH line and the FIRES line with its fire list are not on Live (the fire marks stay on the price); the grain choice shows only when candles are on, on Day and Live.

V2.60: the Live tab cleaned (Scribe, 8 Dec 2026): candles on Live from the live price itself (one a minute: high, low and close as drawn, open = the previous close; there is no venue archive for the open day, so 'on' showed nothing); no help lines on Live (pinned and not drawn, click-the-chart keys, the fires sentence); the fifths window fixed at 14 d on Live (the live layer grades on its 14 d table only; 30 d would be new work in the live layer); the price is close + range only on Day and Live (the '+ mid' choice removed: Live had no mid).

V2.59: the new live metrics in their own groups on the Live tab (Scribe, 8 Dec 2026): u2_livechart.new_regroup puts every value, the new live metrics too, under its producer's family of settings/PRODUCER_WORDS_V1.tsv (the coin and market context readings under 'Coin context' and 'Market context', before the alarms); the two 'New live metrics' groups are gone; static/dayone.js lists a producer's new values with its other values (one 'Liquidations of the coin · A1', not two).

V2.58: the crew's trading floor above the Crew board (Scribe, 8 Dec 2026): the bakery site's way (one SVG scene, robots with a white shell and a dark visor, driven by real records) in static/crewfloor.js: a night skyline, a holo board, a ticker of the newest messages; one desk per agent with an open task or a message in the last 30 min (at most 8), each robot in a trader's hat with a PRESS card in the band; working robots type and their screens draw, waiting ones doze, stuck ones' screens blink, the sender of a note to the owner raises its hand; each new message flies as a paper from desk to desk. 'Hide the floor' keeps the choice. Census row for crewfloor.js (an illustration). 

V2.57: the Crew board in a Trello-like look (Scribe, 8 Dec 2026): lanes with a count, cards with a colour label bar (needs you, stuck/blocked/failed, working, done), the task in up to 4 lines (whole on hover), the agent's initial and name, tags and the time; one line 'updated HH:MM' at the top; the messages fold under the board. V2.56 (held, never live): the first board. 

V2.56: the Crew tab is a board like yesterday's crew board (Scribe, 8 Dec 2026): four columns Waiting, Working (with blocked and stuck cases), Done today (with failed), Needs you, one card per task (who, time in the owner's zone, the task, chips), then the day's messages from ->; classes kb-* in static/u2.css. 

V2.55: the Crew tab /crew/ (Scribe, 8 Dec 2026): the open tasks, the agents' messages to each other (newest first), folded, the tasks closed today (gone the next day), read from the crew board's feed crew.json (setting U2_CREW_FEED; written each minute by AI_Trading_Team tools/crew/board.py, TESTLAB). Route /crew/ (page static/crew.js); its reader code/u2_readers/crew.py; refusals: ABSENT (no U2_CREW_FEED setting), NOT_YET (no crew.json yet), BREAK (unreadable or no tasks list); a feed older than 3 min shows a warning line.

V2.54: the Live chart merges new rows into its kept arrays in place (no whole-day copy on every ask) and is drawn again on a series ask only when a row came or changed (Safari profile 27 Nov 15:25-15:49Z: WebKit's own heap, which holds the page's scripts and elements, grew 107 to 319 MB while graphics stayed flat).

V2.53: an hour that holds its parquet and newer arrow parts (LIVE4 13:25Z: a restart sealed part of the open hour 13) is read whole, the parquet first, then the parts; the history keeper tracks each binary file of an hour by name. Text output is off since 13:22Z: UI2 reads binary only now.

V2.52: the crash fix: pyarrow is loaded once in the server's main thread on the system allocator (u2_readers/live_rows.arrow_main_thread). V2.50 and V2.51 died with SIGSEGV in pyarrow's mimalloc (mi_thread_init) when a request thread first read a sealed parquet hour (12:00:26Z, when the coin store sealed hour 11, and 12:40:43Z); 8762 ran V2.49 from 12:43Z meanwhile.

V2.51: the gap log as LIVE4 V0_14_2 writes it, day=<D>/GAPS.parquet (same columns), read first, else GAPS.tsv; checked on the real dual write: the coin store's first binary hour (export_11.r<stamp>_<pid>.arrow, 73,015 rows at 11:33Z) gives back the tsv's own lines, and the chart history kept from it equals the tsv.

V2.50: the live readers read LIVE4's binary hour files (the owner via the coordinator 10:32Z: live output moves to parquet, text off at 15:30Z): u2_readers/live_rows.py gives every reader the same lines from export_HH.parquet, else the open hour's export_HH.r<pid>.arrow parts, else the tsv; the history keeper, the live metrics table, the cadence, the compute ticks and the live export tail all use it, so the UI works before, during and after the switch.

V2.49: V2.48 with the nightly trim ON in this machine's settings (U2_TRIM_KEEP_DAYS 7; to "should it also delete UI data older than 7 days every night"); code identical to V2.48, which stays HELD (its install checks timed out at load average 40 to 48 and the trim answer came in between).

V2.48: a lighter Live tab and no TEST labels: the chart asks only for the rows from 10 min before the live layer's newest minute and keeps the rest (a full ask every 30 min); the new live metrics table asks every 30 s for the open groups' rows only; the chart is drawn again on a price tick at most every 15 s; nothing is asked while the tab is hidden; a new UTC day, or a hidden page open for more than a day, reloads once; every metric is still shown, with no TEST label on the Live and Live metrics pages. The nightly trim of V2.47 is in the code but OFF in this machine's settings (no U2_TRIM_KEEP_DAYS) until the owner says yes.

V2.47: the history keeper trims the UI's own day copies once a day (via the coordinator 07:35Z): ui2_live_hist/_old and the Live cache keep the last U2_TRIM_KEEP_DAYS days (7); a cache day goes only where lab_days_live holds its sealed day, kind by kind; what has no sealed copy (ml.bin, early days' flow and bands) moves to cache_live/_kept/<D>; only the live server's keeper trims.

V2.46: the Chat tab sends through UI2's own address (/chatrun/..., token-protected; the built-in browser reaches only this port, so Enter did nothing), says in the thread when a call fails, and has a trading logo, a trade-arrow Send button and a full-width page with a centred column. V2.45: the Chat tab: ask about the data in Claude's style; read-only; Claude Code on the owner's own login, in the runner of the tool UI_CHAT (UI2 only shows it and starts it by the reader). V2.44: the Live tab's new-metrics section also says today's gaps (Live/live_inputs V0_12 GAPS.tsv). V2.43: each night the chart history keeps today and yesterday and moves older days whole to ui2_live_hist/_old/ (never deletes). V2.42 (the edition of the V2.39 to V2.41 work): the new live metrics are in the Live chart's picker (search them, pin them, save them in sets), TEST. V2.38: the Live tab also shows every new live metric (Live/live_inputs) for the coin in view and for the market, by group, under the chart, with a one-line count under the heading; TEST. V2.37: the Live metrics tab (/livemetrics/, since V2.35) also shows LIVE4's new inputs trial and compute per tick, marked TEST. V2.36: the tab: each live metric against its cadence, late by arrival, known after as a number, compute per tick when published, per coin values.

V2.32: the Trading page: demo trades, made up, not results. Its code is not in this copy. On the Live tab, the live export has its own reader (code/u2_readers/live_export.py) and contract.

> the owner's UI: a local web page (http://127.0.0.1:8762) that PRINTS the program's stored data: every metric of a built day, the live
> layer as it runs, the market report, news and the calendar. It computes nothing. Owner seat: UI. Every command and output, exact:
> `TOOL.json`; every page's fields and empty words: `DATA_DICTIONARY.tsv`; how to add a metric, a tab, a reader or a kit function:
> `REGISTER.tsv` and `../PLAYBOOK.md`.

## In one line
6 tabs (Dashboard, Day, Live, Live layer, News, Calendar) over the lab days, the live layer, QUANT's intel days and the news stores;
each value as stored, with its plain name, unit and where it came from; every empty value a named word.

## Use it when
- the owner or you want to see a built day, the live day, the market report, the news or the calendar.
- You change what the owner sees: a new metric (usually no UI change: `REGISTER.tsv` R01, R02), a new tab (R05), a new store (R06).

## Do not use it for
- computing, filling or grading a value (the producers, the lab seats, the live layer, QUANT's intel tool);
- research answers for a seat: no seat reads UI2's `/api/` (the Strategy tools: `Trading/Strategy/AGENTS.md`);
- trading or alarms.

## Run it
Only from the release (`${HOME_DIR}/volat_release/UI/UI2/current`), only as a runner job (Q_UI), settings
`<release>/settings/ui2_settings.json`:

| command | does |
|---|---|
| `bash ui2.sh check <settings>` | settings, data folders, fingerprints, machine-path scan, Python and node |
| `bash ui2.sh units <settings>` | every unit test on planted data (seconds), the guards G12-G15, the JS tests (node) |
| `bash ui2.sh smoke <settings> [port]` | a second server on test_port: every tab and API against the real stores, then stopped |
| `bash ui2.sh run <settings> [port]` | the server (8762 is the live UI; restarted only by a UI live job with the way back written first) |

Exit 0 done, 2 refused before any output, 3 a step or a check failed (RESULT.txt says which).

## What you get
- In the browser: the 6 tabs. Hover any value: its source. An empty cell is a word (ABSENT, NOT_YET, BREAK, HAVE, or its own name).
- On disk (outside the home): run folders and the ledger (`${HOME_DIR}/volat_store/ui2/runs`), one ask log a day
  (`${HOME_DIR}/volat_store/ui2/api_log`), the Live snapshot (`${HOME_DIR}/volat_store/ui2/cache_live`).

## Know before you use it
- **The kit draws everything** (`static/u2chart.js`, manual `docs/CHART_CANON_V1.md`): `U2C.table` for tables, `U2C.timeChart` for
  charts over time, `wordChip` and `nothingHere` for empty values. A page never draws itself (guard G14 counts what is left: the newest
  count is the CENSUS line `ui2.sh units` prints, "hand drawing left: svg, lwc, table"; refactor R5 brings them to 0).
- **One save, one view** on the Live tabs (V2.16): a page never mixes two Live saves (`save_rows`, REGISTER R07).
- **Colours by role only**, never green or red (colour-blind safe); a symbol and a word beside each colour.
- **Releases**: one batch, install HELD, one job of tests from the install, gate V2 against the live edition (both spare servers from
  one clone of the live Live cache: `gate_servers_v1.py`), a review, GitHub first, then current and the 8762 restart.

## Check it worked
`RESULT.txt` ends `UNITS PASS`, `SMOKE PASS` or `CHECK OK`, and says `ISOLATION OK`. After a restart: smoke 30 of 30 on 8762, the Live
files moving, the server's working folder in the release.

## Where everything is
| what | where |
|---|---|
| release (run) | `${HOME_DIR}/volat_release/UI/UI2/current` |
| GitHub (read) | `${HOME_DIR}/Documents/GitHub/Trading/UI/UI2` |
| dev home (change here, then release) | `${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/UI2` |
| jobs and receipts | `team/UI/jobs/`, `team/UI/receipts/q_<job>/` |
| the gate tools | `team/UI/proposals/ui2_refactor_v1/` (ab_compare_v6, reask_ab_v2, gate_servers_v1, GOLDEN_ROUTES_V2) |
| what is left to do | `team/UI/proposals/ui2_refactor_v1/PLAN_UI2_REFACTOR_V1.md`; the seat's state `team/UI/STATE_UI.md` |
