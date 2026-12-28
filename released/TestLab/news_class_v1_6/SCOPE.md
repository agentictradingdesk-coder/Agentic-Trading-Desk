# Scope: news_class_v1_6

## Job
A new news_class edition whose class.csv and history-day writer (nc_l4_store.write_table of LIVE_NEWS_CLASS_V1_5) writes a text field holding '\r' or '\n' as part of one row, so every reader (Python's csv, pyarrow read_csv) sees one row per record (ask: Job).

## Not its job
- It does not change the classifier, the rules, the coins, or any row without '\r' or '\n': those stay byte-identical (ask: Not its job), so the 108 clean history days keep their class_csv_sha16 (ask: Accepted when).
- It does not switch the live service: the switch is the owner's paste, which Scribe writes after the release (ask: Not its job).
- It does not re-make the 8 days in the history store or run news_drift: that is TESTLAB's, after the release (ask: Not its job).
- It does not find where the '\r' enters (ask: Not its job).
- It does not change the format of class.csv: it stays the service's released text output, as the request keeps it (design: Speed budget).

## Who calls it
- The live news_class service, when it writes class.csv (ask: Who uses it).
- The history run (history_run_v1.py) when it re-makes a sealed day's class.csv and MANIFEST.json (ask: Who uses it).
- TESTLAB, which re-makes the 8 history days with it after the release and reads them in news_drift (pyarrow reader) to decide whether the 116 days read whole. Scribe decides from it whether the live service can move to the new edition (ask: Who uses it and for which decision).
