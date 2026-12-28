1126c1126,1128
<     miss += [f"a reopened file may change a test, never drop one: {n} is gone" for n in r.get("names_before", []) if n not in names]
---
>     gone_ok = ruled_lines(h, "tests withdrawn")     # a kept lab owner ruling may withdraw named tests ("tests withdrawn: a, b")
>     miss += [f"a reopened file may change a test, never drop one: {n} is gone" for n in r.get("names_before", [])
>              if n not in names and n not in gone_ok and n.split("::")[-1] not in gone_ok]
1355a1358,1369
> 
> 
> def ruled_lines(h, key):
>     """Names that kept lab owner rulings of this tool list on a line "<key>: <n>, <n>"."""
>     out = set()
>     for p in glob.glob(os.path.join(TL, "rulings", os.path.basename(os.path.abspath(h)) + "_*.md")):
>         with open(p, encoding="utf-8", errors="replace") as fh:
>             text = fh.read()
>         if lab_owner_ruling(text):
>             for m in re.findall(r"(?m)^" + re.escape(key) + r": (.+)$", text):
>                 out |= {x.strip() for x in m.split(",") if x.strip()}
>     return out

live: testlab/keeper/keeper.py. A ruling that withdraws a wrong test had no way through check_reopen (swings_order_fix ruling 9). A lab owner ruling line "tests withdrawn: <name>" now lets those names go. Test fails on live, passes staged.
