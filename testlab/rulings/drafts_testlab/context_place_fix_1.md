# Ruling on context_place_fix, step B5 (lab owner)
Newest ruling of this tool: none (this is the first).

Question: the hook refused `k set real_sample "<path>; <path>"`.

Decision: the hook allows no ";" in a keeper command, and the keeper split real_sample only on ";". Fixed by the lab owner through
the install gate (testlab/requests/real_sample_sep): the keeper now also splits on ",". Run, alone:
testlab/k set real_sample "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/MID_BTC.parquet, ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/CONTEXT_V0_1/BTC/price_picture.parquet"
then continue B5.
