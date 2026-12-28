#!/usr/bin/env python3
"""make_intel_v7_v1.py (UI, 28 Oct 2026): static/intel_v7.html = static/intel_v6.html (made by make_intel_v6_v1.py), worded as a DAILY REPORT (V7.2: REPORT_WORDS), + the V7 layout of
tools/intel_v7_layout_v1.js (the owner's yes ~11:18Z to QUANT's UX_RESEARCH_TRADER_INFO_V1.md a159c0f7 section 4): 8 named sections in a fixed
order, a sticky section bar, an "Unusual today" strip from the file's flags, "est." badges, detail collapsed. Placement only.
Never hand-edit intel_v7.html: edit the layout file and run this again. Remake order: v4 -> v5 -> v6 -> v7.
USE: python3 make_intel_v8_v1.py <intel_v6.html> <intel_v7_layout_v1.js> <intel_v8_report_v1.js> <out intel_v8.html>
V8 (UI, 28 Oct 2026; QUANT brief PROMPT_UI_INTEL_V8_REPORT.md 2b5a312f, interface 5i): the V7.2 daily-report wording + the V7 helpers + the V8
report sections of tools/intel_v8_report_v1.js (arrange8 replaces arrange): the day in 5 lines, totals, treemap, return buckets, Hyperliquid by
account size, forced out, the last 14 days, unusual on D, a glossary fold; blind-test fixes (V8_WORDS: one whale word, no internal text)."""
import sys
s = open(sys.argv[1]).read(); blk = open(sys.argv[2]).read(); blk8 = open(sys.argv[3]).read()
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
# V8 (QUANT blind test 12:55:33Z): one whale word (top 100 = the 100 largest positions; whales = accounts over $1M), no internal text on the page
V8_WORDS = [("Crowd = all accounts; whales = the 100 largest positions.", "Crowd = all accounts; top 100 = the 100 largest positions in the coin.", 2),
  ("bar('Whales (top 100)',top)", "bar('Top 100 positions',top)", 1), ("Whales minus crowd (median coin)", "Top 100 minus crowd (median coin)", 1),
  ("['Whales most long','HL_WHALES_LONG',gap],['Whales most short','HL_WHALES_SHORT',gap]", "['Top 100 most long','HL_WHALES_LONG',gap],['Top 100 most short','HL_WHALES_SHORT',gap]", 1),
  ("return s.v!=null?'whales '+Math.round(s.v*100)+'% long'+", "return s.v!=null?'top 100 '+Math.round(s.v*100)+'% long'+", 1),
  ("'trust '+esc(x.trust||'No data'),", "", 1), ("[esc(x.source||'No source'),", "[esc(String(x.source||'No source').replace(/_proxy$/,'').replace(/^[a-z]/,function(m){return m.toUpperCase()})),", 1),
  ("' (QUANT\\'s list, not reviewed).'", "' (sector list, not reviewed).'", 1),
  ("'<div class=\"cell\"><div class=\"t\">Did our system see it?</div><div><span class=\"pill\">Our alarms: Unavailable</span></div><div><span class=\"pill\">Strategies: not graded yet</span></div></div>'+", "", 1),
  ("'<div class=\"row2\"><span>Day file '", "'<details class=\"more about8\"><summary>About this report (source file)</summary><div class=\"row2\"><span>Day file '", 1),
  ("'<span>The page computes nothing; the daily tool writes every number, list and sentence.</span></div>'+", "'<span>The page computes nothing; the daily tool writes every number, list and sentence.</span></div></details>'+", 1)]
for a, b, n in V8_WORDS:
    rep(a, b, n)
assert blk.count("(QUANT\\'s list, not reviewed)") == 1; blk = blk.replace("(QUANT\\'s list, not reviewed)", "(sector list, not reviewed)")  # V8: no internal names (Peers)
rep("/* ---------- shared blocks ---------- */", blk + "\n" + blk8 + "\n/* ---------- shared blocks ---------- */")
rep("CUR=c;CH={};page.innerHTML=note+(c?coin(c):market());syncTop();hookCharts();hookTable();hookTabs();hookHeat();",
    "CUR=c;CH={};page.innerHTML=note+(c?coin(c):market());syncTop();hookCharts();hookTable();hookTabs();hookHeat();arrange8(c);")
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
.hl8{margin:6px 0 0;padding-left:22px;font-size:17px;line-height:1.5}.hl8 li{margin:6px 0}
.tot8{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:0;border-top:1px solid var(--line)}.tot8>div{padding:14px 14px 12px 0;display:flex;flex-direction:column;gap:4px}
.tot8>div+div{padding-left:14px;border-left:1px solid var(--line)}.tot8 .t{font-size:12px;color:var(--mute)}.tot8 .v{font-size:18px;font-weight:500}
.tm8{position:relative;width:100%;aspect-ratio:1000/520;border-radius:6px;overflow:hidden;background:var(--surface2)}
.tm8 .tm{position:absolute;box-sizing:border-box;border:1px solid var(--bg);display:flex;flex-direction:column;align-items:center;justify-content:center;text-decoration:none;color:#fff;font-size:12px;line-height:1.2;overflow:hidden}
.tm8 .tm b{font-weight:600}.tm8 .tm b.sm{font-size:10px;font-weight:600}.tms{flex-direction:row;flex-wrap:wrap;gap:6px}.w14{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin-top:12px;font-size:12.5px}.w14 .t{color:var(--mute)}.w14 .chip14{background:var(--surface);border:1px solid var(--line);border-radius:7px;padding:3px 8px}abbr.tip8{text-decoration:underline dotted;text-underline-offset:3px;cursor:help}.co8n{margin:0 0 10px}.tm8 .tm:hover{outline:2px solid var(--ink);z-index:2}.tm8 .tmg{position:absolute;box-sizing:border-box;border:2px solid var(--bg);pointer-events:none}
.tm8 .tmg i{position:absolute;left:4px;top:2px;font-style:normal;font-size:10.5px;color:rgba(255,255,255,.85);text-shadow:0 1px 2px rgba(0,0,0,.6)}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;vertical-align:middle;margin-right:4px}
.bk8{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:8px;align-items:end}.bkc{font:inherit;background:none;border:1px solid transparent;border-radius:7px;padding:4px;cursor:pointer;display:flex;flex-direction:column;gap:6px;color:var(--ink)}
.bkc.on,.bkc:hover{border-color:var(--line);background:var(--surface)}.bkc .bb{height:110px;display:flex;align-items:flex-end;background:var(--surface2);border-radius:3px}.bkc .bb i{display:block;width:100%;border-radius:3px}
.bkc .bb i.up{background:var(--up)}.bkc .bb i.down{background:var(--down)}.bkc .bl{font-size:11px;color:var(--mute)}.bkc .bn{font-size:14px}
.co8 .cr{display:grid;grid-template-columns:160px minmax(0,1fr) 220px;gap:12px;align-items:center;font-size:13px;margin:8px 0}.co8 .cb{position:relative;height:12px;background:var(--surface2);border-radius:3px}
.co8 .cb .mid{position:absolute;left:50%;top:-3px;width:1px;height:18px;background:var(--faint)}.co8 .cb i{position:absolute;top:0;height:12px;border-radius:3px}.co8 .cb i.up{background:var(--up)}.co8 .cb i.down{background:var(--down)}
.g14{display:grid;gap:2px;align-items:center;font-size:11px}.g14 .dh{color:var(--faint);text-align:center}.g14 .dh.rep{color:var(--ink);font-weight:600}
.g14 .rl{font-weight:600;text-decoration:none;color:inherit;font-size:11.5px}.g14 .gc{display:block;height:14px;border-radius:2px}.g14 .gc.rep{outline:1.5px solid var(--ink);outline-offset:-1px}
.tabs{display:flex;gap:4px;margin-bottom:12px;flex-wrap:wrap}.tabs button{font:inherit;font-size:12.5px;color:var(--mute);background:none;border:1px solid var(--line);border-radius:7px;padding:4px 10px;cursor:pointer}.tabs button.on{color:var(--ink);background:var(--surface)}
.gl8 dl{display:grid;grid-template-columns:200px minmax(0,1fr);gap:6px 14px;font-size:13px;margin:12px 0}.gl8 dt{font-weight:600}.gl8 dd{margin:0;color:var(--mute)}
@media (max-width:760px){.bk8{grid-template-columns:repeat(4,minmax(0,1fr))}.co8 .cr{grid-template-columns:110px minmax(0,1fr);}.co8 .cr>span:last-child{grid-column:1/-1}.gl8 dl{grid-template-columns:1fr}.g14 .gc{height:10px}}
</style></head>""")
rep("V6 (28 Oct): the section 5f panels of make_intel_v6_v1.py. */", "V6 (28 Oct): the section 5f panels of make_intel_v6_v1.py; V7 (28 Oct): the 8-section layout of make_intel_v7_v1.py; V7.2: a daily report (past tense, close values at D 24:00 UTC); V8: the report sections of make_intel_v8_v1.py. */")
open(sys.argv[4], 'w').write(s); print('ok', len(s))
