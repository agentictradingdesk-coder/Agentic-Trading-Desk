# ARCHITECTURE hl_live_day_tool V1.0
hl.sh -> bin/render_settings_v1.py (tokens -> RUN/settings_run.json; HL_LIVE_SETTINGS points the tool at it)
      -> tree/team/RESEARCH/tools/hl_live_day/hl_live_day_v1.py run --day D --settings RUN/settings_run.json
         -> tree/team/RESEARCH/tools/hl_node_read (hl_node_read.py: lz4 decode, columns) + producers/ (build_hl_day_v2, build_hl_period_v2,
            run_hl_producers_v2, prod_HL*_v2, write_hl_v2, metric_runtime) + labcore (+ jobgate: gate from CTXG_GATE) + lab3 (write, days)
         the live edition swaps the producers' research gates and roots for the settings' live ones (make_live / live_policy).
Isolation: bin/isolation/sitecustomize.py logs any file opened under FORBID outside the home (data folders allowed).
The tool's design: tree/team/RESEARCH/tools/hl_live_day/ARCHITECTURE_HL_LIVE_DAY_V1.md.
