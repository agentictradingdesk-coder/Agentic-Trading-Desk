355a356,358
>         dm = re.match(r"\s*ruling\s+([a-z][a-z0-9_]{1,40}__[A-Z][A-Z0-9]{0,3}__\d{8}T\d{6}Z)", f[2]) if len(f) >= 3 else None
>         if dm and os.path.exists(os.path.join(d, "refused", dm.group(1) + ".md")):
>             continue                                   # as flow_guard S12: a refused draft's reopen never runs, so never queued

live: testlab/keeper/keeper.py. reopen_queued counted a reopen row whose ruling draft was refused, so k blocked stayed refused at T2 (swings_order_fix row 20, labowner note 20261209T161808Z). Now it skips them, as flow_guard S12 does. Test fails on live, passes staged.
