# REQUIREMENTS: UI2 V2.0
- macOS or Linux with bash, curl, shasum or sha256sum. On macOS the Live snapshot starts through /usr/sbin/taskpolicy (low priority).
- Python 3.11 with numpy and pyarrow (Mac mini: Python 3.11.3, numpy 2.4.6, pyarrow 25.0.0, J20264373). Nothing else is installed.
- Optional: node (any recent version) for the two printing tests (verify/intel_dash_v1/test_intel_fmt_v1.js, verify/news_cal_v1/
  test_news_cal_v1.js); the Mac mini has none (J20264373), they run in the cloud on the release's same files (RUN_PROOF.md).
- The data folders named in settings/ui2_settings.json (ARCHITECTURE.md section 3), read only.
- A free port for the UI (port) and one for the smoke (test_port). The page is served on 127.0.0.1 only.
