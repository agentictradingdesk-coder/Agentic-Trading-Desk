# CHANGELOG: UI2
- V2.116 (9 Dec 2026, Scribe): tables and charts on a phone, after the common mobile patterns: a wide table slides inside its own box with its first column held and its right edge faded while columns are hidden (u2.css, u2.js more-r), one line per row, tighter boxes; the Live and Day chart is drawn at the phone's own width instead of a 560 px drawing shrunk to fit (dayone.js), and under 480 px the kit chart keeps at most 4 time labels, drops pin labels, puts each chart's value on its own line and leaves out gap labels that would overlap (u2chart.js); nothing changes above 760 px.
- V2.115 (9 Dec 2026, Scribe): on a phone, Live and Day open on the chart; the controls, the search and sets, the metric list and the readings follow below it (static/u2.css).
- V2.114 (9 Dec 2026, Scribe): the phone layout, second pass: the Live and Day control rows wrap instead of running off the screen, the News calendar fits the screen, the Dashboard no longer sits 5 px past each side (static/u2.css).
- V2.113 (9 Dec 2026, Scribe): the phone top bar names the open tab again (V2.112 read the tab list from inside the shell, where this part cannot see it, so the name stayed blank); the name now comes from the menu's lit link (static/u2.js).
- V2.112 (9 Dec 2026, Scribe; V2.111, a swipe row of tabs, was held and never went live): the phone layout: under 760 px the menu hides behind a ☰ button and slides in when tapped, the top bar names the tab, the page takes the whole width, wide tables slide in their own box, the KanBan lanes stand one under the other (static/u2.css, u2.html, u2.js).
- V2.110 (9 Dec 2026, Scribe): The Project first in the menu and the opening page, then Dashboard and Live (static/u2.js FACES and the bare address).
- V2.109 (9 Dec 2026, Scribe; V2.107 and V2.108 stopped at the install tests and never went live: pinned copies under tree/ edited, a ruling cell emptied): no name, no quoted requests and no message ids anywhere in the home outside the pinned copies under tree/ (Scribe, 9 Dec 2026): about 1,000 comment lines in 150 files cleaned (code unchanged: every Python file's syntax tree equal apart from comments and docstrings, every JS file parses); new release guard G16 tests/test_no_owner_v1.py fails on a name, an attributed quote, a time-stamped quote or a message id (allow list docs/NO_OWNER_ALLOW.tsv); hist_keep_v1.py: the yes flag is named after the role.
- V2.106 (9 Dec 2026, Scribe): no "with you" tag on the members (Scribe, 9 Dec 2026): static/project.js (cards) and static/teamphoto.js (name plates).
- V2.105 (9 Dec 2026, Scribe): the group photo is no longer drawn on The Project (Scribe, 9 Dec 2026): static/project.js; each member keeps its portrait, and the portrait loads static/teamphoto.js itself.
- V2.104 (9 Dec 2026, Scribe): each member is introduced with its own portrait (Scribe, 9 Dec 2026): static/teamphoto.js adds U2P.portrait (one robot, large, under a spotlight in its colour, no name plate); static/project.js shows the portrait on the left and the member's card on the right.
- V2.103 (9 Dec 2026, Scribe): an example metric card in How the agents read the market (Scribe, 9 Dec 2026): code/u2_readers/project.py adds the real card A1.S01 (long liquidations, last 5 s) as metric_brief_v3.py printed it, in plain words: means, unit, read it as, empty means, never read as; static/project.js draws it as a card under the chapter header.
- V2.102 (9 Dec 2026, Scribe): Meet the crew moves to the bottom, one member at a time (Scribe, 9 Dec 2026): static/project.js puts How the lab works second and Meet the crew last (buttons in the same order), keeps the photo, then a name switcher in the page's segment style and one full card: name, role, its abilities, its daily jobs and who it calls on; the four check lines and the grid of small cards are no longer drawn.
- V2.101 (9 Dec 2026, Scribe): How the lab works, chapters 2 to 9 written like chapter 1 (Scribe, 9 Dec 2026): code/u2_readers/project.py CHAPTERS 2-9 (risk, answer, three facts, a flowchart each; So far as a board of proven, still open, and went wrong with its lock), from the lab's procedure pages, team.toml, the metric registers and the lessons; static/project.js draws the board, a legend of only the kinds a chart uses and a "you" colour; the earlier part cards are no longer drawn.
- V2.100 (9 Dec 2026, Scribe): no "Chapter 1" written above the chapter title (Scribe, 9 Dec 2026): static/project.js.
- V2.99 (9 Dec 2026, Scribe): chapter 1 flowcharts run left to right (Scribe, 9 Dec 2026): static/project.js lays the steps in one row with arrows (two rows past six steps, the last row padded to the same step width), the outcomes hang under their step; under 1000 px it stacks.
- V2.98 (9 Dec 2026, Scribe): chapter 1 presented better (Scribe, 9 Dec 2026): the chapter buttons use the page's own segment style (chapters not written yet greyed, "soon"); one chapter at a time with a header card (the risk, how the lab answers it, three facts); one flowchart at a time picked by "See it run", drawn as a spine of steps with arrows and the outcomes branching to the right (keeper steps gold with a diamond); code/u2_readers/project.py adds risk, answer and facts to chapter 1.
- V2.97 (9 Dec 2026, Scribe): How the lab works becomes nine chapters, chapter 1 "Real work, no wandering" with three flowcharts (Scribe, 9 Dec 2026): code/u2_readers/project.py CHAPTERS (from testlab/PROCEDURE_TOOL_V1.md, FLOW.md, tools/inbox.py and team.toml [inbox], CREW_PROCEDURES); static/project.js draws a chapter strip, chapter 1 with the flows a new tool, a daily job and asking another area (keeper steps in gold, outcomes as green, amber and red pills), and keeps the earlier part cards folded.
- V2.96 (9 Dec 2026, Scribe): no owner name on any page, a smaller crew photo and short member cards (Scribe, 9 Dec 2026): static/u2.js draws "the owner" wherever the owner's first name stands, on every tab and inside the Dashboard's day frame (only what is drawn changes); static/project.js: the photo at most 720 px wide, centred; member cards smaller: name, a one-line role (code/u2_readers/project.py ROLE shortened) and one count line (daily jobs, abilities), the job lists and ability chips no longer drawn.
- V2.95 (9 Dec 2026, Scribe): the KanBan messages list stays in its box and its title tells the truth (Scribe, 9 Dec 2026): static/u2.css lets the list scroll inside its box (70% of the window at most); static/crew.js titles it "Messages, last N hours · count" when the feed states its window (new field messages_hours, read by code/u2_readers/crew.py), else "Messages · count, since HH:MM" (the feed keeps the newest 300; the 24-hour window is asked of the lab owner, whose tools/crew/board.py writes the feed); test crew_page updated.
- V2.94 (9 Dec 2026, Scribe): Last day as wide as Last hour (Scribe, 9 Dec 2026): the day skin lifts the day page's 1,240 px cap and sets its side padding to 24 px (the frame is 48 px wider), so both parts' cards line up edge to edge (measured: 240-967 px both).
- V2.93 (9 Dec 2026, Scribe): the Dashboard's Last day in The Project's designed look too (Scribe, 9 Dec 2026): static/dashboard.js lays a skin (DAYSKIN, skinDay) over the day page in the frame when it loads: the same palette, a hero card for the day's line, cards for each section and key number, blue group titles and a coloured mark by each section title; static/intel_v10.html is untouched (it is made by tools/make_intel_v10_v3.py, never hand-edited); drawing only, the page's value colours kept.
- V2.92 (9 Dec 2026, Scribe): the Dashboard's Last hour in The Project's designed look (Scribe, 9 Dec 2026): static/dashboard.js ICSS gains The Project's palette, a hero card for the hour's verdict and headlines, cards for the four key numbers and for each section, blue eyebrow labels and a coloured mark by each section title; partTitle drawn by the new .ptitle class. Drawing only, no value changed; the Last day frame (intel_v10.html) is not restyled yet.
- V2.91 (9 Dec 2026, Scribe): The Project's V2.88 look back (Scribe, 9 Dec 2026): static/project.js is V2.88's again (the V2.89 plain look undone); the V2.90 team photo (shorter, no flash) stays. V2.90 was installed HELD and never live.
- V2.90 (9 Dec 2026, Scribe): a shorter team photo with no flash (Scribe, 9 Dec 2026): static/teamphoto.js draws the scene 960 x 320 (was 390), the rows closer and a little smaller, and no camera flash.
- V2.89 (9 Dec 2026, Scribe): The Project in the Dashboard's style (Scribe, 9 Dec 2026): static/project.js uses the Dashboard's colours, flat sections under thin lines with its section titles, its headline rows (label column, text) and key tiles split by thin lines, and plain cards for the members and the book's parts; no gradients, glows or numbered badges.
- V2.88 (9 Dec 2026, Scribe): The Project's section buttons under the header, in the Dashboard's style (Scribe, 9 Dec 2026): static/project.js puts the sticky row after the header box, with the Dashboard's button colours, size and corners.
- V2.87 (9 Dec 2026, Scribe): section buttons at the top of The Project (Scribe, 9 Dec 2026): static/project.js draws a sticky row of buttons (The project, How it runs, The goal, Meet the crew, How the lab works) above the title, as the Dashboard's; a click scrolls, the button of the section in view is lit; the old row of pills under the goal is gone.
- V2.86 (9 Dec 2026, Scribe): a new top for The Project (Scribe, 9 Dec 2026): code/u2_readers/project.py ABOUT holds the text the owner read at 10:55Z; static/project.js draws a hero (title, lead, the agents do 100% of the work beside the human decides two things: direction and money), How it runs with no one watching (four cards) and a goal band; the three old pillars are no longer drawn.
- V2.85 (9 Dec 2026, Scribe): the News intro names the coin notices now in the crypto calendar (Scribe, 9 Dec 2026; news_class V1.6 live 07:34Z feeds Binance and Bybit delistings, contract closes and network upgrades): code/u2_faces/news.py SUB.
- V2.84: the Trading page: demo trades, made up, not results. Its code is not in this copy.
- V2.83: the Trading page: demo trades, made up, not results. Its code is not in this copy.
- V2.82: the Trading page: demo trades, made up, not results. Its code is not in this copy.
- V2.81 (9 Dec 2026, Scribe): Day back in the menu, after Live (Scribe, 9 Dec 2026): static/u2.js FACES.
- V2.80 (9 Dec 2026, Scribe): no hover pop-ups (Scribe, 9 Dec 2026): static/u2.js removes every title attribute and SVG title the pages draw, now and on every redraw (a MutationObserver), and U2untitle does the same inside the Dashboard's Last day frame; kept only a chart column's own numbers and why a button is off; static/u2.html logo title gone.
- V2.79 (9 Dec 2026, Scribe): The Project (Scribe, 9 Dec 2026): static/project.js rewritten: hero with the goal and three pillars, sticky section pills, framed team photo, member cards in their colour with ability chips, the book's sections as numbered cards. static/teamphoto.js global renamed U2T to U2P.
- V2.78 (9 Dec 2026, Scribe): the floor back on the KanBan and a team photo on The Project (Scribe, 9 Dec 2026): static/crew.js draws the floor again; new static/teamphoto.js (U2T, an illustration, census svg 29): the members posing in two rows, each with the tool of its job and a name plate, blinking, swaying, a wave and the camera flash; static/project.js draws it under Meet the crew.
- V2.77 (8 Dec 2026, Scribe): The Project gains How the lab works (Scribe, 8 Dec 2026; ability\" of the agents ... We added the communication system"): code/u2_readers/project.py GUIDE, one section per part of the book (~/volat_lab/BOOK/BOOK_MAP.md): its lesson, then how it runs here today from the crew procedures of 8 Dec (keepers for every ability, the inbox and one-minute tick, the tool request and flow guard, data, research, decisions, screens, reliability, running on its own); static/project.js draws them under Meet the crew with a row of buttons that scroll to each.
- V2.76 (8 Dec 2026, Scribe): one Dashboard page, a new menu and The Project (Scribe, 8 Dec 2026): static/dashboard.js draws Last hour then Last day (the intel_v10 frame sized to its content) under titles, with a sticky bar whose buttons scroll; the poll redraws only the hour part and reloads the frame when the day file changes. static/u2.js menu: Dashboard, Live, News, KanBan (the Crew board, renamed), The Project, Live Metrics; Day and Chat leave the menu and still open by address. New face code/u2_faces/project.py, reader code/u2_readers/project.py (the members' MEMBER_<NAME>.md pages under the new setting U2_SEATS), page static/project.js: what the project is about, Meet the crew (the crew floor, moved here from the board, and one card per member).
- V2.75 (8 Dec 2026, Scribe): Run health and Previous version taken off the Dashboard's buttons (Scribe, 8 Dec 2026): static/dashboard.js keeps Last hour and Last day; the two views stay in the code and open only by address (/dashboard/?view=health, /dashboard/?v=3).
- V2.74 (8 Dec 2026, Scribe): the Last hour gains headlines and three sections (Scribe, 8 Dec 2026): code/u2_readers/last_hour.py adds history (the 24 closed hours, each from its own stored last minute: BTC move, middle coin, open interest of all coins, liquidation dollars summed over coins), standouts (every coin with a reading in its own top or bottom 10%, most extreme first), next (the news calendar's next 24 h) and headlines (market, who moved it by price against open interest, liquidations against the 23 hours before, leaders, top 3 standouts, funding, next event); static/dashboard.js draws the headlines under the sky and the sections The last 24 hours (U2C.columns halves), What stands out, Next hours. Values as stored; an hour where the live layer stored no value shows a dot and says so.
- V2.73 (8 Dec 2026, Scribe): the market sky over the Last hour (Scribe, 8 Dec 2026): the new static/dashfloor.js (U2S), drawn the Crew floor's way from the last hour itself: a night harbour city, your five coins as balloons (high when the coin rose in the hour, low when it fell, capped at +-1.5%; blue up, orange down, an amber ring when unusual), orange embers falling for longs liquidated and blue sparks rising for shorts (none under $10k, more for each tenfold, at most 8), an astronomer robot on the observatory roof following them with its telescope, a blimp with the hour's newest P1 (else P2) headline, a ticker of every coin's hour; a Hide the sky button remembers the choice. Models tested by verify/dash_floor_v1 (4 of 4); its SVG is counted in docs/KIT_CENSUS_V3.tsv (svg 31), as the Crew floor's.
- V2.72: the Trading page: demo trades, made up, not results. Its code is not in this copy.
- V2.71 (8 Dec 2026, Scribe): the Dashboard opens on LAST HOUR (Scribe, 8 Dec 2026): the live layer's newest closed hour, read at its last stored minute by the new code/u2_readers/last_hour.py: BTC's move, coins up and down, the middle coin, the biggest and weakest mover, market open interest change, funding (middle, highest, lowest coin); per coin (your five BTC ETH SOL HYPE ZEC first, then the 10 biggest movers) the 1 h move, open interest change, taker balance, long and short liquidations in dollars, each with its place in the coin's own past (unusual at 90+ or 10-); the P1 and P2 news of the hour. Sources: export_coin and export_inputs (MARKET rows) of the live layer, news now.json; one computation, said on the page: liquidation dollars = stored bp x stored start open interest / 10,000. The daily page is one click away (Last day, ?view=day); the table is the kit's U2C.table.
- V2.70 (8 Dec 2026, Scribe): News intro text true again (Scribe, 8 Dec 2026): it said the rest is behind "more" (gone in V2.68/V2.69) and that the crypto calendar holds listings, delistings, upgrades and unlocks (only the CME and Deribit expiries are fed); it now says the newest 400 stories and the expiries.
- V2.69 (8 Dec 2026, Scribe): crypto news back in Live news (Scribe, 8 Dec 2026): V2.68 took away the 'more' fold and with it every market-wide crypto, tradfi and political story (P3, and P2 over the hourly limit); they are rows of the one story table again, newest first, 400 at most, with no fold line.
- V2.68 (8 Dec 2026, Scribe): four lines out of Live news (Scribe, 8 Dec 2026): no 'sources not answering' line, no 'shadow mode' line, no 'more: N other stories' fold and no 'from <file> (classifier, rules)' line; NEWS DOWN still shows when the news process stops writing.
- V2.67 (8 Dec 2026, Scribe): the live news table no longer runs over the lines below it (Scribe, 8 Dec 2026): the kit gives the story table a 520 px box whose scroll rule was never on the News page, so 82 rows spilled over the 'more' line and the source line; the box now scrolls with its header row kept on top; the browser tab's alert titles say Kuroko AI (News, Live layer).
- V2.66 (8 Dec 2026, Scribe): the UI is named Kuroko AI (Scribe, 8 Dec 2026): the menu's top shows KUROKO AI beside its mark, a candlestick drawn as a hooded stagehand with a lit visor (inline SVG in static/u2.html, no new file); the browser tab title is Kuroko AI. The tool, its folders and editions keep the name UI2.
- V2.65 (8 Dec 2026, Scribe): the Live metrics tab capped and centered, no compute column (Scribe, 8 Dec 2026): the page is 1,500 px at most, centered in the window; the metrics tables have no 'compute per tick' column.
- V2.64 (8 Dec 2026, Scribe): the Live metrics tab at full width (Scribe, 8 Dec 2026): its page has no 1,220 px cap (main.lm-main, as the Crew tab) and its tables fill their card.
- V2.63 (8 Dec 2026, Scribe): no home folder on screen and the Live metrics inputs lines gone (Scribe, 8 Dec 2026): static/u2.js draws every /Users/<name>/ in a hover or a line of any tab as ~/ (one watcher on the page; the payloads keep the whole path); the Live metrics inputs table has no title and no 'LIVE4 inputs, top 52 coins' line (a card still says why).
- V2.62 (8 Dec 2026, Scribe): the Live top in one line and the Live metrics tab in names (Scribe, 8 Dec 2026): on Live the candles, grain and window sit in the first control line; the Live metrics tables have no metric code column (the code is in the row's hover), every name shows with spaces for '_', the market and coin context readings take their name from settings/LIVE_CTX_NAMES_V1.tsv, the live engine's own rows (alarms C0, A01, A02, price bins, state) from words written from the meanings of the LIVELAYER catalogues (code/u2_faces/livemetrics.py ENGINE_WORDS); the per-coin table is titled by the name.
- V2.61 (8 Dec 2026, Scribe): the Live tab cleaned again (Scribe, 8 Dec 2026): the CHAIN badge and the 'as of day | chain | LIVE: built of declared' strip are not shown on any tab (the STALE SERVER word still shows when it applies); Live has no heading, no sub line and no 'New live metrics: ...' line (the section stays below the chart); the '● LIVE · newest minute · producers' line, the HEALTH line and the FIRES line with its fire list are not on Live (the fire marks stay on the price); the grain choice shows only when candles are on, on Day and Live.
- V2.60 (8 Dec 2026, Scribe): the Live tab cleaned (Scribe, 8 Dec 2026): candles on Live from the live price itself (one a minute: high, low and close as drawn, open = the previous close; there is no venue archive for the open day, so 'on' showed nothing); no help lines on Live (pinned and not drawn, click-the-chart keys, the fires sentence); the fifths window fixed at 14 d on Live (the live layer grades on its 14 d table only; 30 d would be new work in the live layer); the price is close + range only on Day and Live (the '+ mid' choice removed: Live had no mid).
- V2.59 (8 Dec 2026, Scribe): the new live metrics in their own groups on the Live tab (Scribe, 8 Dec 2026): u2_livechart.new_regroup puts every value, the new live metrics too, under its producer's family of settings/PRODUCER_WORDS_V1.tsv (the coin and market context readings under 'Coin context' and 'Market context', before the alarms); the two 'New live metrics' groups are gone; static/dayone.js lists a producer's new values with its other values (one 'Liquidations of the coin · A1', not two).
- V2.58 (8 Dec 2026, Scribe): the crew's trading floor above the Crew board (Scribe, 8 Dec 2026): the bakery site's way (one SVG scene, robots with a white shell and a dark visor, driven by real records) in static/crewfloor.js: a night skyline, a holo board, a ticker of the newest messages; one desk per agent with an open task or a message in the last 30 min (at most 8), each robot in a trader's hat with a PRESS card in the band; working robots type and their screens draw, waiting ones doze, stuck ones' screens blink, the sender of a note to the owner raises its hand; each new message flies as a paper from desk to desk. 'Hide the floor' keeps the choice. Census row for crewfloor.js (an illustration). Test crew_floor 5.
- V2.57 (8 Dec 2026, Scribe): the Crew board in a Trello-like look (Scribe, 8 Dec 2026): lanes with a count, cards with a colour label bar (needs you, stuck/blocked/failed, working, done), the task in up to 4 lines (whole on hover), the agent's initial and name, tags and the time; one line 'updated HH:MM' at the top; the messages fold under the board. V2.56 (held, never live): the first board. Test crew_page 5.
- V2.56 (8 Dec 2026, Scribe): the Crew tab is a board like yesterday's crew board (Scribe, 8 Dec 2026): four columns Waiting, Working (with blocked and stuck cases), Done today (with failed), Needs you, one card per task (who, time in the owner's zone, the task, chips), then the day's messages from ->; classes kb-* in static/u2.css. Reader and feed unchanged; test crew_page 5 (columns, cards, messages, age, page).
- V2.55 (8 Dec 2026, Scribe): the Crew tab /crew/ (Scribe, 8 Dec 2026): the open tasks, the agents' messages to each other (newest first), folded, the tasks closed today (gone the next day), read from the crew board's feed crew.json (setting U2_CREW_FEED; written each minute by AI_Trading_Team tools/crew/board.py, TESTLAB). New: code/u2_faces/crew.py, code/u2_readers/crew.py, static/crew.js, verify/crew_v1 (reader 8, page 6), REGISTER R30; ui2.sh FACES adds crew and the isolation proof allows the U2_CREW_FEED folder; smoke asks /crew/ and /api/crew/.
- V2.54 (27 Nov 2026, UI seat; the coordinator 15:21Z for the owner: make the Live tab lighter in memory; profile first, 15:23Z): Safari profile (footprint every minute, 15:25-15:49Z, the tab open on /live/): WebKit Malloc dirty 107 -> 319 MB (488 at a peak, back to 268 after a collection), graphics 31-61 MB flat, JIT 2 MB: the growth is the page's own objects. dayone.js: d0bMergeTail cuts the old tail and appends the new rows in place when the rows at or after since are the tail (falls back to a copy when a late row sits in the middle); a series ask draws the chart again only when the pinned series or the price got or changed a row (d0bSig) or the live minute moved. Tests live_light_js J10, J11.
- V2.53 (27 Nov 2026, UI seat; LIVE4 via the coordinator ): live_rows.form gives 'mixed' (the parquet, then the parts in name order) and tables, counts, tail read all of them; the history keeper keeps rows taken per binary file (state bin:<stem> files{name: rows}; V2.50-V2.52 state read on), a new parquet starts where the one part it replaced stopped, else at 0. Checked on the real hour 13 of all three stores: every text row up to the 13:22Z cut-off is in the binary (export_coin 1,533,315 of 1,533,315; TICKS mixed hours too). Test live_rows B14.
- V2.52 (27 Nov 2026, UI seat): THE CRASH FIX. The 8762 server of V2.51 died at 12:00:26Z and 12:40:43Z: SIGSEGV in libarrow mi_thread_init (mimalloc), crash reports ~/Library/Logs/DiagnosticReports/Python-2026-11-27-130026.ips and -134043.ips, both inside parquet::ParquetFileReader::Open called from a request thread. Reproduced alone: pyarrow 25 imported in one thread and then used in another crashes (rc 139) with the default pool, also after set_memory_pool; with ARROW_DEFAULT_MEMORY_POOL=system set before the first import, or pyarrow first imported in the main thread, it does not. Fix: u2_server.main calls u2_readers/live_rows.arrow_main_thread() before the threaded server starts (system allocator, pyarrow, ipc and parquet loaded in the main thread; the server log names the pool). The first parquet hour appeared at 12:00Z (coin store hour 11 sealed), which is why V2.50 and V2.51 ran until then. Test live_rows B13 (threads read parquet after arrow_main_thread, rc 0). The stop was not STRATEGY's gate watcher: the crash reports show a segfault in the server itself.
- V2.51 (27 Nov 2026, UI seat; LIVE4 via the coordinator ): live_now.gaps reads GAPS.parquet first (each value as text, the same rows as the tsv), else GAPS.tsv. Real dual write checked (V2.50 live): export_coin export_11.r20261127T113301_94465.arrow, 73,015 rows = the tsv's last 73,015 lines exactly; TICKS_11 the same; the history keeper took the part by rows (219,045 at 11:36Z) and X1.CTCA.S01 BTC since 11:33Z equals the tsv. Test live_rows 12 (B12 the gap log).
- V2.50 (27 Nov 2026, UI seat; the owner via the coordinator ; LIVE4 answers 10:34Z: TICKS go the same way, GAPS.tsv stays text, the live layer export follows at about 17:30Z with the same names, one writer per store, a restart adds a part): new u2_readers/live_rows.py reads an hour as export_HH.parquet, else its export_HH.r<pid>.arrow parts, else export_HH.tsv, and gives back the tsv's lines (value_text when the writer kept the text, else the float's repr; stale 1/0). live_export.newest_files names a binary hour by its key, hour_size, tail_lines and contract_of take it (a binary hour has no header: the writer's contract); live_cadence (read_root, read_inputs, ticks) and live_now use them; the history keeper reads a binary hour by rows (state bin:<stem>: per part, then the parquet; one part seen: the parquet goes on where it stopped; more: read again, the reader drops repeats) and never reads its tsv. Proof: a real coin hour (4,380,900 rows) written by LIVE4's ll_store_v1 gives back the tsv lines exactly from the open part and from the parquet (6 MB against 281 MB). Test live_rows 11.
- V2.49 (27 Nov 2026, UI seat; to the coordinator's ): V2.48's code and pages with U2_TRIM_KEEP_DAYS "7" back in settings/ui2_settings.json, so the live keeper trims ui2_live_hist/_old and the Live cache (V2.47 rules: a cache kind only where lab_days_live holds its sealed store; the rest moves to cache_live/_kept). V2.48 stays HELD, never current.
- V2.48 (27 Nov 2026, UI seat; to the five-point lighter Live tab): (1) /api/live/?part=series takes since=<us>: every series and the price come cut to the rows at or after it (u2_livechart.tail_rows; counts stay the whole day's); the page asks from 10 min before the live layer's newest minute and puts its kept rows in front (dayone.js d0bMergeTail, d0bMergePrice), a full ask every 30 min (largest late row seen: 43 s); measured 3.4 MB to 0.25 MB an ask, and the merged rows equal a fresh full answer on all 18 series. (2) /api/livenow/ takes open=1&cg=&mg=: only the open groups' rows, the counts as coin_n and market_n; the table asks every 30 s (was 5 s), at once when a group opens; 0.58 MB to 9 KB. (3) The chart is drawn again on a price tick only on a new minute or at most every 15 s when the price moved (was every 3 s). (4) No series ask while the tab is hidden. (5) A new UTC day reloads the Live page; a page hidden and open more than a day reloads (u2.js). (6) No TEST label on the Live and Live metrics pages (the group names, the strip, the band, the producer names, the banners, the Live metrics titles); every metric is still listed and drawn. Settings: U2_TRIM_KEEP_DAYS removed from this machine's file, so V2.47's nightly trim stays off until the owner says yes. Tests: live_light 5, live_light_js 9; H11, G4, M9 and their planted bugs now check that no TEST label is left.
- V2.47 (27 Nov 2026, UI seat; UI days not needed are deleted, the live history and live cache keep the last 7 days, nothing the Live or Day tabs read is lost, a day goes only after its sealed copy exists): new code/u2_readers/live_trim.py, called once a day by the history keeper (u2_livehist.trim_once) after the move. (1) ui2_live_hist/_old/day=<D> 7 or more days old is deleted; a day holding anything but keeper files is skipped. (2) cache_live/<D> 7 or more days old, only when lab_days_live/day=<D> exists: px, a1, a1band, flow, ind are deleted each only when its sealed store holds files (PRICE needs index.json); ml.bin and any kind without a sealed store move to cache_live/_kept/<D>; the day then leaves the Live day picker (the Day tab reads the sealed day). Today and yesterday are never touched. Only the keeper of the server using its settings file's own Live cache trims (smoke and gate servers never); new optional setting U2_TRIM_KEEP_DAYS (7; absent = no trim). Each trim line in cache_live/hist/hist_moves.log. Test verify/live_trim_v1 (11). Dry run on 27 Nov: _old 26.0 GB, cache 7.05 GB deleted, 1.5 GB kept in _kept.
- V2.46 (4 Nov 2026, UI seat): (1) Enter did nothing because the built-in browser reaches only this UI's port and the chat runner is on another: new code/u2_chatrun.py passes /chatrun/* to the runner (token, Host, cross-site and Origin doors, 8000-character limit, stream copied as it comes, not in the API log), the page uses only those routes and shows a line when a call fails or the runner is down; the question stays in the box. (2) The logo is three rising candlesticks in the accent blue (was an orange spark), the Send arrow is a trade-arrow (rising line with head), Stop stays the square; the chat page is full width with a centred column (860 px) and a centred greeting. Tests: chat_proxy 17, chat_kit 9, chat_page 8. Not changed: the runner (UI_CHAT V1_0), what the chat may read or run.
- V2.45 (4 Nov 2026, UI seat; look approved 08:29Z): the Chat tab. Claude's layout in UI2's colours (centred greeting, one soft box, his message in a bubble, folded tool steps, Claude's text in serif); the side bar lists the pages and the recent chats. Read-only: the chat runs in UI_CHAT V1_0 (its own runner, the owner's own Claude login, no API key, released tools and the days Sep 2025 to 30 Sep 2026 only). New: u2_faces/chat.py, u2_readers/chat_state.py, static/chat.js, kit U2C.chatThread and U2C.chatComposer (manual entries), settings U2_CHAT_STATE/U2_CHAT_RUNNER/U2_CHAT_SETTINGS, register R25 to R27, tests chat_state, chat_kit, chat_page.
- V2.44 (3 Nov 2026, UI seat; UI contract rule, every new layer output in the UI): Live/live_inputs V0_12 (still TEST) writes GAPS.tsv; the Live tab's TEST section shows today's gaps (from, to, minutes, cause on hover). The live job stops the previous edition's history keeper after the switch.
- V2.43 (3 Nov 2026, UI seat; DSK 13:32:57Z OK): the history keeper moves chart history days older than yesterday whole to ui2_live_hist/_old/ once a day (rename, never over an existing day, never a delete); each move in <cache>/hist/hist_moves.log. Deleting _old is not approved.
- V2.42 (3 Nov 2026, UI seat): V2.41's content; V2.41 passed every test and the gate but its live job stopped at the documents gate (TOOL_CARD.md did not name the edition): nothing moved. The card now names V2.42.
- V2.41 (3 Nov 2026, UI seat): V2.40's content; V2.40 stays HELD, never current: its smoke asked a new metric before the smoke server's own Live cache was made (NOT-YET<live>); the check now accepts that word.
- V2.40 (3 Nov 2026, UI seat): V2.39's content; V2.39 stays HELD, never current: its gate found producers_where.day counting the new producers (now the old ones only), and two Live routes slower (the picker list is now made at most every 30 s, and a series ask makes it only when it asks a new metric).
- V2.39 (3 Nov 2026, UI seat): every new live metric of Live/live_inputs is in the Live chart's picker, under 'TEST · New live metrics: this coin' and '... the market', one group per producer with plain names; picked, it draws for the day like the others: a price on the price (unit price), counts as steps, word readings as a state strip, the rest as a band; sets keep them. Today's history: a keeper process reads LIVE4's files once into U2_LIVE_HIST (WDBLACK, 16 bytes a row, about 2.5 GB a day). The gate compares old entries with --drop-new (compare_api_v6).
- V2.38 (3 Nov 2026, UI seat): the Live tab shows every new live metric of Live/live_inputs V0_10_2, TEST: a strip under the heading with counts; under the chart, this coin's and the market's metrics by group (register family or context part), each with value, cadence, since last arrival, late flag, known after, empty reason; compute per 1 min tick per store. Word values kept as words (also on Live metrics). Contracts live_coin, live_ctxm; names from the released context producer.
- V2.37 (2 Nov 2026, UI seat; LIVE4 19:37:14Z): the Live metrics tab shows LIVE4's new inputs trial, TEST: each metric, cadence (register, then the contract), late by arrival, missed ticks, known after, empty values with their reason, newest per coin; compute per tick by producer and all together.
- V2.36 (2 Nov 2026, UI seat; coordinator 14:39Z on the owner's rules: the 1 s and 100 ms bars are compute time per tick, the known delay is the planned wait): LATE only when the next value has not arrived (a cadence after the last arrival + 1 s); known after a plain number with no flag; the within 1 s column removed; a compute per tick column ready for LIVE4.
- V2.35 (2 Nov 2026, UI seat): the Live metrics tab: every metric in the live export, cadence from METRICS_V1, age, late flag, missed ticks, known after, newest value per coin, asked every 5 s. Kit table passes filters and sort. Compute time waits on LIVE4 (UI-cadence).
- V2.34: the Trading page: demo trades, made up, not results. Its code is not in this copy.
- V2.33 (1 Nov 2026, UI seat): V2.32's content; V2.32's install stays HELD and burnt: J20265752 stopped at its planted bugs, the script copied read-only files from the install (fixed: copyfile). Nothing else changed.
- V2.32: the Trading page: demo trades, made up, not results. Its code is not in this copy. On the Live tab, the live export has its own reader (code/u2_readers/live_export.py) and contract.
- V2.31 (1 Nov 2026, UI seat; -10:33 Berlin "go ahead and include all this in the handover"): the UI's data contracts
  in the home, and LIVE4's V2.30 review items. Output-same: the market page is text EQUAL and pixel EQUAL to V2.30 (market, BTC, ETH,
  SOL; cloud harness, receipt cloud_v231). (1) contracts/: one machine contract per store the UI reads (intel_days_v3 QUANT,
  lab_days LAYERS, lab_days_live, livelayer_state, feed_v2, news_class_v1 LIVE4), each with its
  owner's ruling (board 1 Nov 08:57-09:07Z); tools/check_data_contracts_v3.py and `bash ui2.sh contracts <settings>`. V3 of the
  checker: a market day held upstream (no LAYERS BUILT_<D>.ok, e.g. 31 Oct) is a WARN naming the marker, not a FAIL (
  Berlin: the day is not built for missing information). (2) verify/data_contracts_v3/test_page_keys_v1.py: every key the market page
  reads is in intel_days_v3.json or named in contracts/PAGE_TOKENS_NOT_DATA_V1.tsv (STRATEGY finding 1: 29 keys were missed). (3) The
  page no longer asks for the price ladder (QUANT dropped derived.LADDER, R24; the V2.30 page read it and drew nothing). (4) LIVE4
  UI-162937 item A: the quadrant glyph was inked by style="color:'+...; now a fixed class of the page (qg-<quadrant>, same ink); the
  coin words by the kit's new U2C.inkWord; the make, guard G14 V3 (docs/KIT_CENSUS_V3.tsv) and check_shapes_v2 S9 refuse a colour set
  from a value (G14 V3 counts 6 kit or shell inks left in dayone.js and u2.js as its baseline). (5) Guard G16 tests/test_version_v1.py:
  ui2.sh VERSION, TOOL.json, README, ARCHITECTURE and CHANGELOG name one edition (V2.29 and V2.30 shipped with VERSION=V2.28).
  (6) docs/DATA_MAP_V2.tsv (a machine_contract column) and docs/UI_DATA_INTERFACE_V2.md (today's names; the ladder rows struck);
  REGISTER R16, R18 updated, R19 new. (7) LIVE4 item 7: the release job's GATE_PASS.txt writes the times rule with its evidence (each
  SLOW route and the memory before and after). Past editions to archive/: make v2, kit block v2, shapes v1, census v2, verify/intel_v10_2,
  verify/kit_shapes_v1, the V1 data map and interface, KIT_CENSUS_V2.
- V2.30 (31 Oct 2026, UI seat): V2.29 with one register row fixed. V2.29 was installed HELD by J20265347 and stopped at its
  tests from the install: guard G15 found REGISTER row R05 still naming tests/test_kit_census_v1.py (moved to tests/archive); it never
  became current (an installed edition is never overwritten, so the fix is a new edition). Lesson: G15 runs on the whole dev home
  before a release is filed, never on a partial copy.
- V2.29 (31 Oct 2026, UI seat; refactor R5 finished; LIVE4's review UI-142041 of V2.28, PASS WITH ITEMS): CORRECTION of V2.28: its line "every chart on the kit, G14 0 0 0, R5 done" was false. The market page still drew its hour
  heat map, its 14-day grid, the tile map, the session and bucket columns, the account-size bars, the flow steps and the panels'
  bars and markers with its own styled HTML and its own colours (the page's green and red), and the Dashboard's funding bars and
  liquidation columns the same way; G14 counted only svg, the chart library and tables, and the make looked only before the first
  script (LIVE4 must-fix 1). (1) The kit learns the shapes of a report page: heatGrid, shadeScale, shadeSwatch, treemap, meter (fill,
  signed, mark, parts, flow) and columns, one shade rule, kit roles only, a wrong spec refused whole with BREAK (verify/kit_shapes_v1
  16 tests, mutants 22; CHART_CANON entries; REGISTER R18). (2) The market page draws them through the kit (tools/make_intel_v10_v2.py
  with tools/intel_v10_kit_v2.js and the new tools/intel_v10_shapes_v1.js; three drawings no longer called since V2.28, the ladder's,
  leave; the make refuses a page whose script sets a size or a colour from a value or holds the old green or red); the Dashboard's
  bars and columns are the kit's. The one visible change: green and red become the kit's blue and orange (the page's captions
  already said "orange below 0, blue above"), shown to the owner first. Proven in Chromium on 27 Oct (cloud harness): the page as text
  and every hover text EQUAL to V2.28 for the market (8 views) and 3 coins; the shapes against the day file 19 of 19 (and on the
  Hyperliquid test day); V2.28's page fails that check 6 times (its green and red, its own shapes); mutants of both blocks 22 of 22.
  (3) Guard G14 V2 (tests/test_kit_census_v2.py, docs/KIT_CENSUS_V2.tsv): two more counts, a size set from a value and a colour
  made from a value, in the whole file; measured on V2.28 intel_v10.html style 25 shade 19, dashboard.js style 5 shade 3; now 0 on
  every served file. (4) The kit's time chart (LIVE4 must-fix 2): grow() keeps the series' inkBy, adds the grown rows to what the
  readout and the edge names read and moves the last row (readLast follows it); a series with inkBy names its legend's role (the
  funding bars: dim); a series index that is not a whole number refuses instead of throwing; a refused series keeps its word in the
  readout (verify/kit_timechart_v3 31 tests, mutants 28, the 9 new ones on what V2.28 changed). (5) The spark: a shorter run ends at
  the newest row, kit roles only, a dash per run (kit_spark_v3 10 tests, mutants 12). (6) The market page: a chart that fails
  prints the kit's BREAK instead of a raw error, and the two rich charts run inside it. v2 tests, census v1 and the v1 make to archive/.
- V2.28 (31 Oct 2026, UI seat; refactor R5, the charts): (1) the kit's time chart learns what the market page's charts need, all optional so every earlier chart draws as before:
  value formats (fmt), a left scale, an ink per point by role, line width, series left out of the readout or the legend, a
  reference level (ref), a minimum scale range, names at the right edge, pane titles, the readout's time words, an extra line and
  the last row when the pointer is away, no scroll/zoom, empty bars after the last row, and the ladder of amounts by price level on
  the price axis (verify/kit_timechart_v2: v1's 15 + 10 tests, mutants 17; v1 to verify/archive/). The kit's spark draws several
  runs on one scale (kit_spark_v2 7 tests, mutants 9; v1 to verify/archive/). (2) The Dashboard's market page is static/intel_v10.html,
  made by tools/make_intel_v10_v1.py from intel_v9.html and the V10 block (tools/intel_v10_kit_v1.js): the 14-day lines, the
  hourly lines and bars, the day chart, the coin table (every coin, the kit's sort, a row opens the coin) and the two rich charts
  (the coin's candles with forced orders, open interest, funding and takers + CVD on a left scale, the ladder when the file has
  it; every coin's path with the median bold and the top and bottom 3 named at the edge) are the kit's. The page as text outside
  the drawings is EQUAL to V9 for the market and 3 coins (verify/intel_v10/text_eq_v10_v1.js), the V9.6 page check passes on it
  (37 of 37), the drawings checked against the day file (check_intel_v10_v1.js 18 of 18, mutants 8 of 8, the cloud harness on 27
  Oct), the served page is the made one (test_make_v10_v1.py in units). G14: hand drawing left 0 (svg 0, lwc 0, table 0 on every
  served page): refactor R5 done.
- V2.27 (31 Oct 2026, UI seat; refactor R5, the charts): (1) the Live tab's coin metric chart is the kit's one time chart (U2C.timeChart, was the chart library called by the tab):
  the kit's ink, a legend with the metric's name and unit, the stored value under the pointer, and a stretch with no stored value
  breaks the line with a note (it was joined silently); it grows each minute through the kit's grow(); LIVE_TAB.chartSpec (pure;
  verify/live_chart_r5_v1 4 tests, mutants 7). (2) The kit gains spark(values, o): a short run of stored values in a tile, breaking at a
  missing value, the newest as a dot (verify/kit_spark_v1 6 tests, mutants 7; CHART_CANON entry; REGISTER R17). (3) The Dashboard's
  tile and coin drawer sparks are the kit's (verify/dash_spark_r5_v1 2 tests, mutants 4); the coin drawer no longer restyles a path
  that the kit does not draw. Checked in Chromium on planted payloads (old and new side by side). G14: dashboard.js svg 3 -> 0,
  livelayer.js lwc 1 -> 0; left: intel_v9.html (svg 12, lwc 2, table 1), QUANT's page (REGISTER R16: ask QUANT first).
- V2.26 (31 Oct 2026, UI seat): the old page (page, chart
  byChart, passes and the 28 helpers and constants only they used; the trades, strategy, storms, models, conductor and money panels;
  off since V1.50 RIDER 3, 5 Oct: "until the build carries the fires"; no server answer reached it) moved out of static/dayone.js whole
  to team/UI/retired/ui2_home_v226/ (the V2.25 file and the removed lines, never deleted): 6,129 -> 2,189 lines. The Day tab draws the
  same (Chromium, planted Day payload: the page's HTML EQUAL old vs new for /day/ and /day/?coin=ETH). An answer without the Day tab's
  mode (a face that threw) now shows its word card, never a page; part=parts says it is a light answer, as part=series and part=fire
  did. Proof (team/UI/proposals/v226_wip/proof, acorn vendored): V2.25 minus the named line ranges with 2 named replacements is V2.26
  byte for byte, only declarations were removed, and nothing left in V2.26 is unreached but 8 named kit aliases (5 of 5).
  verify/day_route_v1 (5 tests, mutants 8). G14: dayone.js tables 8 -> 0, all tables 9 -> 1 (intel_v9.html, with its charts next).
- V2.25 (31 Oct 2026, UI seat; refactor R5; average UI work, shipped on its proofs): the Day tab's
  one live table, the clicked metric's about table, is drawn by the kit's one table: the same rows in the same order with the same
  words (the card's columns or its words, the unit; for lab_days the code and part, may, never; the clock ruled with its reason on the
  row's hover, the clock built), a head row, the catalogue file on each value's hover, and a named word in an empty value (was a
  blank); the page's CSS keeps it as compact as before in the side panel. d0bAboutSpec (pure; verify/day_about_r5_v1 4 tests with the
  real kit, mutants 10); checked in Chromium on a planted Day payload (old and new side by side). A comment that spelled '<table>' is
  reworded (G14 counted it). G14: dayone.js tables 10 -> 8, all tables 11 -> 9: the 8 left are in the old page (page(), kept and not
  called since V1.50 RIDER 3, 5 Oct), which no server answer reaches; what to do with it is the owner's call (asked 31 Oct).
- V2.24 (31 Oct 2026, UI seat; refactor R5; average UI work, shipped on its proofs
  Berlin): (1) the page frame (static/u2.js) draws its 3 hand tables with the kit's one table: a list of records (a head per field in
  first-seen order, named with spaces, a number column only when every value is a number, a record inside a cell drawn as before), one
  record as field and value rows, and the as-of strip; frameName, frameRecords, frameFields (pure; verify/frame_r5_v1 10 tests, mutants
  8). (2) The News event drawer: the same 7 fields in the same order with the same words, drawn by the kit; an empty coin, status or
  event id wears a named word (was a blank); NEWS_CAL.evFields (pure; verify/news_ev_r5_v1 4 tests with the real kit, mutants 8).
  G14: u2.js tables 3 -> 0, news.js 1 -> 0, all tables 15 -> 11 (dayone.js 10 and intel_v9.html 1 left). The kit is unchanged.
- V2.23 (31 Oct 2026, UI seat; refactor R5, the Live table): its 3 hand tables onto the kit's one
  table: the alarms of today (the same 10 columns, a NEW fire keeps its mark and row colour, a row opens its coin), every coin x every
  metric (group heads, the recorder's 3 columns live every 3 s and the live layer's cells changed in place each minute as before, a
  heading's hover says its meaning and name source, a row opens the coin) and the coin drawer (one table per group, the metric opens its
  chart). The page's sort is the kit's; an empty cell is a named word (not yet, empty, none) with its reason. LIVE_TAB (pure:
  verify/live_tab_r5_v1 13 tests, mutants 10). The kit: cell_ref after the drawing, head_title (kit_table_v4 22 tests, mutants 21;
  kit_table_v3 to verify/archive/). G14: livelayer.js tables 3 -> 0, all tables 18 -> 15.
- V2.22 (31 Oct 2026, UI seat; refactor R5 for every tab: each table keeps its columns, words
  colours and gains sortable heads, the source on hover and a named word in empty cells): (1) the kit's one table gains what the
  remaining tabs need: a column's own drawing (node), a cell class, a row click (on_row), group heads (groups) and live cell handles
  (cell_ref) (verify/kit_table_v3: 21 tests, mutants 19; kit_table_v2 to verify/archive/). (2) The Dashboard's 2 hand tables onto it:
  the run-health tables (recorder streams, alarms today, processes, disks) and the coin table of the previous version (arrows and
  bands kept, a row opens the coin, the Move/Funding/Liq buttons set the kit's sort); INTEL_FMT.tableSpec and coinRows (pure,
  verify/intel_dash_r5_v1 17 tests, mutants 8). G14: dashboard.js tables 2 -> 0, all tables 20 -> 18.
- V2.21 (31 Oct 2026, UI seat) = V2.20 + its 2 review fixes (V2.20, J20265125, installed HELD, never current): (1) CONDUCTOR
  UI-114625 must-fix 1: a day box shows its high-impact (P1) events first, then the earliest, in time order (dayShow; a P1 at place 3
  no longer hides under '+1 more'); 4 tests and 2 mutants more (51 tests, 15 mutants). (2) LIVE4 UI-114625-2 item 2: the day drawer
  ('+N more') is outside #nw-root, so its events had no colours: the drawer gets the calendar's event styles. Page check 13 of 13.
- V2.20 (31 Oct 2026, UI seat; the News calendar's look; he chose "Compact, 6 weeks"): the 6-week grid fits one screen
  (rows 62 px, were 120 and taller; on a 2243x958 window the grid ends at 697 px, was 1,239); each event one line, its full name on
  hover; a day shows its first 2 events and '+N more' on its date line, which opens the whole day in the drawer; the next high-impact
  event (and the next of any kind) is one line (was two cards, 130 px). NEWS_CAL.dayShow (pure; verify/news_cal_v1 47 tests, 6 new;
  mutants 13 of 13, 4 new). The old calendar table (function calendar, no caller since 28 Oct) left news.js: hand tables 2 -> 1 (G14).
  The page checked in Chromium on the real calendar file + 3 planted rows (team/UI/proposals/v220_wip/page_check, 10 of 10). The day
  by day list below the grid is unchanged.
- V2.19 (31 Oct 2026, UI seat; the answers do not change): (1) LIVE4's item from the V2.16 review (hb/LIVE4.txt ): save_rows reads the rows a short open-day file still holds, as before, and the
  server log says SHORT FILE <file>: the save names N bytes, the file holds M, once per file and size (livelayer._short); verify/live_tear_v1
  check 12 and mutant 6 (8 of 8, 6 of 6; check 12 fails on V2.18's code). (2) TOOL_CARD: the G14 counts point to the CENSUS line of
  `ui2.sh units` instead of V2.13's numbers (LIVE4's item, hb/LIVE4.txt 11:23:01Z). (3) The V2.18 entry names its lesson right: BL45.
  V2.18 went live on 8762 (J20265102), GitHub 15324db (J20265101); the V2.15 file cache_live/alarms_open.npz moved to
  volat_store/ui2/retired/ (no reader since V2.16; LIVE4's item).
- V2.18 (31 Oct 2026, UI seat) = V2.17 + one PATH_ALLOW.tsv row (TOOL.json ${HOME_DIR}/: the agent docs name the Mac's paths, as
  Strategy's tools do; the home never opens them). V2.17 was released and installed HELD by J20265089 and stopped at its tests from the
  install: the path scan found TOOL.json's 7 location paths with no allow row (lesson BL45: run bin/path_scan_v1.py on the dev home
  before filing). V2.17 was never current; its install stays as the record (an installed edition is never overwritten).
- V2.17 (31 Oct 2026, UI seat; one batch): (1) refactor R5, the News tab first: the story table
  is drawn by the kit's one table: NEWS_CAL.storySpec (pure, verify/news_story_v1, 6 tests with the real kit) gives U2C.table the same
  7 columns; P1 and P2 keep their symbol, word and colour (by tone), a story seen for the first time keeps its NEW marker and row
  highlight, the row hover keeps rule, stream, story and spread; new: sortable heads, a named word for an empty cell (no coin), the
  source on the hover, a footer counting the empty cells. The hand-drawn storyRow left the page; news.js hand tables 3 -> 2 (G14
  baseline lowered; the calendar's two wait for their own question). (2) The kit: U2C.table gains a column tone (crit, warn, dim: the
  shell's colours), order (sort on another stored field), and row_class / row_title, through dataTable's new optional rowClass /
  rowTitle (every other caller unchanged); tests verify/kit_table_v2 (16: v1's 13 unchanged + 3), mutants 13 of 13. (3) The agent files
  (Strategy's set): TOOL_CARD.md, TOOL.json, DATA_DICTIONARY.tsv, REGISTER.tsv (16 rows: how to add a metric, a tab
  a reader, a kit function; the files, functions, tests and what never to do) and guard G15 (tests/test_register_v1.py: every file,
  function, export and test the register names exists; TOOL.json = ui2.sh's commands; teeth 4 of 4, planted per column). The area
  pages AGENTS.md and PLAYBOOK.md live in team/UI/area/ and go to Trading/UI/. Gate V2 against V2.16.
- V2.16 (31 Oct 2026, UI seat; one batch; no page changed): (1) ONE SAVE, ONE
  VIEW on the Live tabs (the tear fix; J20265026 gate a's DIFFER, J20265031, lesson BL33): u2_livesnap.py wrote its data files first and
  latest.json 3.6 to 6.6 s later each minute, so a page asked in between showed rows of the next save under the last save's heading
  (C0 of HYPE: 1570 rows on one server, 1567 on the other, same heading). Now the open hours go to the slot latest.json does not name
  (alarms_open_a.npz / alarms_open_b.npz) and latest.json records the size of every record file of the open days; the readers
  (u2_faces/livelayer.save_rows and open_hours_file, used by the Live tab's u2_livechart too) read only what the save names. A closed day
  and a snapshot made before V2.16 read as before; the provenance of an open-hour row names its slot. Test verify/live_tear_v1 (7 checks
  incl. the J20265026 case through the real readers, 5 planted bugs). (2) Refactor R4c: the kit's one table, U2C.tableModel (pure) and
  U2C.table over dataTable: plain names with units in the head, numbers as stored (digits only when asked, the U+2212 minus), every
  empty cell a named word (ABSENT, NO-FIELD<key>, the read path's own), the source on the hover, sort on the stored value with words
  last, the footer counting the empty cells by column; a code name as a head is refused. 2 exports, 2 manual entries (G13: 125 = 125).
  Tests verify/kit_table_v1: node 13, mutants 9 of 9, browser 6 (Chromium, the cloud workspace; receipts team/UI/receipts/r4c_cloud_v1).
  No tab uses it yet (R5). (3) node on the Mac (J20265054: /opt/homebrew/bin/node v26.13.0): settings node is set
  so units runs the JS tests (intel 97, news calendar 41, day drop 5, kit time chart 15, kit table 13) on the Mac. Gate V2 against V2.15.
- V2.15 (31 Oct 2026, UI seat; refactor R4b, PLAN_UI2_REFACTOR_V1 R4; no page changed): the kit
  (static/u2chart.js) gets its time chart over the one external engine, Lightweight Charts 5.2.1 (vendored): U2C.chartLib (loads the
  versioned file once; a failed load prints BREAK), U2C.timePoints (one library point per stored row; null, '' or a word breaks the
  line; times in stored order, never sorted; same second: the later row drawn and counted) and U2C.timeChart (ink by role from the
  palette only, a face's own colour refused; line, step, histogram, candles; panes; the readout prints the stored value and, on hover,
  where it came from; nothingHere when nothing is stored). Measured on 5.2.1: the library joins a line across whitespace, so the kit
  stops it (the last point before a gap leaves on no ink) and draws a lone value as a dot; the shell's table style (td padding and
  height) pushed the time axis out of a two-pane chart, so the kit zeroes it inside its charts. 3 exports, 3 manual entries (G13: 123
  = 123). Tests: verify/kit_timechart_v1/test_timechart_v1.js (node, 15) and browser_timechart_v1.js (Chromium, the real library: 5
  checks; a control with the break taken out fails B2), run in the cloud workspace (no node on the Mac: J20265011); receipts
  team/UI/receipts/r4b_cloud_v1. No tab uses timeChart yet (R5 moves them one at a time). Gate V2 against V2.14.
- V2.14 (31 Oct 2026, UI seat; refactor R4a part 2, no page changed): docs/CHART_CANON_V1.md is ONE copy. Until V2.13 it held two
  copies one after the other (3,105 lines): the first with the newer wording, the second older (98 entries) yet the only place of
  condAccount, censusStrip, runStrip, the UIM82 amendment and controlCSS's "Fixed 20261005" note. Merged by
  team/UI/proposals/ui2_refactor_v1/r4a/canon_merge_v1.py into 1,819 lines, 120 entries each once (the second copy's 2 older lines in
  valueScale and dropdown, rewritten by the first, left out; both copies stay in the twin and in ui2_20260817/CHART_CANON_V1.md).
  Guard G13 is now tests/test_canon_v2.py: also each entry exactly once (teeth: an entry written twice must fail); test_canon_v1.py moved
  to team/UI/retired/ui2_home_v214/. Gate V2 against V2.13.
- V2.13 (31 Oct 2026, UI seat; refactor R4a, PLAN_UI2_REFACTOR_V1 R4, no page changed): the kit's manual comes into the home:
  docs/CHART_CANON_V1.md (a copy of ui2_20260817/CHART_CANON_V1.md, 120 entries = the 120 exports of static/u2chart.js). Two new guards
  in units: G13 (tests/test_canon_v1.py, the check that was verify_uim6.py C21 in the old tree: every export has an entry and every entry
  an export; teeth: a planted export and a planted stale entry must fail) and G14 (tests/test_kit_census_v1.py: in every served page file,
  own SVG drawing, direct Lightweight Charts calls and hand-built tables are counted against docs/KIT_CENSUS_V1.tsv and may only go down;
  a served file without a row fails; teeth: one planted createElementNS must fail). Today: svg 15, lwc 3, table 22 in 7 files; the goal
  is 0 at the end of R5. Made by team/UI/proposals/ui2_refactor_v1/r4a/r4a_apply_v1.py. Gate V2 against V2.12.
- V2.12 (31 Oct 2026, UI seat; template ask R6 from LIVE4 08:56:30Z, agreed 09:03:38Z): code/readers/ is now code/u2_readers/, so every
  top-level module and package in code/ carries the tool prefix u2_ (python keeps ONE module per name in a process, and the server also puts
  the vendored code of LAB3, FEED, LIVELAYER, BED and the old tree on sys.path). The imports in u2_server.py, u2_faces/calendar.py,
  u2_lab3day.py and the readers themselves follow; PATH_ALLOW's 3 venue rows, the build stamp and tools/server_smoke_v1.py name the new
  folder. New guard G12 in units (tests/test_prefix_v1.py): G12a the u2_ prefix, G12b no module name in two of the server's import folders,
  G12c no standard library name; a planted folder must fail all three (teeth). Nothing else changed. Made by
  team/UI/proposals/ui2_refactor_v1/r6/r6_prefix_v1.py. Gate V2 against V2.11.
- V2.11 (31 Oct 2026, UI seat; refactor R3, ARCHITECTURE_UI2_V3 layer L2): code/u2_read.py is gone: its 38 functions and the names
  they use moved WHOLE into one reader module per data store, code/readers/: common.py (the absence words, absent, wrap, _iso), legacy.py
  (the old tree's registers: store paths and eras, the walked days, word_for_missing, fold, the header's chain badge), venue.py (the venue
  archive's klines, the Day tab's candles), news.py (the old newsfeed's news and calendar). One line changed: legacy.HERE is code/, as
  u2_read.py's folder was, so every default stays. Callers: u2_server.py (LEGACY.*), u2_faces/calendar.py (NEWS.*), u2_lab3day.py (VENUE.*);
  the build stamp names the 4 reader files. The rest of u2_read.py (docstring, unused imports, unused constants) and the whole V2.10 file
  are in team/UI/retired/ui2_home_v211/. PATH_ALLOW: the 15 u2_read rows out, 3 rows for readers/venue.py (the archive candidates).
  Made by team/UI/proposals/ui2_refactor_v1/r3_split_v1.py; pyright: 0 undefined names. Gate V2 against V2.10.
- V2.10 (31 Oct 2026, UI seat; refactor R2e): u2_read.py 3,778 -> 1,707 lines, 38 functions left: the 17 functions nothing calls
  any more after R2d (the old model truth readers, the old live layer files, asof, and _pit_edition_root, which also ran at import) and the
  269 module-level names only they or nothing used, moved out whole to team/UI/retired/ui2_home_v210/u2_read_REMOVED_R2E.py (never deleted).
  Serena (no caller), a text search over code, verify and bin, and the AST check (no kept line names a removed one) agree; pyright on
  u2_read.py: 0 undefined names, 13 findings. Gate V2 against V2.9.
- V2.9 (31 Oct 2026, UI seat; refactor R2d): the routes of the OLD live layer store retired:
  /live_l0b/, /livefeed/ (with static/live.js) and /liveseries/ (${DATA_DRIVE}/volat_live_l0b; unlinked, never asked in the api logs of
  22-31 Oct; /live/ is u2_livechart on the new live layer since 22 Oct) now answer 404 "no such face", as every retired page. Moved out with
  them: the 92 u2_read functions only they reached (u2_read.py 5,806 -> 3,778 lines), u2_lab3day's feed_fields and short_of, u2_names.py
  (imported only by them). All to team/UI/retired/ui2_home_v29/ (never deleted). Reachability, Serena (all 94), a text search and the trace
  J20264880 agree; pyright: 0 undefined names (u2_read.py and u2_lab3day.py: 29 findings). Gate V2 against V2.8; the 3 routes: 200 in V2.8,
  404 in V2.9 (GOLDEN_RETIRED_R2D.tsv).
- V2.8 (31 Oct 2026, UI seat; refactor R2c):
  u2_faces/dayone.py 445 -> 25 lines: its unrouted day_one_runs (the Day tab as it read the old runs, "KEPT AND NOT ROUTED" since 5 Oct)
  moved out with the 116 u2_read functions only it reached; u2_read.py 13,177 -> 5,806 lines; u2_keys.py and u2_words.py (imported by
  nothing) moved out whole. All to team/UI/retired/ui2_home_v28/ (never deleted). Whole-program reachability (served routes, the Live
  processes u2_livesnap and u2_livefast, the unit tests), Serena (all 117), a text search and the trace J20264880 agree. pyright on
  u2_read.py: 0 undefined names, 221 -> 71 findings. day_one's code unchanged. Gate V2 against V2.7.
- V2.7 (31 Oct 2026, UI seat; refactor R2b): code/u2_read.py 19,866 -> 13,177 lines: the 197
  top-level functions and classes nothing can reach (AST graph from the 6 served tabs, the unit tests and the module's top level), none
  referenced from outside them (Serena, all 197), none called in 10 days of use (trace J20264880), moved out whole to
  team/UI/retired/ui2_home_v27/u2_read_REMOVED_R2B.py (never deleted); no kept line names one of them; pyright on the file: 0 undefined
  names before and after, 524 -> 221 findings. verify/gates (the old page gates, never run by units, naming those functions) moved out
  with them. U2_LIVE_SETTINGS -> the live layer V1.1 settings (volat_release/Live/live_layer/rendered/20261031T003220Z/
  settings_shadow.json; LIVE4 06:58:36Z: the same state and checkpoint, only the engine code paths V1_0 -> V1_1). Gate V2 against V2.6.
- V2.6 (31 Oct 2026, UI seat; refactor R2a, to ARCHITECTURE_UI2_V3 and PLAN_UI2_REFACTOR_V1): the 24 page
  modules the release does not serve (audit, boards, cell, cockpit, daylens, desk, e1-e4, era, fires, gallery, gates, home, l0b, layers,
  machine, metalabels, modelbook, models, ops, record, run) and their 26 browser files (their .js, audit.html, day.js, replay.js) moved out
  of the home to team/UI/retired/ui2_home_v26/ (never deleted; none was served since V2.0, none called in 10 days of real use: call trace
  J20264880); verify/uim66 (tested only those pages) with them. u2_server's build stamp lists the 6 served faces' files (modelbook out;
  live, livesnap, livefast, live.js, livelayer.js, intel_v9.html in). PATH_ALLOW: the l0b.py row out. The intel page chain (intel_v4-v8
  html and tools/make_intel_v4-v9) stays: intel_v9.html is made from it. Gate: the golden list (R0_BASELINE_V1) against V2.5.
- V2.5 (31 Oct 2026, UI seat; LAYERS 03:19:13Z FOR UI, THE DROP live since 03:18:21Z, J20264830): the Day tab says a producer the owner dropped is ABSENT BY DESIGN, never missing or a failed build. code/DAYTAB_DROPPED_V1.tsv
  (Y3: BASE.Y3, TAIL.Y3, BAND.BASE.Y3 and the engine fires, from 20261031) read by u2_lab3day.dropped_of; the payload gains 'dropped' and
  'dropped_ids' (a Y3 id asked or in a saved set leaves 'unknown'); on a day with no fire FIRES is the word DROPPED (from 31 Oct 2026, not a
  failed build). dayone.js: a plain '○' note for the dropped ids (the amber '△' only for the others), the PARTS stat names the drop.
  Days to 20261030 unchanged. Tests verify/daytab_drop_v1/ (8 checks, in units, against the V2.4 module kept beside them; node 5).
- V2.4 (31 Oct 2026, UI seat): nothing is read or run from the
  dev folder through UI2's own keys any more. U2_FORENSICS_ROOT points at a frozen copy of the old registers (${HOME_DIR}/volat_store/ui2/
  legacy_v1, job 20264687, 685 files read back equal); LEGACY_DATA_V1.tsv lists only those rows. Old dev-folder job templates and 4 old tests that defaulted to the dev
  folder moved out of the home (team/UI/retired/ui2_home_v24/, never deleted). Still in the dev folder, as data owned by other seats: the
  live feed (U2_FEED_ROOT, LIVE4) and the news state (U2_NEWS_STATE, LIVE5), whose own releases write there; and the runner queue.
  Not yet: the copied live layer feed class (LIVE4's file) keeps a dev-folder default it never uses (trace jobs 20264685, 20264691); it
  changes with the next vendor, which also brings home kit V1.2, whose tests need the tools' pinned Python (numpy 2.2.6; UI2 runs 2.4.6).
- V2.3 (30 Oct 2026, UI seat; LIVE4 29 Oct 10:17:45Z asks 1-2, the owner go; LIVE4 30 Oct 18:45:55Z): a Live snapshot older than 120 s is
  killed, reaped and said (KILLED_SLOW) so a fresh one starts; its stderr goes to <cache_live>/livesnap.err.log (was discarded);
  U2_LIVE_SETTINGS points at the installed live layer settings (~/volat_release/Live/live_layer/launchd/settings_shadow_LIVE_LIVE_LAYER_V1_0.json;
  same state_dir and feed_root). Test verify/livelayer_slow_v1/test_slow_errlog_v1.py (9 checks, in units; 6 of 6 planted faults caught).
- V2.2 (30 Oct 2026, UI seat; LIVE4 14:24:09Z RED FOR UI): the server keeps the Live tab fresh itself: a daemon thread in
  code/u2_faces/livelayer.py calls fresh() every U2_LIVE_KEEP_S seconds (ui2.sh exports 60; unset = off), the same one-at-a-time start as a
  page ask, so no runner keeper is needed when no Live page is open. Test verify/livelayer_keep_v1/test_keeper_v1.py (13 checks, in units;
  7 of 7 planted faults caught, the V2.1 file fails it).
- V2.1 (30 Oct 2026, UI seat; QUANT 12:04:26Z FOR UI): the Dashboard drops the A6 forced-order ladder panels that QUANT's intel R24 (J20264317)
  no longer writes: market 'Where were the forced orders?' + 'Most at risk at the close', coin 'Where were the forced orders?' + 'Forced orders
  through the day' (tools/make_intel_v9_v1.py V9.6 cut(); static/intel_v9.html remade; page check verify/intel_v9/check_intel_v96_panels_v1.js:
  V2.0 page FAIL 26/37, V2.1 page PASS 37/37 on 29 Oct). TOOL_CHECKLIST open item 1 closed (8762 runs from the install since J20264411).
- V2.0 (30 Oct 2026, UI seat): a self-contained, portable, released tool. One entry ui2.sh (check, units, run, smoke
  submit); one settings file per machine (settings/ui2_settings.json); every outside script copied into tree/
  tree_old/ (VENDOR_PLAN.tsv -> VENDOR.tsv, PATCHES_V1.json); the release serves the 4 menu tabs only (U2_FACES)
  no machine path in code (u2_settings environment mode and optional keys, defaults removed); twins moved to .twins/, older documents to
  docs/. Also today: DAYSTALE V1 (a refused PCT table greys its cells, never the Day page; J20264355) and V2 (grey cells; J20264366).
- V1 (17 Aug - 29 Oct 2026): the UI2 app in team/UI2 (home since 28 Oct); history in docs/README_UI2_V1.md and team/UI/JOURNAL_UI.md.
