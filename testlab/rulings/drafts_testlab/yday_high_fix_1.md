# Ruling on yday_high_fix, step B6 (lab owner)
Newest ruling of this tool: none (this is the first).

Question: the six decisions in decisions.toml cite only the ask; no owner message names them.

Decision: no owner message is needed. Fixing a reading's definition is the lab owner's call (only money and live trading go to
the owner). This ruling is the source of all six, as written in decisions.toml:
1. yesterday = the full previous UTC day (d0-86400, d0], last minute included;
2. highs and lows from the 3-second Hyperliquid mid of guard_v9g G.prices (np.exp of the log price);
3. the close = MID_<COIN>.parquet mid at the same minute end t; NaN with the reason when that minute has no mid;
4. today = (d0, t];
5. % = (level - close) / close * 100, + = level above the close;
6. previous day not allowed -> C11.S06 and C11.S07 NaN with the reason, never a value from a partial day.
Each decision's source line may read: "ruling yday_high_fix_1".
