# ARCHITECTURE: hl_download (Daily_Build V1.0)

```
hl_download.sh run <S> <D>      settings -> PYTHON, DEST, STOPS, OUT, FORBID
   | the gate STOPS/HL_DOWNLOAD_GATE.txt reads RUN?   no -> NOT RUN (5)
   | for d in D, D+1:
   |   PYTHON tree/.../hl_node_sync_v1.py --day d --dest DEST --script tree/.../hl_download_v5.sh
   |       (backfill guard: DEST/DOWNLOAD_LOG.txt has STRATEGY's END line, else SKIP; archive drive there, else REFUSED)
   |       /bin/zsh hl_download_v5.sh d d d   (HL_DEST, HL_STOPS, HL_AWS_CONFIG from the entry)
   |            aws s3 sync s3://hl-mainnet-node-data/<folder>/hourly/<d>/ DEST/<folder>/<d>/ --request-payer requester
   |       MANIFEST_<d>.tsv (48 rows) written whole; one line: OK / GAP / SKIP / REFUSED
   v
RESULT.txt: one SYNC line per day, ISOLATION, RUN <D> OK | GAP | FAILED
```

- One question, one home (research-tool-design H16): the download only. QUANT's HL tool reads the archive; the nightly's HL step
  calls this tool's `current`, then the HL tool's `current`.
- Isolation: `bin/isolation/sitecustomize.py` (the home kit) logs any file a Python step opens under FORBID outside this home and the
  named data (DEST, STOPS, OUT); a run ends ISOLATION OK or FAILED. The downloader is zsh; its paths are the patched three only.
- Units have no network: the downloader's `aws` is a zsh function in the tests (a function wins over the PATH), and the entry's runs in
  the tests stop before a download (gate PAUSE, the backfill guard, an absent drive).
