# The night: how a day is built

Chapter 33 tells it as a story. These are the five tools of the lab that do it, as they run on the owner's computer.

| Step | Tool | What it does |
|---|---|---|
| 1 | [roster](roster/README.md) | On Mondays: the week's list of coins, by a written rule |
| 2 | [hl_download](hl_download/README.md) | The day's files of the second exchange |
| 3 | [downloads](downloads/README.md) | Which raw files are missing, then their download |
| 4 | [feed_day](feed_day/README.md) | The recorder's sealed day, as the day files that every other program reads |
| 5 | [the readings](../Metric_Production) | The programs that turn the day into readings |
| all | [daily_chain](daily_chain/README.md) | The machinery: every hour it looks which piece is missing and starts the next job |

**What to read first:** [daily_chain/ARCHITECTURE.md](daily_chain/ARCHITECTURE.md). It says why the night has no memory: each hour
it looks at the shelf, finds the oldest day that is not finished and does the next missing thing.

**What is not here.** `daily_chain` calls exact copies of 166 programs. They stand in a folder `tree/` that stayed at home, because
some of them make the lists of moments our own strategies use. So this folder shows how the night is built; it does not run as it
stands. The other four are here with their programs. Machine paths are written as `${HOME_DIR}` and `${DATA_DRIVE}`, and the check sums were made
again for this copy: `python3 bin/home_v1.py check` in a tool's folder says CHECK OK. Four files of `downloads` stayed at home, among them two lists
that belong to a data seller; its `VENDOR.tsv` names them.

**See one of them work.** [An hour of data](../../examples/data_hour/README.md) plays a made-up exchange through the recorder, the refill, `feed_day` and
the price program, on your own computer.

**For your own project** take the piece `night` of the [starter kit](../../starter/README.md): the same idea in one program, for any
work that must be done once a day.
