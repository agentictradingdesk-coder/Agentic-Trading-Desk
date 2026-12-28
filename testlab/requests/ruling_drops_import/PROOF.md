1357a1358,1369
> def ruled_dropped_imports(h):
>     """Modules that a kept lab owner ruling of this tool dropped from B4's list, with a line "imports dropped: <m>, <m>"."""
>     out = set()
>     for p in glob.glob(os.path.join(TL, "rulings", os.path.basename(os.path.abspath(h)) + "_*.md")):
>         with open(p, encoding="utf-8", errors="replace") as fh:
>             text = fh.read()
>         if lab_owner_ruling(text):
>             for m in re.findall(r"(?m)^imports dropped: (.+)$", text):
>                 out |= {x.strip() for x in m.split(",") if x.strip()}
>     return out
> 
> 
1364a1377
>         have |= ruled_dropped_imports(h)        # a lab owner ruling of this tool may drop a module B4 named ("imports dropped: a, b")

live: testlab/keeper/keeper.py. B4 stamps the planned imports; when a later ruling changes the import (swings_order_fix: importlib -> import guard_v9g by name, ruling 7), B7 refused with no way out. A lab owner ruling line "imports dropped: <m>" now removes it. Test fails on live, passes staged.
