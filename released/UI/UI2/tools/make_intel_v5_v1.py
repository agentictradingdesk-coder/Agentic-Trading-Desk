#!/usr/bin/env python3
"""make_intel_v5_v1.py (UI, 28 Oct 2026): static/intel_v5.html = static/intel_v4.html (QUANT mockup_v5 template + UI loader + 14-day lines,
made by make_intel_v4_v1.py) + the V5 panels of v5_block.js (QUANT PROMPT_UI_INTEL_V5_PANELS be1e6914, interface 91dfe37a).
USE: python3 make_intel_v5_v1.py <intel_v4.html> <v5_block.js> <out intel_v5.html>"""
import sys
s = open(sys.argv[1]).read(); blk = open(sys.argv[2]).read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
rep("/* ---------- shared blocks ---------- */", blk + "\n/* ---------- shared blocks ---------- */")
rep("  // why + next\n", "  h+=v5Market();\n  // why + next\n")
rep("    newsList(r.news,'No news for '+c+' in the file for this day.')+'</div>'+", "    newsList(r.news,'No news for '+c+' in the file for this day.')+noticesList(c)+'</div>'+")
rep("  h+='<section><div class=\"two\"><div><div class=\"sh\"><div><h3>Why did '+esc(c)+' move?</h3>", "  h+=v5Coin(c);\n  h+='<section><div class=\"two\"><div><div class=\"sh\"><div><h3>Why did '+esc(c)+' move?</h3>")
rep("hookCharts();hookTable();hookTabs();", "hookCharts();hookTable();hookTabs();hookHeat();")
rep("</style></head>", """.big1{font-size:20px;font-weight:500;margin:4px 0 14px}.q2{font-size:12.5px;color:var(--mute);margin:14px 0 6px}
.ln{display:block;width:100%;height:90px}.lnlab{display:flex;justify-content:space-between;font-size:11px;color:var(--faint);margin-top:2px}
.ladder{display:flex;flex-direction:column;gap:5px;font-size:13px}.lhead{font-size:12px;margin:4px 0}.lmid{font-size:11px;color:var(--faint);border-top:1px dashed var(--faint);padding-top:2px;margin:4px 0}
.lrow{display:grid;grid-template-columns:44px minmax(0,1fr) 150px;gap:10px;align-items:center}.lbar{height:10px;background:var(--surface2);border-radius:3px;overflow:hidden}
.lbar i{display:block;height:10px;border-radius:3px}.lbar.up i{background:var(--up)}.lbar.down i{background:var(--down)}.lv{text-align:right;white-space:nowrap}
.heat{display:flex;flex-direction:column;gap:2px}.heat .hrow{display:grid;grid-template-columns:52px repeat(24,minmax(0,1fr));gap:2px;align-items:center;text-decoration:none;color:inherit}
.heat .hl{font-size:11.5px;font-weight:600}.heat .hc{display:block;height:14px;border-radius:2px;border:1px solid var(--line)}.heat.big .hc{height:12px}
.heat .hrow:hover .hl{color:var(--up)}.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border-top:1px solid var(--line)}
.grid3 .cell{padding:18px 18px 16px 0}.grid3 .cell+.cell{padding-left:18px;border-left:1px solid var(--line)}
.gauge{display:grid;grid-template-columns:100px minmax(0,1fr) auto;gap:10px;align-items:center;font-size:12.5px;margin-top:10px}
.gtrack{position:relative;height:6px;background:linear-gradient(90deg,var(--down),var(--surface2) 50%,var(--up));border-radius:3px}.gmid{position:absolute;left:50%;top:-3px;width:1px;height:12px;background:var(--faint)}
.gmk{position:absolute;top:-4px;width:3px;height:14px;margin-left:-1px;background:var(--ink);border-radius:1px}
.crowd{display:grid;grid-template-columns:140px minmax(0,1fr) 90px;gap:10px;align-items:center;font-size:13px;margin:6px 0}.cbar{height:10px;background:var(--down);border-radius:3px;overflow:hidden}.cbar i{display:block;height:10px;background:var(--up)}
.lists.two-col{grid-template-columns:repeat(2,minmax(0,1fr))}
@media (max-width:760px){.grid3{grid-template-columns:1fr}.grid3 .cell+.cell{padding-left:0;border-left:0;border-top:1px solid var(--line)}.lrow{grid-template-columns:40px minmax(0,1fr) 110px}
.heat .hrow{grid-template-columns:44px repeat(24,minmax(0,1fr));gap:1px}.gauge{grid-template-columns:80px minmax(0,1fr) auto}.crowd{grid-template-columns:110px minmax(0,1fr) 70px}}
</style></head>""")
rep("UI changes: this loader, the 14-day\n   lines on the tiles, the file + sha16 in the footer. */", "UI changes: this loader, the 14-day\n   lines on the tiles, the file + sha16 in the footer; V5 (28 Oct): the panels of make_intel_v5_v1.py. */")
open(sys.argv[3], 'w').write(s); print('ok', len(s))
