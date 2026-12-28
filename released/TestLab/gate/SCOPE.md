# gate: scope

## Job
Given a tool name, its version fingerprint and a parquet table of the checks that tool needs (tool, check, required), find for each needed check the newest receipt (testlab/tools/receipt) for that tool version and check, and say pass only when every needed check has a receipt that passed, whose pass line was written before its run (from the receipt's own fields), for the same version fingerprint as the tool today; write in parquet one row per needed check (receipt found or not, passed or not, why) and one row with the verdict, exit 0 on pass and 1 on fail, and write its own receipt in the same shape (the ask).

## Not its job
- Reading a tool's code, outputs or logs: "The gate reads receipts only (the receipt tool's files, testlab/tools/receipt), never a tool's code, outputs or logs" (the ask).
- Running the lab checks themselves: it only reads the receipts they saved, "until its lab checks have passed with a saved receipt" (the ask).
- Defining the receipt shape: that shape is owned by the receipt tool (testlab/tools/receipt); the gate only writes its own receipt in it, "It writes its own receipt in the same shape" (the ask).
- Choosing which checks a tool needs: that list is its input, "the list of checks that tool needs (a parquet table: tool, check, required)" (the ask).
- Serving one tool or one fixed list: "Generic: any tool, any list of checks" (the ask).
- Writing a text document as output: "Output, in parquet" (the ask).
- Anything beyond the gate: "Keep it small" (the ask).

## Who calls it
- Whoever is about to run a tool on real days, since "No tool may run on real days until its lab checks have passed with a saved receipt" (the ask): the gate is "the gate for the test lab" (the ask), and its exit code (0 on pass, 1 on fail) says whether the run may go ahead (the ask).
