/* static/project.js -- THE PROJECT TAB (UI2 V2.76, Scribe, 8 Dec 2026; V2.77 the book's sections; V2.78 the team photo (static/teamphoto.js, U2P); V2.79 9 Dec 2026: a designed page, a hero
   with the goal and three pillars, a sticky row of section pills, the photo in a framed card, member cards with their colour, and the book's
   sections as numbered cards; V2.91 9 Dec 2026: this V2.88 look is back, the V2.89 plain look undone). Draws /api/project/ as stored; printing only, no value computed here. PAPER F258. */
(function () {
  var ACC = { maestro: '#e0a63c', sleuth: '#7fb3ff', baker: '#f2c27a', tidy: '#6fd3a8', scribe: '#c59bff', archie: '#ff9f80', labowner: '#5fd0e0' };
  var PILLARS = [['◉', 'The market, every minute', 'Prices, books, open interest, funding, liquidations and news for 80+ coins, read and stored as they happen.'],
                 ['☷', 'A crew of agents', 'Seven members each own a part of the lab every day; every ability has a keeper that checks it on a clock.'],
                 ['◆', 'You make the calls', 'Goals, money and the live switch stay yours. The crew builds the data, the tools and the research.']];
  var CSS = '.pj{max-width:1180px;margin:0 auto} .pj *{box-sizing:border-box}'
    + '.pj .hero{position:relative;overflow:hidden;border-radius:20px;padding:44px 44px 36px;background:radial-gradient(120% 140% at 0% 0%,#22345a 0%,#141c2e 45%,#0f141f 100%);border:1px solid rgba(255,255,255,.07)}'
    + '.pj .hero:after{content:"";position:absolute;right:-80px;top:-80px;width:320px;height:320px;border-radius:50%;background:radial-gradient(circle,rgba(79,176,255,.25),transparent 70%)}'
    + '.pj .eyebrow{font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;color:#7fb3ff;font-weight:600}'
    + '.pj .goal{font-size:34px;line-height:1.18;font-weight:650;letter-spacing:-.8px;margin:12px 0 10px;max-width:820px;position:relative;z-index:1}'
    + '.pj .from{font-size:11.5px;color:var(--muted)} .pj .pillars{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-top:28px;position:relative;z-index:1}'
    + '.pj .pil{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);border-radius:14px;padding:16px 18px;backdrop-filter:blur(4px)}'
    + '.pj .pil i{font-style:normal;display:inline-flex;width:32px;height:32px;border-radius:10px;align-items:center;justify-content:center;background:rgba(79,176,255,.15);color:#7fb3ff;font-size:16px}'
    + '.pj .pil b{display:block;margin:10px 0 4px;font-size:15px} .pj .pil span{font-size:13px;color:var(--ink2);line-height:1.5}'
    + '.pj .nav{position:sticky;top:52px;z-index:4;display:flex;gap:6px;flex-wrap:wrap;padding:10px 0;margin:14px 0 0;background:linear-gradient(var(--page) 75%,transparent)}'
    + '.pj .nav button{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:6px 14px;color:var(--ink2);font:inherit;font-size:12.5px;font-weight:500;cursor:pointer;transition:all .15s}'
    + '.pj .nav button:hover{color:var(--ink);border-color:rgba(127,179,255,.5);background:rgba(127,179,255,.08)}'
    + '.pj .block{margin-top:44px;scroll-margin-top:110px} .pj .bh{display:flex;align-items:baseline;gap:14px;margin-bottom:6px} .pj .bh .num{font:600 13px var(--mono);color:#7fb3ff}'
    + '.pj .bh h2{font-size:24px;letter-spacing:-.4px;margin:0} .pj .lesson{font-size:16px;line-height:1.5;color:var(--ink2);max-width:860px;margin:4px 0 16px}'
    + '.pj .photo{border-radius:18px;overflow:hidden;border:1px solid var(--line);box-shadow:0 20px 50px rgba(0,0,0,.35);max-width:720px;margin:0 auto}'   // V2.96
    + '.pj .points{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin:16px 0 0}'
    + '.pj .pt{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px 12px 38px;position:relative;font-size:13px;line-height:1.5;color:var(--ink2)}'
    + '.pj .pt:before{content:"✓";position:absolute;left:14px;top:12px;color:#6fd3a8;font-weight:700}'
    + '.pj .crew{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;margin-top:18px}'
    + '.pj .mem{background:linear-gradient(170deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:14px;padding:14px 16px;border-top:3px solid var(--acc)}'
    + '.pj .mem .meta{margin-top:10px;font-size:11.5px;color:var(--muted)}'
    + '.pj .mh{display:flex;align-items:center;gap:10px} .pj .av{width:32px;height:32px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:17px;color:#0e1116;background:var(--acc)}'
    + '.pj .mh b{font-size:15px} .pj .with{margin-left:auto;white-space:nowrap;font-size:10.5px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--acc);border:1px solid var(--acc);border-radius:999px;padding:2px 8px}'
    + '.pj .role{margin:10px 0 0;font-size:13px;line-height:1.45;color:var(--ink2)} .pj .mem h4{margin:14px 0 6px;font-size:10.5px;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:600}'
    + '.pj .chips{display:flex;flex-wrap:wrap;gap:5px} .pj .chip{font-size:11.5px;padding:3px 9px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid var(--line);color:var(--ink2)}'
    + '.pj .mem ul{margin:0;padding-left:16px;font-size:12.5px;line-height:1.55;color:var(--ink2)} .pj details summary{cursor:pointer;font-size:12px;color:var(--muted);margin-top:6px}'
    // V2.98:
    // chapter buttons in the page's own segment style; one chapter and one flowchart at a time, drawn as a spine with its branches
    + '.pj .chsel{margin:18px 0 0} .pj .seg button[disabled]{opacity:.45;cursor:default} .pj .seg button .cn{font-family:var(--mono);color:#7fb3ff;margin-right:6px} .pj .seg button .soon{font-size:10px;margin-left:6px;color:#606a78}'
    + '.pj .chap{margin-top:18px;scroll-margin-top:110px}'
    + '.pj .chero{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:18px;padding:26px 28px;background:radial-gradient(700px 240px at 0% 0%,rgba(127,179,255,.13),transparent 60%),radial-gradient(600px 240px at 100% 100%,rgba(240,193,92,.08),transparent 60%),linear-gradient(170deg,var(--card2),var(--card))}'
    + '.pj .chero .ey{font:600 11px var(--mono);letter-spacing:.14em;text-transform:uppercase;color:#7fb3ff} .pj .chero h3{margin:6px 0 18px;font-size:30px;letter-spacing:-.6px;text-transform:none;color:var(--ink);font-weight:750}'
    + '.pj .ra{display:grid;grid-template-columns:1fr 1fr;gap:14px} .pj .ra div{border-radius:12px;padding:14px 16px;font-size:14px;line-height:1.55;color:var(--ink)} .pj .ra b{display:block;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;margin-bottom:6px}'
    + '.pj .ra .r{background:rgba(255,122,122,.06);border:1px solid rgba(255,122,122,.25)} .pj .ra .r b{color:#ff8a8a} .pj .ra .a{background:rgba(98,201,138,.06);border:1px solid rgba(98,201,138,.28)} .pj .ra .a b{color:#62c98a}'
    + '.pj .facts{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:14px} .pj .facts div{border:1px solid var(--line);border-radius:12px;padding:12px 16px;background:rgba(255,255,255,.02)} .pj .facts i{display:block;font-style:normal;font-size:26px;font-weight:750;color:#f0c15c;letter-spacing:-.5px} .pj .facts span{font-size:12.5px;color:var(--muted)}'
    + '.pj .fsel{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:26px 0 6px} .pj .fsel .lab{font-size:12px;color:var(--muted);letter-spacing:.06em;text-transform:uppercase}'
    + '.pj .fbox{border:1px solid var(--line);border-radius:18px;padding:24px 26px;background:linear-gradient(170deg,var(--card2),var(--card));margin-top:10px}'
    + '.pj .fbox h4{margin:0;font-size:19px;color:var(--ink);text-transform:none;letter-spacing:-.2px;font-weight:700} .pj .fbox .fs{font-size:13.5px;color:var(--muted);margin:4px 0 22px}'
    // V2.99: steps run left
    // to right in one row (two rows past 6 steps), the outcomes hang under their step
    + '.pj .fc{display:flex;flex-direction:column;gap:18px}'
    + '.pj .frow{display:flex;align-items:flex-start} .pj .frow .tn{flex:none;width:22px;margin-top:22px;color:rgba(255,255,255,.35);font-size:16px;text-align:center}'
    + '.pj .fcol{flex:1 1 0;min-width:0;display:flex;flex-direction:column}'
    + '.pj .nd{display:flex;flex-direction:column;gap:6px;border:1px solid var(--line);border-top:3px solid var(--c);border-radius:12px;padding:12px 12px 13px;background:rgba(255,255,255,.025);min-height:118px}'
    + '.pj .nd .hd{display:flex;align-items:center;gap:8px} .pj .nd .k{flex:none;width:22px;height:22px;border-radius:7px;display:grid;place-items:center;font:700 11px var(--mono);color:#0e1116;background:var(--c)}'
    + '.pj .nd .who{font-size:10px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--c);line-height:1.25} .pj .nd .wt{font-size:12.5px;line-height:1.45;color:var(--ink)}'
    + '.pj .nd.keeper{background:rgba(240,193,92,.07);border-color:rgba(240,193,92,.45);box-shadow:0 0 26px rgba(240,193,92,.10)} .pj .nd.keeper .k{border-radius:3px;transform:rotate(45deg)} .pj .nd.keeper .k em{transform:rotate(-45deg);font-style:normal}'
    + '.pj .nd.done{background:rgba(98,201,138,.07);border-color:rgba(98,201,138,.4)}'
    + '.pj .ar{flex:none;width:26px;align-self:flex-start;margin-top:52px;height:2px;background:rgba(255,255,255,.2);position:relative;margin-left:2px;margin-right:2px} .pj .ar:after{content:"";position:absolute;right:-2px;top:-5px;border:6px solid transparent;border-left:7px solid rgba(255,255,255,.35)}'
    + '.pj .br{display:flex;flex-direction:column;align-items:stretch;margin-top:0} .pj .br .ln{align-self:center;width:0;height:14px;border-left:2px dashed rgba(255,255,255,.2)}'
    + '.pj .br .bx{display:flex;flex-direction:column;gap:5px} .pj .br .bx span{font-size:11.5px;line-height:1.35;padding:6px 8px;border-radius:8px;border:1px solid var(--line);color:var(--ink2)} .pj .br .bx b{display:block;font-weight:700;margin-bottom:1px}'
    + '.pj .br .ok{border-color:rgba(98,201,138,.4);background:rgba(98,201,138,.07)} .pj .br .ok b{color:#62c98a} .pj .br .warn{border-color:rgba(240,193,92,.4);background:rgba(240,193,92,.06)} .pj .br .warn b{color:#f0c15c} .pj .br .bad{border-color:rgba(255,122,122,.4);background:rgba(255,122,122,.06)} .pj .br .bad b{color:#ff8a8a}'
    + '@media(max-width:1000px){.pj .frow{flex-direction:column} .pj .frow .tn{display:none} .pj .fcol{width:100%} .pj .ar{width:2px;height:18px;margin:4px 0 4px 20px} .pj .ar:after{right:-5px;top:auto;bottom:-6px;border:6px solid transparent;border-top:7px solid rgba(255,255,255,.35)} .pj .nd{min-height:0}}'
    + '.pj .board{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:22px} .pj .bcol{border:1px solid var(--line);border-top:3px solid var(--c);border-radius:14px;padding:16px 18px;background:linear-gradient(170deg,var(--card2),var(--card))}'
    + '.pj .bcol>b{display:block;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--c);margin-bottom:8px} .pj .bcol ul{margin:0;padding-left:16px;font-size:13.5px;line-height:1.55;color:var(--ink)} .pj .bcol li{margin:6px 0}'
    + '.pj .bcol.ok{--c:#62c98a} .pj .bcol.warn{--c:#f0c15c} .pj .bcol.bad{--c:#ff8a8a} @media(max-width:1000px){.pj .board{grid-template-columns:1fr}}'
    + '.pj .mwrap{display:grid;grid-template-columns:300px minmax(0,1fr);gap:18px;margin-top:14px;align-items:stretch} .pj .mpic{border-radius:18px;overflow:hidden;border:1px solid var(--line);border-top:3px solid var(--acc);background:#0e1424;align-self:start;position:sticky;top:70px}'
    + '.pj .mwrap .mcard{margin-top:0} @media(max-width:900px){.pj .mwrap{grid-template-columns:1fr} .pj .mpic{max-width:300px;position:static}}'
    + '.pj .mcard{margin-top:14px;border:1px solid var(--line);border-top:3px solid var(--acc);border-radius:18px;padding:22px 24px;background:radial-gradient(600px 200px at 0% 0%,color-mix(in srgb,var(--acc) 14%,transparent),transparent 60%),linear-gradient(170deg,var(--card2),var(--card))}'
    + '.pj .mcard .mh{display:flex;align-items:center;gap:14px} .pj .mcard .av{width:46px;height:46px;border-radius:13px;font-size:20px} .pj .mcard .mh b{font-size:22px;letter-spacing:-.3px} .pj .mcard .role{margin:3px 0 0;font-size:14px;color:var(--ink2)}'
    + '.pj .mcols{display:grid;grid-template-columns:1.4fr 1fr;gap:22px;margin-top:20px} .pj .msec h4{margin:0 0 10px;font-size:10.5px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);font-weight:650}'
    + '.pj .arow{border:1px solid var(--line);border-left:3px solid var(--acc);border-radius:10px;padding:9px 12px;margin-bottom:8px;background:rgba(255,255,255,.02)} .pj .arow b{display:block;font-size:13.5px;color:var(--ink);font-weight:650} .pj .arow span{display:block;font-size:12.5px;color:var(--ink2);line-height:1.45;margin-top:2px}'
    + '.pj .msec ul{margin:0;padding-left:16px;font-size:13px;line-height:1.6;color:var(--ink)} .pj .msec .none{font-size:12.5px;color:var(--muted)}'
    + '.pj .calls{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:16px;border-top:1px solid var(--line);padding-top:14px} .pj .calls .lab{font-size:10.5px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);margin-right:4px} .pj .calls .chip{font-size:12px;padding:4px 10px;border-radius:999px;border:1px solid var(--line);color:var(--ink2)}'
    + '@media(max-width:900px){.pj .mcols{grid-template-columns:1fr}}'
    + '.pj .excard{margin-top:22px;border:1px solid rgba(127,179,255,.35);border-radius:18px;padding:22px 24px;background:radial-gradient(600px 200px at 100% 0%,rgba(127,179,255,.12),transparent 60%),linear-gradient(170deg,var(--card2),var(--card))}'
    + '.pj .excard .lab{font-size:10.5px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted)} .pj .excard .xh{display:flex;align-items:center;gap:12px;margin:8px 0 16px;flex-wrap:wrap} .pj .excard .code{font:600 13px var(--mono);color:#7fb3ff;border:1px solid rgba(127,179,255,.4);border-radius:8px;padding:3px 8px}'
    + '.pj .excard .xh b{font-size:20px;color:var(--ink);letter-spacing:-.2px} .pj .excard .st{font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#62c98a;border:1px solid rgba(98,201,138,.45);border-radius:999px;padding:3px 10px}'
    + '.pj .xt{display:grid;grid-template-columns:150px 1fr;border-top:1px solid var(--line)} .pj .xk,.pj .xv{padding:10px 0;border-bottom:1px solid var(--line);font-size:13.5px;line-height:1.5} .pj .xk{color:var(--muted);font-weight:600} .pj .xv{color:var(--ink)} .pj .xk.nv{color:#ff8a8a}'
    + '.pj .xw{margin-top:12px;font-size:12.5px;color:var(--muted)} @media(max-width:700px){.pj .xt{grid-template-columns:1fr} .pj .xk{border-bottom:0;padding-bottom:0}}'
    + '.pj .stuck{margin-top:22px;display:flex;gap:14px;align-items:flex-start;border:1px solid rgba(255,122,122,.3);background:rgba(255,122,122,.05);border-radius:12px;padding:14px 16px;font-size:13.5px;line-height:1.55;color:var(--ink)} .pj .stuck b{flex:none;color:#ff8a8a}'
    + '.pj .legend{display:flex;flex-wrap:wrap;gap:16px;margin-top:18px;font-size:12px;color:var(--muted)} .pj .legend span:before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;background:var(--c);vertical-align:-1px}'
    + '@media(max-width:900px){.pj .fc{grid-template-columns:1fr} .pj .br{grid-column:1;margin:8px 0 0 20px} .pj .ra,.pj .facts{grid-template-columns:1fr}}'
    + '.pj details.old{margin-top:26px} .pj details.old summary{font-size:13px;color:var(--muted)}'
    + '.pj .guide{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:16px;margin-top:18px}'
    + '.pj .gc{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px 22px 18px;scroll-margin-top:110px;transition:border-color .15s} .pj .gc:hover{border-color:rgba(127,179,255,.35)}'
    + '.pj .gc .n{font:600 12px var(--mono);color:#7fb3ff} .pj .gc h3{font-size:18px;margin:4px 0 8px;text-transform:none;letter-spacing:-.2px;color:var(--ink);font-weight:650}'
    + '.pj .gc blockquote{margin:0 0 12px;padding:8px 12px;border-left:3px solid #7fb3ff;background:rgba(127,179,255,.06);border-radius:0 8px 8px 0;font-size:13.5px;line-height:1.5;color:var(--ink)}'
    + '.pj .gc ul{margin:0;padding-left:0;list-style:none} .pj .gc li{position:relative;padding-left:18px;margin:7px 0;font-size:13px;line-height:1.5;color:var(--ink2)}'
    + '.pj .gc li:before{content:"";position:absolute;left:3px;top:8px;width:6px;height:6px;border-radius:50%;background:#6fd3a8}'
    + '.pj .book{display:inline-block;margin-top:10px;font-size:11px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:3px 10px}'
    + '.pj .src{font-size:11px;color:var(--muted);margin-top:30px}'
    + '.pj .h1{font-size:44px;line-height:1.08;font-weight:700;letter-spacing:-1.4px;margin:14px 0 14px;max-width:860px;position:relative;z-index:1}'
    + '.pj .h1 em{font-style:normal;background:linear-gradient(90deg,#7fb3ff,#6fd3a8);-webkit-background-clip:text;background-clip:text;color:transparent}'
    + '.pj .lead{font-size:17px;line-height:1.6;color:var(--ink2);max-width:760px;position:relative;z-index:1;margin:0}'
    + '.pj .split{display:grid;grid-template-columns:1.25fr 1fr;gap:16px;margin-top:30px;position:relative;z-index:1}'
    + '.pj .side{border-radius:16px;padding:20px 22px;border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.035)}'
    + '.pj .side.hu{background:linear-gradient(160deg,rgba(255,196,107,.10),rgba(255,196,107,.02));border-color:rgba(255,196,107,.25)}'
    + '.pj .sh{display:flex;align-items:center;gap:12px;margin-bottom:14px} .pj .big{font:700 40px/1 var(--mono);letter-spacing:-1px}'
    + '.pj .side.ag .big{color:#6fd3a8} .pj .side.hu .big{color:#ffc46b} .pj .sh small{display:block;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);font-weight:600}'
    + '.pj .sh b{font-size:16px} .pj .bar{height:6px;border-radius:99px;background:rgba(255,255,255,.07);overflow:hidden;margin:-4px 0 14px}'
    + '.pj .bar i{display:block;height:100%;width:100%;background:linear-gradient(90deg,#6fd3a8,#7fb3ff);animation:pjgrow 1.6s ease-out}'
    + '@keyframes pjgrow{from{width:0}to{width:100%}}'
    + '.pj .does{display:grid;grid-template-columns:1fr 1fr;gap:7px} .pj .does span{font-size:13px;line-height:1.4;color:var(--ink);padding:8px 10px 8px 30px;border-radius:10px;background:rgba(111,211,168,.06);border:1px solid rgba(111,211,168,.14);position:relative}'
    + '.pj .does span:before{content:"";position:absolute;left:11px;top:13px;width:8px;height:8px;border-radius:50%;background:#6fd3a8;box-shadow:0 0 8px #6fd3a8}'
    + '.pj .dec{display:flex;gap:12px;align-items:flex-start;padding:12px 14px;border-radius:12px;background:rgba(255,196,107,.07);border:1px solid rgba(255,196,107,.18);margin-bottom:8px}'
    + '.pj .dec i{font-style:normal;flex:none;width:30px;height:30px;border-radius:9px;display:flex;align-items:center;justify-content:center;background:rgba(255,196,107,.18);color:#ffc46b;font-weight:700}'
    + '.pj .dec b{display:block;font-size:14.5px} .pj .dec span{font-size:13px;color:var(--ink2);line-height:1.45} .pj .rest{font-size:12.5px;color:var(--ink2);line-height:1.5;margin:10px 2px 0}'
    + '.pj .how{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin-top:18px}'
    + '.pj .hw{background:linear-gradient(170deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:16px;padding:20px;position:relative;overflow:hidden;transition:transform .15s,border-color .15s}'
    + '.pj .hw:hover{transform:translateY(-2px);border-color:rgba(127,179,255,.35)} .pj .hw i{font-style:normal;display:inline-flex;width:36px;height:36px;border-radius:11px;align-items:center;justify-content:center;background:rgba(127,179,255,.14);color:#7fb3ff;font-size:17px}'
    + '.pj .hw b{display:block;margin:12px 0 6px;font-size:16px;letter-spacing:-.2px} .pj .hw span{font-size:13px;line-height:1.55;color:var(--ink2)}'
    + '.pj .hw .k{position:absolute;right:16px;top:12px;font:700 34px var(--mono);color:rgba(255,255,255,.05)}'
    + '.pj .goalband{margin-top:44px;border-radius:20px;padding:30px 34px;background:linear-gradient(120deg,rgba(111,211,168,.14),rgba(127,179,255,.10) 55%,rgba(255,196,107,.08));border:1px solid rgba(255,255,255,.08)}'
    + '.pj .goalband .eyebrow{color:#6fd3a8} .pj .goalband .g{font-size:26px;font-weight:650;letter-spacing:-.5px;margin:8px 0 14px}'
    + '.pj .needs{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px} .pj .needs span{font-size:13px;padding:7px 14px;border-radius:999px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12)}'
    + '.pj .needs span:before{content:"✓ ";color:#6fd3a8;font-weight:700}'
    + '.pj .tabs{position:sticky;top:0;z-index:6;background:#0b0d10;padding:8px 0;margin:14px 0 0}'
    + '.pj .seg{display:inline-flex;flex-wrap:wrap;background:#171b21;border-radius:9px;padding:3px}'
    + '.pj .seg button{background:none;border:0;color:#8b929c;font:500 12.5px inherit;font-family:inherit;padding:6px 13px;border-radius:7px;cursor:pointer}'
    + '.pj .seg button:hover{color:#e7e9ec} .pj .seg button.on{background:#12151a;color:#e7e9ec;box-shadow:0 1px 2px rgba(0,0,0,.25)}'
    + '.pj #pj-top,.pj .goalband{scroll-margin-top:60px} .pj .block{scroll-margin-top:60px}'
    + '@media(max-width:700px){.pj .hero{padding:28px 22px} .pj .goal{font-size:26px} .pj .guide{grid-template-columns:1fr} .pj .h1{font-size:32px} .pj .split{grid-template-columns:1fr} .pj .does{grid-template-columns:1fr}}';
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function photo(w, ms) {                                               // the team photo (static/teamphoto.js, U2P)
    var box = el('div', 'photo'); w.append(box);
    function go() { try { window.U2P.draw(box, ms); } catch (e) { } }
    if (window.U2P) go();
    else { var sc = document.getElementById('u2-teamphoto'); if (!sc) { sc = document.createElement('script'); sc.id = 'u2-teamphoto'; sc.src = '/static/teamphoto.js'; document.body.append(sc); } sc.addEventListener('load', go); }
  }
  function head(box, num, title, lesson) {
    var h = el('div', 'bh'); h.append(el('span', 'num', num), el('h2', null, title)); box.append(h);
    if (lesson) box.append(el('p', 'lesson', lesson));
  }
  function member(mm) {
    var c = el('div', 'mem'); c.style.setProperty('--acc', ACC[mm.key] || '#7fb3ff'); c.title = 'from ' + (mm.file || '');
    var h = el('div', 'mh'); h.append(el('div', 'av', (mm.name || '?').charAt(0)), el('b', null, mm.name)); /* V2.106 */
    c.append(h, el('div', 'role', mm.role || mm.seat || ''));
    // V2.96:
    // the role in one line and one count line; the lists of jobs and abilities are no longer drawn
    var nt = (mm.tasks || []).filter(function (t) { return !/^none\b/i.test(t); }).length, na = (mm.abilities || []).length;
    c.append(el('div', 'meta', nt + (nt === 1 ? ' daily job' : ' daily jobs') + ' · ' + na + (na === 1 ? ' ability' : ' abilities')));
    return c;
  }
  function memberCard(mm) {   // V2.102 one member's full card
    var wrap = el('div', 'mwrap'), pic = el('div', 'mpic'); wrap.style.setProperty('--acc', ACC[mm.key] || '#7fb3ff');   // V2.104 portrait left, card right
    function go() { try { window.U2P.portrait(pic, mm); } catch (e) { } }
    if (window.U2P && window.U2P.portrait) go(); else { var sc = document.getElementById('u2-teamphoto'); if (!sc) { sc = document.createElement('script'); sc.id = 'u2-teamphoto'; sc.src = '/static/teamphoto.js'; document.body.append(sc); } sc.addEventListener('load', go); }
    var c = el('div', 'mcard'); c.style.setProperty('--acc', ACC[mm.key] || '#7fb3ff'); wrap.append(pic, c);
    var h = el('div', 'mh'); h.append(el('div', 'av', (mm.name || '?').charAt(0))); var nm = el('div'); nm.append(el('b', null, mm.name), el('div', 'role', mm.role || '')); h.append(nm); /* V2.106 */ c.append(h)
    var cols = el('div', 'mcols');
    function sec(title, items, rows) { var d = el('div', 'msec'); d.append(el('h4', null, title + ' · ' + items.length)); if (!items.length) { d.append(el('div', 'none', 'none')); return d; }
      if (rows) { items.forEach(function (t) { var r = el('div', 'arow'), k = String(t).indexOf(':'); if (k > 0) { r.append(el('b', null, String(t).slice(0, k)), el('span', null, String(t).slice(k + 1).trim())); } else r.append(el('b', null, t)); d.append(r); }); }
      else { var ul = el('ul'); items.forEach(function (t) { ul.append(el('li', null, t)); }); d.append(ul); } return d; }
    var jobs = (mm.tasks || []).filter(function (t) { return !/^none\b/i.test(t); });
    var abil = (mm.abilities || []).filter(function (t) { return !/^What each one means/i.test(t) && !/(^|\s)(~\/|\/Users\/)/.test(t); });   // a pointer to a file is not an ability
    cols.append(sec('Abilities', abil, true), sec('Daily jobs', jobs, false));
    c.append(cols);
    if ((mm.calls || []).length) { var cl = el('div', 'calls'); cl.append(el('span', 'lab', 'Calls on')); mm.calls.forEach(function (t) { cl.append(el('span', 'chip', t)); }); c.append(cl); }
    return wrap;
  }
  function page(p, m) {
    if (!document.getElementById('pj-css')) { var s = el('style'); s.id = 'pj-css'; s.textContent = CSS; document.head.append(s); }
    m.textContent = ''; var w = el('div', 'pj'); m.append(w);
    // V2.87
    var TABS = [['top', 'The project'], ['alone', 'How it runs'], ['goal', 'The goal'], ['how', 'How the lab works'], ['crew', 'Meet the crew']];   // V2.102 the crew last
    var tb = el('div', 'tabs'), sg = el('div', 'seg'); tb.append(sg);   // V2.88
    TABS.forEach(function (t, i) { var b = el('button', i ? null : 'on', t[1]); b.addEventListener('click', function () { var e = document.getElementById('pj-' + t[0]); if (e) e.scrollIntoView({ behavior: 'smooth', block: 'start' }); }); sg.append(b); });
    function spy() { var on = 0; TABS.forEach(function (t, i) { var e = document.getElementById('pj-' + t[0]); if (e && e.getBoundingClientRect().top < 120) on = i; });
      Array.prototype.forEach.call(sg.children, function (b, i) { b.className = i === on ? 'on' : ''; }); }
    if (window.PJSPY) window.removeEventListener('scroll', window.PJSPY, true); window.PJSPY = spy; window.addEventListener('scroll', spy, true);
    var A = p.about || {}, GD = p.guide || [], team = GD.filter(function (g) { return g.key === 'team'; })[0], rest = GD.filter(function (g) { return g.key !== 'team'; });
    // V2.86
    var hero = el('div', 'hero'); hero.id = 'pj-top'; var ti = el('div', 'h1'), tt = String(A.title || ''), at = tt.indexOf('AI agents');
    if (at >= 0) { ti.append(tt.slice(0, at)); ti.append(el('em', null, 'AI agents')); ti.append(tt.slice(at + 9)); } else ti.textContent = tt;
    hero.append(el('div', 'eyebrow', 'The Project'), ti, el('p', 'lead', A.lead || ''));
    var sp = el('div', 'split');
    var ag = el('div', 'side ag'), agh = el('div', 'sh'), agt = el('div'); agt.append(el('small', null, 'The agents'), el('b', null, 'do all the work'));
    agh.append(el('div', 'big', '100%'), agt); var bar = el('div', 'bar'); bar.append(el('i'));
    var dz = el('div', 'does'); (A.agents || []).forEach(function (t) { dz.append(el('span', null, t)); }); ag.append(agh, bar, dz);
    var hu = el('div', 'side hu'), huh = el('div', 'sh'), hut = el('div'); hut.append(el('small', null, 'The human'), el('b', null, 'decides only two things'));
    huh.append(el('div', 'big', String((A.human || []).length)), hut); hu.append(huh);
    (A.human || []).forEach(function (h, i) { var d = el('div', 'dec'), tx = el('div'); tx.append(el('b', null, h[0]), el('span', null, h[1])); d.append(el('i', null, String(i + 1)), tx); hu.append(d); });
    hu.append(el('p', 'rest', A.human_rest || '')); sp.append(ag, hu); hero.append(sp);
    w.append(hero, tb);
    var hb = el('div', 'block'); hb.id = 'pj-alone'; w.append(hb);
    head(hb, '01', 'How it runs with no one watching', 'Four things let the agents work day and night without a human in the loop.');
    var hg = el('div', 'how'), IC = ['☷', '◎', '⧉', '↻'];
    (A.how || []).forEach(function (h, i) { var c = el('div', 'hw'); c.append(el('span', 'k', String(i + 1).padStart(2, '0')), el('i', null, IC[i % IC.length]), el('b', null, h[0]), el('span', null, h[1])); hg.append(c); });
    hb.append(hg);
    var gb = el('div', 'goalband'); gb.id = 'pj-goal'; var nd = el('div', 'needs'); (A.goal_needs || []).forEach(function (t) { nd.append(el('span', null, t)); });
    gb.append(el('div', 'eyebrow', 'The goal'), el('div', 'g', A.goal || ''), nd, el('div', 'from', 'from ' + (A.goal_from || ''))); w.append(gb);
    var hw = el('div', 'block'); hw.id = 'pj-how'; w.append(hw);
    head(hw, '02', 'How the lab works', 'What you would want to know before trusting the lab, one chapter at a time, each shown as it runs today.');
    var CH = p.chapters || [], COL = { member: '#7fb3ff', labowner: '#5fd0d8', keeper: '#f0c15c', ability: '#b48cff', program: '#9aa4b2', clock: '#9aa4b2', you: '#ff9ad5', done: '#62c98a' };
    var csel = el('div', 'chsel'), cseg = el('div', 'seg'), cbody = el('div'); csel.append(cseg); hw.append(csel, cbody);
    function seg(box, items, pick) { var bs = []; items.forEach(function (it, k) { var b = el('button'); b.type = 'button'; it.label(b); if (it.off) b.disabled = true;
      b.addEventListener('click', function () { if (it.off) return; bs.forEach(function (x) { x.classList.remove('on'); }); b.classList.add('on'); pick(k); }); bs.push(b); box.append(b); }); return bs; }
    function flow(f) {
      var bx = el('div', 'fbox'); bx.append(el('h4', null, f.title), el('div', 'fs', f.sub || '')); var fc = el('div', 'fc');
      var ST = f.steps || [], per = ST.length <= 6 ? ST.length : Math.ceil(ST.length / 2), row = null;
      ST.forEach(function (st, k) {
        if (k % per === 0) { row = el('div', 'frow'); if (k) row.append(el('span', 'tn', '↪')); fc.append(row); } else row.append(el('span', 'ar'));
        var col = el('div', 'fcol'), nd = el('div', 'nd ' + st[0]); col.style.setProperty('--c', COL[st[0]] || '#9aa4b2');
        var hd = el('div', 'hd'), kk = el('span', 'k'); kk.append(el('em', null, String(k + 1))); hd.append(kk, el('span', 'who', st[1])); nd.append(hd, el('div', 'wt', st[2])); col.append(nd);
        if (st[3]) { var br = el('div', 'br'), bb = el('div', 'bx'); st[3].forEach(function (g) { var sp = el('span', g[0]); sp.append(el('b', null, g[1]), document.createTextNode('→ ' + g[2])); bb.append(sp); }); br.append(el('span', 'ln'), bb); col.append(br); }
        row.append(col);
      });
      for (var pad = ST.length % per ? per - ST.length % per : 0; pad > 0; pad--) { var sp0 = el('span', 'ar'); sp0.style.visibility = 'hidden'; var pc = el('div', 'fcol'); pc.style.visibility = 'hidden'; row.append(sp0, pc); }   // the last row keeps the same step width
      bx.append(fc);
      if (f.side) { var sd = el('div', 'stuck'); sd.append(el('b', null, f.side[0]), el('span', null, f.side[1])); bx.append(sd); }
      var lg = el('div', 'legend'); var used = {}; (f.steps || []).forEach(function (st) { used[st[0]] = 1; });   // V2.101: only the kinds this chart uses
      [['member', 'a member'], ['labowner', 'the lab owner'], ['keeper', 'the keeper: a program, no AI'], ['ability', 'an ability'], ['program', 'a program'], ['you', 'you'], ['done', 'the end']].filter(function (x) { return used[x[0]]; }).forEach(function (x) { var sp = el('span', null, x[1]); sp.style.setProperty('--c', COL[x[0]]); lg.append(sp); });
      bx.append(lg); return bx;
    }
    function chapter(c) {
      cbody.textContent = ''; var ch = el('div', 'chap'); ch.id = 'pj-ch-' + c.key;
      var hr = el('div', 'chero'); hr.append(el('h3', null, c.title));   // V2.100
      var ra = el('div', 'ra'), r = el('div', 'r'), a = el('div', 'a'); r.append(el('b', null, 'The risk'), document.createTextNode(c.risk || c.lead || '')); a.append(el('b', null, 'How the lab answers it'), document.createTextNode(c.answer || '')); ra.append(r, a); hr.append(ra);
      if (c.facts) { var fa = el('div', 'facts'); c.facts.forEach(function (x) { var d = el('div'); d.append(el('i', null, x[0]), el('span', null, x[1])); fa.append(d); }); hr.append(fa); }
      ch.append(hr);
      if (c.example) { var ex = c.example, xc = el('div', 'excard'), xh = el('div', 'xh');   // V2.103 an example card
        xh.append(el('span', 'code', ex.code), el('b', null, ex.name), el('span', 'st', ex.status)); xc.append(el('div', 'lab', 'An example card'), xh);
        var tb = el('div', 'xt'); (ex.rows || []).forEach(function (r) { var k = el('div', 'xk' + (/never/i.test(r[0]) ? ' nv' : '')); k.textContent = r[0]; tb.append(k, el('div', 'xv', r[1])); }); xc.append(tb);
        if (ex.why) xc.append(el('div', 'xw', ex.why)); ch.append(xc); }
      if (c.board) { var bd = el('div', 'board'); c.board.forEach(function (b) { var col = el('div', 'bcol ' + b[0]); col.append(el('b', null, b[1])); var ul = el('ul'); b[2].forEach(function (t) { ul.append(el('li', null, t)); }); col.append(ul); bd.append(col); }); ch.append(bd); }   // V2.101 the scoreboard
      if (!(c.flows || []).length) { cbody.append(ch); return; }
      var fl = c.flows || [], fs = el('div', 'fsel'), fseg = el('div', 'seg'), fb = el('div'); fs.append(el('span', 'lab', 'See it run'), fseg);
      var fbs = seg(fseg, fl.map(function (f) { return { label: function (b) { b.textContent = f.title; } }; }), function (k) { fb.textContent = ''; fb.append(flow(fl[k])); });
      ch.append(fs, fb); if (fl.length) { fbs[0].classList.add('on'); fb.append(flow(fl[0])); }
      cbody.append(ch);
    }
    var cbs = seg(cseg, CH.map(function (c) { return { off: !c.ready, label: function (b) { b.append(el('span', 'cn', String(c.n)), document.createTextNode(c.title)); if (!c.ready) b.append(el('span', 'soon', 'soon')); } }; }), function (k) { chapter(CH[k]); });
    var first = CH.findIndex ? CH.findIndex(function (c) { return c.ready; }) : 0; if (first >= 0) { cbs[first].classList.add('on'); chapter(CH[first]); }
    var old = el('details', 'old'); old.append(el('summary', null, 'The earlier summary, one card per part of the book (replaced chapter by chapter)'));
    var gg = el('div', 'guide');
    rest.forEach(function (gd, i) {
      var c = el('div', 'gc'); c.id = 'pj-' + gd.key;
      c.append(el('div', 'n', String(i + 1).padStart(2, '0')), el('h3', null, gd.title), el('blockquote', null, gd.lesson));
      var ul = el('ul'); (gd.now || []).forEach(function (t) { ul.append(el('li', null, t)); }); c.append(ul, el('span', 'book', 'In the book: ' + gd.book)); gg.append(c);
    });
    old.append(gg);   // V2.101: every chapter is written, the earlier part cards are no longer drawn
    // V2.102:
    // the crew comes last: the photo, then one member at a time picked by name, its card with its daily jobs, abilities and who it calls
    var cs = el('div', 'block'); cs.id = 'pj-crew'; w.append(cs);
    head(cs, '03', 'Meet the crew', 'Seven members, each owning one thing. Pick one to meet it.');
    // V2.105: each member has its portrait; the group photo is no longer drawn
    if (p.card) { var x = el('div', 'card'); cs.append(x); U2C.nothingHere(x, p.card, { lead: 'The members\' pages could not be read.' }); }
    else {
      var MS = p.members || [], msel = el('div', 'fsel'), mseg = el('div', 'seg'), mbox = el('div'); msel.append(mseg); cs.append(msel, mbox);
      var mbs = [];
      MS.forEach(function (mm, n) { var b = el('button', n ? null : 'on', mm.name); b.type = 'button'; b.addEventListener('click', function () { mbs.forEach(function (y) { y.classList.remove('on'); }); b.classList.add('on'); mbox.textContent = ''; mbox.append(memberCard(mm)); }); mbs.push(b); mseg.append(b); });
      if (MS.length) mbox.append(memberCard(MS[0]));
    }
    w.append(el('div', 'src', 'Members from ' + String(p.read_from || '').split('/').slice(-2).join('/') + '/*/MEMBER_*.md, each written by the team\'s member_home tool. The lines on how the lab works were written by Scribe from the crew\'s procedures.'));
  }
  if (window.U2) U2.register('/project/', page);
})();
