# price: tool card (Metric_Production)

Edition: PRICE_V1_1_3. Owner: LAYERS. Research only; nothing trades. Commands and details: `README.md`. Design: `ARCHITECTURE.md`.

## In one line
Part PRICE of one lab day: 3-second price bins (px, hi, lo, buy, sell, n, te, tl) of every roster coin, from the trades files of the day and the day before, never the day after [README.md].

## Use it when
- you need PRICE made, or compared with what is published.

## Do not use it for
- the trades files themselves: `Daily_Build/downloads` and `Daily_Build/feed_day`.

## Run it (as runner jobs)
```
bash price.sh check settings/SETTINGS_MAC_MINI.env
bash price.sh units settings/SETTINGS_MAC_MINI.env
bash price.sh run settings/SETTINGS_MAC_MINI.env <DAY> [publish]
bash price.sh same settings/SETTINGS_MAC_MINI.env <run folder>
```
Without `publish`, PRICE goes to `OUT/price_<DAY>_<stamp>/days`. With it, into LAB_DAYS; the maker refuses a PRICE that exists [README.md].

## Read it right
PRICE has no producer card yet: a row of `Metric_Register/register/current/MISSING_LOG.tsv` [README.md].

## Where things are
Reads `TARDIS_ROOT/binance-futures/trades_<SYMBOL>_<D-1 and D>.csv.gz` and `ROSTER_DIR/ROSTER_<Monday of D>.csv`. Dev home: `team/LAYERS/homes/price`.

## How to change it
The steps are in `README.md`, "How to change this tool".
