# ARCHITECTURE: x1_chains (Metric_Production V1.0)

```
x1_chains.sh run <D> [chains]                     x1_chains.sh file <chains_v10 args>   (the nightly)
  . bin/x1_env.sh <settings>                        . bin/x1_env.sh <settings>
  bin/x1_run_v1.py: for each chain, in order        tree/.../chains_v10.py plan|launch|file_a|file_b -> runner jobs on RUNNER's lanes
    COMBO3, LIQX, RETX, POSX1, FLOWX                  every job: ". <home>/bin/x1_env.sh <settings>", then the same steps; traps re-call
    light: addon_day_v3 --from D --to D ...           the tool's chains_v10 ("$PYM")
    split: seed3 (cp -n), --stage plan, --stage a (PAR parts at once), --stage b (FLOWX: flowx_accept loop)
  tree/team/LAYERS/scripts/producers_v6/addon_day_v3.py --producers <the builders' files> --x1 WORK/X1_<chain> --lab-days/--lab-out LAB_DAYS
    -> team/PRODUCERS/code (core: inputs, grid, raw, contract, write, days, x1_lab, x1_part; pinned) and readers (pinned; .c/.dylib exact)
    -> lab3 (write X1.<G> of D into LAB_DAYS)
```

- x1_env.sh exports the tree root, the stores, PY and PYM, the roots the pinned readers and paths_v1 read from their environment
  (VOLAT_METRICS, VOLAT_DERIBIT, VOLAT_STORE, VOLAT_PACKS, VOLAT_FOR/REPO_FOR = this tree), ADDON_RAW_ROLL (this tree's raw roll),
  and the isolation hook (bin/isolation/sitecustomize.py) when FORBID is set; in a job its log is the job's receipt folder.
- PATCHES_V1.json: 21 lines of chains_v10 (code root, pythons, runner, lanes POOL, stores, receipts) and 1 of addon_day_v3 (its default
  code folder); no pinned module is changed.
- `same`: bin/same_parts_v1.py on X1.BOOKX, COST, VOLX, POSX, FLOWX, LIQX, RETX of D.
