# contracts/: one data contract per store UI2 reads (UI2 V2.31, UI seat, 1 Nov 2026)
Each JSON names the store, its OWNER, the UI2 setting that holds its path, the producer, the owner's document, the UI code that reads it,
and what is checked (layout, files, keys, ages, receipts). Run: `bash ui2.sh contracts <settings>` (tools/check_data_contracts_v3.py;
exit 0 = no FAIL). The owners reviewed them on 1 Nov (hb: LAYERS 08:57:22Z, LIVE4 08:59:13Z, STRATEGY for QUANT 09:07:19Z); history and
rulings: team/UI/proposals/data_contracts_v1/README_DATA_CONTRACTS_V2.md. A change of a store raises contract_version in the same change,
posted FOR UI; both sides switch together. PAGE_TOKENS_NOT_DATA_V1.tsv lists the quoted codes of the market page that are not file keys
(verify/data_contracts_v3/test_page_keys_v1.py: a new token in the page must be a contract key or be listed there).

V2.32: live_export.json (new, LIVE4 PASS 15:58:37Z; the checker looks only at the files' age; the file's own contract line is checked by the reader).

V2.37: live_inputs.json, LIVE4's draft for its timed trial, shown as TEST; a restart of the trial stops it for a few minutes, so the check can FAIL then.

V2.38: live_coin.json and live_ctxm.json (Live/live_inputs V0_10_2's coin and market context stores, TEST); live_inputs.json names the release.
