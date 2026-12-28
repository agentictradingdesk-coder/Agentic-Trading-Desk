# ARCHITECTURE: LABVALUES (as copied into Metric_Production / lab V1.0; written for the home from the code, LAYERS)

labmaker_day_v6.main: sys.path = [code/, --lab3, --tv2, --epath dirs]; reads READINGS_V2.tsv (--lab) and the roster (--roster); for day D:
base_parts (BASE or every BASE.<G>), day_coins, the 95 stored readings at the 1,440 minute ends (labmaker_read_v1 from cells), the cuts
from part PCT (labmaker_pct_v2, EDGE1's levels_bin_v4 rule), the none table (--reg); swaps derived_v2's two reads for the call (seam 1 and 2),
runs derived_v2.build_derived, writes LAB then LABTOP (labmaker_write_v1 -> lab3.write, index.json last; inputs recorded: BASE parts, PCT).
Details: README.md beside this file (versions v3 to v6, proofs, limits).
