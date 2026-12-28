# ARCHITECTURE intel_day_tool V1.0
intel.sh -> (check) bin/home_v1.py check + bin/path_scan_v1.py + inputs present
         -> (units) tests/test_home_kit_v1.py, tests/test_intel_day_tool_v1.py, tree/.../tests/test_intel_day_v3.py, mutants_intel_day_v3.py
         -> (run)   bin/render_settings_v1.py (home settings + SETTINGS env -> RUN/settings_run.json)
                    -> tree/team/RESEARCH/tools/intel_dashboard/intel_day_v3.py run --day D --settings RUN/settings_run.json
                       imports intel_day_v2.py (same folder) -> tree/team/LAB3/code/lab3 (days, tb, ...) + lab/pct_rule_v2.py
                       (intel_day_v2 finds them from INTEL_F = <home>/tree, set by intel.sh)
Isolation: bin/isolation/sitecustomize.py first on PYTHONPATH logs any file opened under FORBID outside the home.
The tool's design: tree/team/RESEARCH/tools/intel_dashboard/ARCHITECTURE_INTEL_DAY_V4.md (sections 1-8).
