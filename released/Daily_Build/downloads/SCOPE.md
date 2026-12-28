# SCOPE: downloads (Daily_Build V1.0)

**Answers:** for build day D: which raw files are not on the drives (inventory), and the placing of the Binance aggTrades, metrics,
the trades fill's files and the BTC DVOL that the inventory names (pull_gm, pull_f).

**In scope:** one day D a run; the inventory's units first; the feed gate before any pull; the F_OUT floor and the E5 window end in
pull_f; one run folder a run, a ledger line a run; new files only on the drives.

**Not in scope:** the data seller pull (the inventory lists MANIFEST_T; it is not fetched here), the news pull (the news tool), deciding when
to run and in what order (the nightly's chain: a pull after its inventory's RUN rc 0 line), reading the files (the producers).

**Success:** from the install, the inventory of a day gives the same bytes as the dev scripts on the same drives; the pulls skip every
file already there and fetch nothing else in a test; the units pass with no network; ISOLATION OK.
