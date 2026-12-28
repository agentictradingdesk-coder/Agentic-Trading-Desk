# ARCHITECTURE: downloads (Daily_Build V1.0.2)

```
downloads.sh inventory S D [NAME]         RUN = OUT/NAME (new); settings -> SELLER, LIVE_ROSTERS, NEWS_MANIFEST, AGG, METRICS, EXTCHECK, TMP, OUT
   | units: test_inv_dl_v1 on copies of the raw roll, its windows and bad list, year_manifests (planted files)   red -> rc 1, nothing read
   | SELLER/binance-futures there? NEWS_MANIFEST there?                                                           no -> rc 3
   | inv_dl_v1 --a D --b D --switch 20261006 (+ the home's tables, the drives' folders, the nosuch lists)  -> RUN/out/*.tsv, *.csv
   v RESULT.txt: ... INVENTORY D rc 0 | INV ... | out RUN/out SUMMARY <sha16>, then the end line RUN D OK (else RUN D FAILED rc <n>)
downloads.sh pull_gm S D RUN [RUN2]       (RUN's last line must be 'RUN D OK')
   | units: test_vision_fetch_v1 (no network)        red -> rc 1;   gate_wait_v1 run STOPS/BACKFILL_GATE.txt GATE_WAIT_S   no RUN -> rc 4
   | vision_fetch_v1 --need RUN/out/NEED_G.tsv --kind aggTrades --out AGG_OUT;   --need NEED_M.tsv --kind metrics --out METRICS_OUT
   v RESULT.txt: VISION lines, RUN D rc <max>
downloads.sh pull_f S D RUN [RUN2]
   | NEED_F rows of D? none -> rc 0 'nothing to fetch';   gate_wait_v1 (rc 4)
   | each day: the E5 window (23:40-00:15 UTC) -> rc 0, the rest to refile;  F_OUT's free GiB < F_FLOOR_GB -> rc 5
   |   extcheck_fetch_v1 <day> --what klines,trades_checksum,trades --coins <NEED_F's coins>   (EXTCHECK_ROOT = F_OUT; CURL_HOME = curlrc/)
   | the FETCH records of the day counted (HTTP 200 or EXISTS);   dvol_pull --root DVOL_ROOT --first D --last D (when DVOL_ROOT is set)
   v RESULT.txt: RUN D rc <max>
```

- Three steps, one question (the day's downloads), one home: the steps share the inventory's lists and the gate (research-tool-design
  H16: the inventory is read only; the pulls only place what it names).
- Every copied script is exact (the nightly pins each by sha16); their stores come as arguments or environment from the settings.
- Isolation: `bin/isolation/sitecustomize.py` (the home kit) logs any file a Python step opens under FORBID outside this home and the
  named data; a run ends ISOLATION OK or FAILED (a 0 becomes 3).
- Units have no network: a stub curl on the PATH answers 404 and records the call (the tests fail on any), VF_FAKE_DIR serves an empty
  site to vision_fetch, DVOL_ROOT is empty in the tests (dvol_pull always asks Deribit).
