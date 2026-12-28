#!/usr/bin/env python3
"""make_intel_v7_v1.py (UI, 28 Oct 2026): static/intel_v7.html = static/intel_v6.html (made by make_intel_v6_v1.py), worded as a DAILY REPORT (V7.2: REPORT_WORDS), + the V7 layout of
tools/intel_v7_layout_v1.js (the owner's yes ~11:18Z to QUANT's UX_RESEARCH_TRADER_INFO_V1.md a159c0f7 section 4): 8 named sections in a fixed
order, a sticky section bar, an "Unusual today" strip from the file's flags, "est." badges, detail collapsed. Placement only.
Never hand-edit intel_v7.html: edit the layout file and run this again. Remake order: v4 -> v5 -> v6 -> v7.
USE: python3 make_intel_v7_v1.py <intel_v6.html> <intel_v7_layout_v1.js> <out intel_v7.html>"""
import sys
s = open(sys.argv[1]).read(); blk = open(sys.argv[2]).read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
# V7.2: the page is a DAILY REPORT of the closed UTC day: past tense, close values 'at <D> 24:00 UTC'.
# Applied to the V6 page text BEFORE the layout block goes in (the layout's PLACE table names the new titles). Each must match exactly n times.
REPORT_WORDS = [("Where are the majors?", "Where did the majors close?", 1), ("How broad is the move?", "How broad was the move?", 1),
  ("Who is driving the move?", "Who drove the move?", 1), ("Is leverage building?", "Did leverage build?", 1),
  ("Today vs the usual move", "The day vs the usual move", 1), ("Today\\'s move", "The day\\'s move", 1), ("Today\\'s range", "The day\\'s range", 1),
  ("Is it the coin or the market?", "Was it the coin or the market?", 1), ("Who is driving it?", "Who drove it?", 1),
  ("Is this move big?", "Was the move big?", 2), ("Is funding stretched for it?", "Was funding stretched for it?", 1),
  ("Is funding stretched?", "Was funding stretched?", 1), ("Is the book thin?", "Was the book thin?", 1),
  ("What is unusual for it?", "What was unusual for it?", 1), ("Hyperliquid: who is positioned how?", "Hyperliquid: who was positioned how?", 2),
  ("Where are the forced orders?", "Where were the forced orders?", 2),
  ("'<div class=\"lmid\">price now</div>'", "'<div class=\"lmid\">price at '+esc(closeAt())+'</div>'", 1),
  ("What can hit me next?", "What was scheduled after the day?", 2), ("at the day end", "at '+esc(closeAt())+'", 2),
  ("trades today vs", "trades on the day vs", 1), ("Nothing scheduled in the next 7 days.", "Nothing scheduled in the 7 days after the day.", 1),
  (" or the whole market, next 7 days.", " or the whole market, in the 7 days after the day.", 1),
  ("<h3>Before I trade it</h3><p>Cost, crowding, and what is unusual for", "<h3>Cost and crowding at the close</h3><p>Cost, crowding, and what was unusual for", 1),
  ("<h3>Most at risk</h3>", "<h3>Most at risk at the close</h3>", 1), ("Which coins stand out?", "Which coins stood out?", 1),
  ("None today.", "None on the day.", 2), ("n[1].count+' today'", "n[1].count+' that day'", 1),
  ("Nothing in its own top or bottom 10% today.", "Nothing in its own top or bottom 10% on the day.", 1),
  ("$('fresh').innerHTML='<span class=\"num\">'+dayWords(D.day)+'</span>", "$('fresh').innerHTML='<span class=\"num\">Daily report: '+dayWords(D.day)+', 00:00-24:00 UTC'+(builtWords(INFO.built)?', built '+esc(builtWords(INFO.built)):'')+'</span>", 1),
  ("START(I.data,I.history,{file:I.read_from,sha:I.sha16,skipped:I.skipped})", "START(I.data,I.history,{file:I.read_from,sha:I.sha16,skipped:I.skipped,built:I.file_utc})", 1)]
for a, b, n in REPORT_WORDS:
    rep(a, b, n)
rep("/* ---------- shared blocks ---------- */", blk + "\n/* ---------- shared blocks ---------- */")
rep("CUR=c;CH={};page.innerHTML=note+(c?coin(c):market());syncTop();hookCharts();hookTable();hookTabs();hookHeat();",
    "CUR=c;CH={};page.innerHTML=note+(c?coin(c):market());syncTop();hookCharts();hookTable();hookTabs();hookHeat();arrange(c);")
rep("</style></head>", """.top{z-index:30}  /* V7.1: the coin list of the header opens above the sticky section bar */
.secbar{position:sticky;top:0;z-index:20;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 0;margin:18px 0 0}
.secbar::-webkit-scrollbar{display:none}.secbar button{flex:0 0 auto;font:inherit;font-size:12.5px;color:var(--mute);background:none;border:1px solid transparent;border-radius:7px;padding:5px 10px;cursor:pointer;white-space:nowrap}
.secbar button:hover{color:var(--ink)}.secbar button.on{color:var(--ink);border-color:var(--line);background:var(--surface)}.secbar .sn{color:var(--faint);margin-right:6px;font-size:11px}
.grp{scroll-margin-top:64px;padding-top:30px}.grp+.grp{margin-top:34px;border-top:1px solid var(--line)}
.gh{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}.gh .gn{font-size:12px;color:var(--faint)}.gh .gt{font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--mute)}.gh .gq{font-size:13px;color:var(--faint)}
.grp > section:first-of-type{margin-top:22px}
.unus{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:22px;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--surface);margin-bottom:22px}
.unus .ut{font-size:12px;font-weight:600;color:var(--mute);margin-right:6px}.uchip{font:inherit;font-size:12.5px;color:var(--ink);background:var(--ambbg);border:0;border-radius:7px;padding:4px 9px;text-decoration:none;cursor:pointer}
.est{display:inline-block;font-size:11px;font-weight:500;color:var(--mute);border:1px solid var(--line);border-radius:5px;padding:0 5px;margin-left:6px;vertical-align:middle}
details.more{margin-top:42px}details.more > summary{cursor:pointer;font-size:13px;color:var(--mute);padding:8px 0;border-bottom:1px dashed var(--line)}details.more > summary:hover{color:var(--ink)}details.more[open] > section{margin-top:18px}
@media (max-width:760px){.secbar{margin-left:-2px}.grp{scroll-margin-top:56px}}
</style></head>""")
rep("V6 (28 Oct): the section 5f panels of make_intel_v6_v1.py. */", "V6 (28 Oct): the section 5f panels of make_intel_v6_v1.py; V7 (28 Oct): the 8-section layout of make_intel_v7_v1.py; V7.2: a daily report (past tense, close values at D 24:00 UTC). */")
open(sys.argv[3], 'w').write(s); print('ok', len(s))
