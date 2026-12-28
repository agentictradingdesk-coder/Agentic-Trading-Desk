# price_v1 (LAYERS; copied into Metric_Production / price V1.1; this README written by LAYERS)

make_price_past_v1.py: one day's PRICE part from Tardis trades straight into a lab days root (BED's make_price_tardis_v5 with ONE change:
D's PRICE reads the trades of D-1 and D only, never D+1). test_make_price_past_v1.py: T1-T11 on planted Tardis worlds. Exact copies.
USE: python3 -B make_price_past_v1.py <tardis root> <lab_days root> <receipts dir> <roster.csv> <e_px2 dir> <lab code dir> <lab3 code dir> <D,..>
