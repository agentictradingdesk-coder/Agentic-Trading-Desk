#!/usr/bin/env python3
"""make_intel_v6_v1.py (UI, 28 Oct 2026): static/intel_v6.html = static/intel_v5.html (made by make_intel_v5_v1.py) + the V6 panels of
tools/intel_v6_panels_v1.js (interface INTEL_UI_DATA_INTERFACE_V1 section 5f, QUANT 10:48:30Z, job 20263178): where did it happen,
key levels, is this move big, who paid funding, worst minute, sectors, and Binance whales vs retail FILLED (the Coming chip is no longer called).
Never hand-edit intel_v6.html: edit the panels file and run this again.
USE: python3 make_intel_v6_v1.py <intel_v5.html> <intel_v6_panels_v1.js> <out intel_v6.html>"""
import sys
s = open(sys.argv[1]).read(); blk = open(sys.argv[2]).read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
rep("/* ---------- shared blocks ---------- */", blk + "\n/* ---------- shared blocks ---------- */")
rep("h+=v5Market();", "h+=v6Market();h+=v5Market();")
rep("h+=v5Coin(c);", "h+=v6Coin(c);h+=v5Coin(c);")
rep("hlPanelMarket()+comingChip()", "hlPanelMarket()+whaleMarket()")
rep("hlPanelCoin(c)+comingChip()", "hlPanelCoin(c)+whaleCoin(c)")
rep("</style></head>", """.sess{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;align-items:end}
.sess .sc{display:flex;flex-direction:column;gap:6px}.sess .sv{font-size:14px}.sess .sbox{height:70px;display:flex;align-items:flex-end;background:var(--surface2);border-radius:3px}
.sess .sbox i{display:block;width:100%;border-radius:3px}.sess .sbox i.up{background:var(--up)}.sess .sbox i.down{background:var(--down)}
.sess .sl{font-size:12.5px;font-weight:600}.sess .sl span{display:block;font-weight:400;color:var(--faint);font-size:11px}
.sect{display:flex;flex-direction:column;border-top:1px solid var(--line)}.sect .sr{display:grid;grid-template-columns:minmax(0,1.6fr) 60px 110px 60px 80px 80px;gap:10px;align-items:center;padding:8px 0;font-size:13px}
.sect .sh2{font-size:11.5px;color:var(--faint);border-bottom:1px solid var(--line)}.sect .sd{border-bottom:1px solid var(--line)}.sect summary{cursor:pointer;list-style:none}
.sect summary::-webkit-details-marker{display:none}.sect .sn{font-weight:600}.sect .sd[open] .sn{color:var(--up)}.sect .chips{padding:4px 0 12px}
@media (max-width:760px){.sess{gap:8px}.sect .sr{grid-template-columns:minmax(0,1.4fr) 34px 84px 40px;font-size:12.5px}.sect .sr>span:nth-child(5),.sect .sr>span:nth-child(6){display:none}}
</style></head>""")
rep("V5 (28 Oct): the panels of make_intel_v5_v1.py. */", "V5 (28 Oct): the panels of make_intel_v5_v1.py; V6 (28 Oct): the section 5f panels of make_intel_v6_v1.py. */")
open(sys.argv[3], 'w').write(s); print('ok', len(s))
