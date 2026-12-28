1881c1881
<     return [x.strip() for x in re.split(r"[;\n]", s["card"].get("real_sample", "")) if x.strip()]
---
>     return [x.strip() for x in re.split(r"[;,\n]", s["card"].get("real_sample", "")) if x.strip()]
1887c1887
<         return ['K set real_sample "<absolute path of the real input store>; <another>" (the lab\'s own stores as they are; '
---
>         return ['K set real_sample "<absolute path of the real input store>, <another>" (the lab\'s own stores as they are; '

live: testlab/keeper/keeper.py; the hook refuses ";" in a keeper command (SAFE), so a two-path real_sample could not be set (context_place_fix B5, 13:12Z); "," now separates too. Test fails on live, passes staged.
