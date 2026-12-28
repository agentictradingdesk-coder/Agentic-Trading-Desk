# same_readings: scope

## Job
Given a parquet table cut from the one big table, the readings the caller names and a cut the caller names, find which readings say the same thing (ask: "Spearman correlation on the readings the caller names, distance 1 - |rho|, hierarchical clustering (scipy.cluster.hierarchy), a cut the caller names, and one representative per cluster (the reading with the highest mean |rho| to its cluster)"), and write parquet with one row per reading (its cluster, and whether it is the representative) and one row per cluster, plus one receipt in the lab's shape (testlab/tools/receipt).

## Not its job
- Re-implementing what scipy already does (ask: "Wrap the package thinly: never re-implement what it already does"): the correlation and the clustering come from the package; the wrapper only maps the lab's table to it and its answer back to parquet.
- Choosing the readings, the cut, the coins or the days itself (ask: "a cut the caller names", "Generic: any coins, any readings named by the caller").
- Reading any day the guard does not allow (ask: "only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a disallowed day stops the run with an error").
- Keeping its own copy of the data or its own table shape (ask: "everything stays in one big table; read with ONE_PLACE/code/one_table_v0_1.py").
- Writing a text document as output (ask: "Output in parquet, plus one receipt in the lab's shape"); it makes no receipt shape of its own.
- Deciding which readings to drop or keep for a study: it only says which readings group together and which one stands for each group.
- Growing beyond the check (ask: "Keep it small").

## Who calls it
- Any lab member or study that names readings and a cut and asks "which readings say the same thing?" (ask: "Generic: any coins, any readings named by the caller"), as job J4 of the analysis shelf (ask: "section 2 job J4").
- The tester's tests, on planted and random tables.
