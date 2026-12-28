1144c1144,1145
<             s["locks"][x] = sha(os.path.join(h, x))
---
>             if os.path.exists(os.path.join(h, x)):     # a file a ruling withdrew whole is gone: nothing to lock
>                 s["locks"][x] = sha(os.path.join(h, x))

live: testlab/keeper/keeper.py. After a ruling withdrew a whole reopened test file (swings_order_fix ruling 9), k check crashed hashing the gone file. Now it is skipped. Test fails on live, passes staged.
