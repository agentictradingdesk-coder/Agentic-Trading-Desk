# NAUTILUS nautilus_indicators: the card (edition 4)

**Edition 4 (CLK for the JUDGE, 7 Oct 2026; the import fast path, FOR ALL 21:41:50Z of 6 Oct 2026; the guard of job 9013 stopped NAUTILUS once C13's speed edition prod_C13_v3 50cb8805e367d376 was in force (row 94): prod_NAUTILUS_v3 imported prod_C13_v2 by name)** = edition 3 (registers/CARD_NAUTILUS_V3.md 4983e4481a6d561f) with only the producer edition and the day driver: code/prod_NAUTILUS_v4.py 2ad9df92f9f4f82f (= prod_NAUTILUS_v3.py 2d7fb2f22f1d1b64 with ONE change: C13 imported through the one loader, code/edition_loader_v1.py, EL.load('C13'), the edition in force; its Candle reads C13's Coin, trade part only, which prod_C13_v3 did not change) and the driver work_CLK/nau/drive_l0b_NAUTILUS_v5_day.py cc41d793b4acd19f (= the driver in force work_NAU/drive_l0b_NAUTILUS_v4_day.py 3a49134b26fc96f4 with only the edition). No rule, case, setting or value changes.


**Edition 3 (NAU, 6 Oct 2026 16:4xZ; HCK2's O6 A, the owner's go of 14:0xZ on the JUDGE's plan; the JUDGE's FOR NAU 13:15:20Z and 15:31:29Z)** = edition 2 (registers/CARD_NAUTILUS_V2.md 8b2f744bd2acc510) with two rules changed, their cases and their results; nothing else.
- THE RULE. Rule 13: each coin's chain starts at 00:00 of D-2 (edition 2: D-1). Rule 8: S55's Need is 1,459 (S54's Need 20 plus 1,439), so S55 is valued only when each of the 1,440 S54 values in its window is past S54's own warm-up.
- THE REASON. S55 is the sum of S54 over the last 1,440 candles (O5 A). With the chain from 00:00 of D-1, S54 was empty WARMUP at its first 19 candles (00:00 to 00:18 of D-1) and an empty S54 adds nothing (rule 9), so the window of S55 at the minute ends 00:00 to 00:17 of every day held 18 down to 1 of those empty values: S55 was short there and jumped at midnight. HCK2 measured it (hb/HCK2.txt 13:05:06Z: AAVE 21 Jul 00:00 written -16.8266 against -0.3269 continued from 20 Jul; the gap is minus 20 Jul's S54 sum over 00:01 to 00:18) and the sign-off counted it as a MIDNIGHT fault (S55 JUMP on 28 of 50 coins; the DAY_COMPLETE pair register c95ffe5d1971e62a rows 4231 and 4254).
- THE EVIDENCE (part 5, every job's log in judge_scratch/work_NAU). The measure, edition 2 against edition 3 on the same packs, every setting, coin and minute end of 20 Jul, 21 Jul and 17 Sep (job 8422): S55 differs on every coin (20 Jul 14,386 rows from 00:00 to 06:20, the largest gap 52.694104415202; 21 Jul 14,187 rows to 05:38; 17 Sep 13,399 rows to 05:35): the 18 missing S54 values at the first 18 minute ends, then, until the window leaves D-1's first hours, the trace of S54's EMA start inside it. The same gap on the 8 other settings of 1,440 candles (S52, S66, S73 to S75, S82 to S84), only where D-1 had empty candles: edition 2 empty WARMUP for CRV at 00:00 to 00:03 of 20 Jul, XMR at 00:00 to 00:14 of 21 Jul and WLFI at 00:00 to 00:08 of 17 Sep; edition 3 valued; equal wherever both are valued. S53 once 1e-12 apart (PUMP, 21 Jul 00:04). The other 74 settings, S07 and S08 included: equal at every coin and minute end of the three days. The midnight of 20 to 21 Jul on every coin, HCK2's rule (code/day_complete_v17.py a3477c2b73d96237 classify_mid): edition 3's S55 carries on 50 of 50; S09 jumps on 48 of 50 by rule 7 (its two sums restart at 00:00 of D, by design: the midnight cards row, HCK2's O5 A); edition 2 on the same inputs gives HCK2's two faults exactly (S09 48 of 50, S55 28 of 50), its rows at the 31 midnight minute ends equal to the finals' parts (20260720_r4 and 20260721_r6, 130,200 of 130,200 each).
- THE FILES. Producer code/prod_NAUTILUS_v3.py 2d7fb2f22f1d1b64; settings registers/SETTINGS_NAUTILUS_V2.tsv e82d7319899be9ea (V1 with S55's Need only); cases registers/EDGES_NAUTILUS_V2.tsv 6dc7a051710644e4 (86 cases); reading code/oracle_NAUTILUS_v2.py 232bffde64d9601b; prover code/prove_NAUTILUS_v4.py 59587879360ac6d6. Lines changed from edition 2: this paragraph; part 1 the S55 row, the scale and the limits; part 2 the days read and the roster; part 3 rules 3, 8, 13 and 17; part 4 its first paragraph, the 37 cases that plant D-1 missing (D-2 missing too, their answers unchanged), E85, and the new E86 to E88; part 5; part 6 the limits.

**Edition 2 (NAU, 6 Oct 2026)** = edition 1 (registers/CARD_NAUTILUS_V1.md 7ad272fa243d667b, RULED, O1 to O7 at the recommendation, T1 to T4 as applied; the JUDGE's line 08:16:59Z) with its results (part 5), the scale and the limits (part 1) and the producer named: code/prod_NAUTILUS_v2.py 70e62bdd2ffeb6ef (its reading code/oracle_NAUTILUS_v1.py, its prover code/prove_NAUTILUS_v1.py to v3, its driver judge_scratch/work_NAU/drive_l0b_NAUTILUS_v2_day.py). No rule, setting, case or answer changed.

Producer NAUTILUS: 84 metrics in 84 settings, per roster coin, at each of the 1,440 minute ends of a day: the 63 numbers of NautilusTrader 1.231.0's indicators that a 1-minute candle can give (of the 64 the owner ruled informative; the 64th, spread.current, needs the book: OPEN O4), computed by OUR code with Nautilus's formulas on OUR 1-minute candles, and 21 key-level numbers (the same formulas on longer windows: OPEN O2). Built on C13 minute_price (CARD_C13_V3.md 31397049ec05cd5a, prod_C13_v2.py 391178e37f7f9c76): its own trade-window code reads the candle (close, high, low, no trade, the empty reason) and the open and the volume of the same window. Status: defined (ruled by the owner), built and tested in the three steps (the NAU lane for the JUDGE, boards 11a and 4c, 6 Oct 2026; part 5). No number in this card is measured except the arrival count of part 6 (job 7235): a period is Nautilus's default read as minutes, a window is the owner's to rule.

Records this card rests on: the owner's rulings of 5 Oct 2026 (judge1_20260906/work/_judge_scratch/JUDGE_JOURNAL.tsv rows ; 15:17:10Z the clock and fifths rule; 16:50:22Z Q6 "no fifths for prices"); the scout's record testbed/software_scout/NAUTILUS_METRICS_V1.md 3ba5eada7d5a3ed6.tsv 8342dd7047c24e63 (92 columns, formulas, Nautilus file and lines; 87 of 87 columns equal on ATOM 17 Sep) and its recomputation code/nautilus_formulas_v1.py b8c347ce1caa979b (read only).

## 1. Purpose and meaning

**What it is.** For one coin at a minute end e: the classic chart indicators NautilusTrader computes on 1-minute bars (smoothed prices, bands, momentum, trend, volatility, volume, swings), each value the formula of Nautilus 1.231.0 run on the coin's candles from 00:00 of D-2 up to e (edition 3, rule 13). The candle of a minute is ours: the trades stamped in the 60 s ending at the minute end (exchange time) and received by it, as C13 reads them; Nautilus's own bars are by arrival time and are never used.

**What it is used for.** Where the price sits against its usual range (bands, key levels), how strong and how clean the move is (momentum, trend), how big the minutes are (volatility), and whether volume backs the move. Nothing reads these numbers yet: they are candidates for the fifths and the labels.

**How to read it.**
- A price setting (USDT) is a level: compare it with the close (C13 S01). An oscillator is read by its range: rsi 0 to 1, stoch, psl, aroon, rvi 0 to 100, cmo and aroon.value -100 to 100, er 0 to 1.
- Empty is never 0: a value is empty with C13's reason when the minute's candle is empty, WARMUP while the chain has fewer candles than the value needs (the Need column), and NO_RANGE, NO_MOVE, NO_VOLUME or NO_SWING when the formula's denominator is 0 or no swing exists yet (rule 9). Nautilus writes 0, 1 or the last value there; we do not.
- A period counts candles: a minute whose candle is empty is skipped, so a window after a feed hole spans more clock minutes (rule 3).
- Thin where the coin trades little: a no-trade minute is a flat candle at the carried price with volume 0 (C13 rule 5).
- At a fire, every setting shows the last full minute; the chain stepped once more with the 60 s ending at the fire is beside, switched off.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** One setting per value; the name is Nautilus's column (the scout's table); C, H, L, O, V the candle's close, high, low, open, volume; TP = (H + L + C) / 3; C(t-k) the close k candles back; SMA_n the mean of the last n; EMA_n with a = 2 / (n + 1) and Wilder_n with a = 1 / n, both starting at their first input; HH_n, LL_n the highest H and lowest L of the last n; sd_n dividing by n. Need = the candles the chain must have stepped for the value to be the formula (rule 8). Fifths: the proposal of part 6 O6.

| Setting | Name | Family | Formula (ours) | Periods | Need | Unit | Fifths |
|---|---|---|---|---|---|---|---|
| S01 | sma.value | smoothed price | SMA_20(C) | 20 | 20 | USDT | NO |
| S02 | ema.value | smoothed price | EMA_20(C) | 20 | 20 | USDT | NO |
| S03 | wma.value | smoothed price | sum of i x C_i / 210, i = 1 (oldest) to 20 (O3 A) | 20 | 20 | USDT | NO |
| S04 | dema.value | smoothed price | 2 x EMA_20(C) - EMA_20(EMA_20(C)) | 20 | 20 | USDT | NO |
| S05 | hma.value | smoothed price | WMA_4(2 x WMA_10(C) - WMA_20(C)), WMA_k with weights 1 to k | 20 | 20 | USDT | NO |
| S06 | wilder.value | smoothed price | Wilder_14(C) | 14 | 14 | USDT | NO |
| S07 | ama.value | smoothed price | A = A(t-1) + s x (C - A(t-1)), s = (ER x (2/3 - 2/31) + 2/31)^2, ER as S41 (0 when S41 has no move), A starts at the first C | 10, 2, 30 | 10 | USDT | NO |
| S08 | vidya.value | smoothed price | V = a x k x C + (1 - a x k) x V(t-1), a = 2/15, k = S35 (0 when S35 has no move), V starts at C of the 14th candle (O7) | 14 | 14 | USDT | NO |
| S09 | vwap.value | smoothed price | sum(TP x V) / sum(V) over the candles of D up to e (the 00:00 candle the first) | the day | 1 | USDT | NO |
| S10 | linreg.value | smoothed price | the least-squares line of the last 20 C on x = 1 (oldest) to 20, at x = 20 | 20 | 20 | USDT | NO |
| S11 | linreg.intercept | smoothed price | b of that line C = a x x + b | 20 | 20 | USDT | NO |
| S12 | bb.upper | bands | SMA_20(TP) + 2 x sd_20(TP) | 20, 2 | 20 | USDT | NO |
| S13 | bb.middle | bands | SMA_20(TP) | 20 | 20 | USDT | NO |
| S14 | bb.lower | bands | SMA_20(TP) - 2 x sd_20(TP) | 20, 2 | 20 | USDT | NO |
| S15 | kc.upper | bands | EMA_20(TP) + 2 x ATR_20 | 20, 2 | 20 | USDT | NO |
| S16 | kc.middle | bands | EMA_20(TP) | 20 | 20 | USDT | NO |
| S17 | kc.lower | bands | EMA_20(TP) - 2 x ATR_20 | 20, 2 | 20 | USDT | NO |
| S18 | dc.upper | bands | HH_20 | 20 | 20 | USDT | NO |
| S19 | dc.middle | bands | (HH_20 + LL_20) / 2 | 20 | 20 | USDT | NO |
| S20 | dc.lower | bands | LL_20 | 20 | 20 | USDT | NO |
| S21 | ichimoku.tenkan_sen | bands | (HH_9 + LL_9) / 2 | 9 | 9 | USDT | NO |
| S22 | ichimoku.kijun_sen | bands | (HH_26 + LL_26) / 2 | 26 | 26 | USDT | NO |
| S23 | ichimoku.senkou_span_a | bands | (S21 + S22) / 2 as it was 26 candles back | 9, 26, 26 | 52 | USDT | NO |
| S24 | ichimoku.senkou_span_b | bands | (HH_52 + LL_52) / 2 as it was 26 candles back | 52, 26 | 78 | USDT | NO |
| S25 | ichimoku.chikou_span | bands | C(t-26) | 26 | 27 | USDT | NO |
| S26 | rsi.value | momentum | G / (G + L), G and L the EMA_14 of the gains and of the losses | 14 | 14 | 0 to 1 | YES |
| S27 | stoch.value_k | momentum | 100 x (C - LL_14) / (HH_14 - LL_14) | 14 | 14 | 0 to 100 | YES |
| S28 | stoch.value_d | momentum | 100 x sum of the last 3 (C - LL_14) / sum of the last 3 (HH_14 - LL_14) | 14, 3 | 16 | 0 to 100 | YES |
| S29 | cci.value | momentum | (TP - SMA_20(TP)) / (0.015 x the mean of the last 20 abs(TP - SMA_20(TP))) | 20 | 20 | number | YES |
| S30 | cmo.value | momentum | 100 x (G - L) / (G + L), G and L the Wilder_14 of the gains and of the losses | 14 | 14 | -100 to 100 | YES |
| S31 | macd.value | momentum | EMA_12(C) - EMA_26(C) | 12, 26 | 26 | USDT | YES |
| S32 | roc.value | momentum | (C - C(t-9)) / C(t-9) | 10 | 10 | fraction | YES |
| S33 | bias.value | momentum | C / SMA_20(C) - 1 | 20 | 20 | fraction | YES |
| S34 | psl.value | momentum | 100 x SMA_12(1 when C > C(t-1), else 0) | 12 | 12 | 0 to 100 | YES |
| S35 | vidya.cmo_pct | momentum | abs(G - L) / (G + L), G and L the SMA_14 of the gains and of the losses | 14 | 14 | 0 to 1 | YES |
| S36 | aroon.aroon_up | trend | 100 x (1 - k / 25), k = candles since the highest H of the last 26 (the newest on a tie) | 25 | 26 | 0 to 100 | YES |
| S37 | aroon.aroon_down | trend | 100 x (1 - k / 25), k = candles since the lowest L of the last 26 (the newest on a tie) | 25 | 26 | 0 to 100 | YES |
| S38 | aroon.value | trend | S36 - S37 | 25 | 26 | -100 to 100 | YES |
| S39 | dm.pos | trend | EMA_14(+DM), +DM = H - H(t-1) when it is above 0 and above L(t-1) - L, else 0 | 14 | 14 | USDT | YES |
| S40 | dm.neg | trend | EMA_14(-DM), -DM = L(t-1) - L when it is above 0 and above H - H(t-1), else 0 | 14 | 14 | USDT | YES |
| S41 | er.value | trend | abs(C - C(t-9)) / the sum of the last 10 abs(C - C(t-1)) | 10 | 10 | 0 to 1 | YES |
| S42 | vhf.value | trend | (max C - min C of the last 28) / 28 / SMA_28(abs(C - C(t-1))) | 28 | 28 | ratio | YES |
| S43 | linreg.slope | trend | a of the line of S10 | 20 | 20 | USDT a minute | YES |
| S44 | linreg.R2 | trend | 1 - sum of the squared residuals / sum((C - mean C)^2) over the 20 | 20 | 20 | up to 1 | YES |
| S45 | linreg.cfo | trend | 100 x (S10 - C) / C | 20 | 20 | percent | YES |
| S46 | archer.long_run | trend | 1 when EMA_5(C) rose over the last 5 candles and EMA_10(C) moved either way over them, else 0 | 5, 10, 5 | 15 | 0 or 1 | NO |
| S47 | archer.short_run | trend | 1 when EMA_5(C) fell over the last 5 candles and EMA_10(C) moved either way over them, else 0 | 5, 10, 5 | 15 | 0 or 1 | NO |
| S48 | atr.value | volatility | SMA_14(TR), TR = max(H, C(t-1)) - min(L, C(t-1)), H - L at the chain's first candle | 14 | 14 | USDT | YES |
| S49 | rvi.value | volatility | 100 x EMA_10(s on up closes) / (EMA_10(s on up closes) + EMA_10(s on down closes)), s = the sample sd of the last 10 C (0 into both on an unchanged close) | 10 | 19 | 0 to 100 | YES |
| S50 | vr.value | volatility | ATR_30 / ATR_10 (simple averages of TR) | 10, 30 | 30 | ratio | YES |
| S51 | kp.value | volatility | (C - S16) / ((S15 - S17) / 2) | 20, 2 | 20 | half-widths | YES |
| S52 | obv.value | volume | the sum over the last 1,440 candles of +V when C > O, -V when C < O, else 0 (O5 A) | 1,440 | 1,440 | coins | YES |
| S53 | kvo.value | volume | EMA_13(EMA_34(sV) - EMA_55(sV)), sV = +V when TP rose, -V when it fell, else 0; the signal EMA fed from the 55th candle | 34, 55, 13 | 67 | coins | YES |
| S54 | pressure.value | volume | ((C - L) - (H - C)) / ATR_20 x V / EMA_20(V), ATR_20 here the EMA_20 of TR | 20 | 20 | number | YES |
| S55 | pressure.value_cumulative | volume | the sum of S54 over the last 1,440 candles, an empty S54 adding nothing (O5 A); valued once each S54 of the window is past its own Need (rule 8, edition 3) | 1,440 | 1,459 | number | YES |
| S56 | swings.direction | swings | +1 from a swing-high candle on, -1 from a swing-low candle on (rule 10) | 5 | swing | +1 or -1 | NO |
| S57 | swings.changed | swings | 1 in the candle the direction flips, else 0 | 5 | 1 | 0 or 1 | NO |
| S58 | swings.high_price | swings | H of the last swing-high candle | 5 | swing | USDT | NO |
| S59 | swings.low_price | swings | L of the last swing-low candle | 5 | swing | USDT | NO |
| S60 | swings.length | swings | S58 - S59 | 5 | swing | USDT | YES |
| S61 | swings.duration | swings | S63 when the direction is +1, S62 when -1 | 5 | swing | minutes | YES |
| S62 | swings.since_high | swings | candles since the last swing-high candle | 5 | swing | minutes | YES |
| S63 | swings.since_low | swings | candles since the last swing-low candle | 5 | swing | minutes | YES |
| S64 | sma.value.w60 | key level | SMA_60(C) | 60 | 60 | USDT | NO |
| S65 | sma.value.w240 | key level | SMA_240(C) | 240 | 240 | USDT | NO |
| S66 | sma.value.w1440 | key level | SMA_1440(C) | 1,440 | 1,440 | USDT | NO |
| S67 | bb.upper.w60 | key level | SMA_60(TP) + 2 x sd_60(TP) | 60, 2 | 60 | USDT | NO |
| S68 | bb.middle.w60 | key level | SMA_60(TP) | 60 | 60 | USDT | NO |
| S69 | bb.lower.w60 | key level | SMA_60(TP) - 2 x sd_60(TP) | 60, 2 | 60 | USDT | NO |
| S70 | bb.upper.w240 | key level | SMA_240(TP) + 2 x sd_240(TP) | 240, 2 | 240 | USDT | NO |
| S71 | bb.middle.w240 | key level | SMA_240(TP) | 240 | 240 | USDT | NO |
| S72 | bb.lower.w240 | key level | SMA_240(TP) - 2 x sd_240(TP) | 240, 2 | 240 | USDT | NO |
| S73 | bb.upper.w1440 | key level | SMA_1440(TP) + 2 x sd_1440(TP) | 1,440, 2 | 1,440 | USDT | NO |
| S74 | bb.middle.w1440 | key level | SMA_1440(TP) | 1,440 | 1,440 | USDT | NO |
| S75 | bb.lower.w1440 | key level | SMA_1440(TP) - 2 x sd_1440(TP) | 1,440, 2 | 1,440 | USDT | NO |
| S76 | dc.upper.w60 | key level | HH_60 | 60 | 60 | USDT | NO |
| S77 | dc.middle.w60 | key level | (HH_60 + LL_60) / 2 | 60 | 60 | USDT | NO |
| S78 | dc.lower.w60 | key level | LL_60 | 60 | 60 | USDT | NO |
| S79 | dc.upper.w240 | key level | HH_240 | 240 | 240 | USDT | NO |
| S80 | dc.middle.w240 | key level | (HH_240 + LL_240) / 2 | 240 | 240 | USDT | NO |
| S81 | dc.lower.w240 | key level | LL_240 | 240 | 240 | USDT | NO |
| S82 | dc.upper.w1440 | key level | HH_1440 | 1,440 | 1,440 | USDT | NO |
| S83 | dc.middle.w1440 | key level | (HH_1440 + LL_1440) / 2 | 1,440 | 1,440 | USDT | NO |
| S84 | dc.lower.w1440 | key level | LL_1440 | 1,440 | 1,440 | USDT | NO |

Notes: left out by the owner's ruling (13:17Z): the 7 duplicates of ours (trades_n, taker_buy_volume, taker_sell_volume, open_interest, liq.long_usd, liq.short_usd, liq.n), the 5 empty (ama.alpha_fast, ama.alpha_slow, ama.alpha_diff, dm.value, spread.average) and the 2 time columns. Not among the 64 either: the 5 bar columns (the candle itself: C13 S01 to S03 publish close, high, low; the open and volume are inputs here) and the 9 data at the close (the book and the tickers: C13 S05, D1 to D4, E1, E2). spread.current: OPEN O4 (applied: left out, it needs the book). Gains and losses: C - C(t-1) when above 0, else 0; C(t-1) - C when above 0, else 0; the chain's first candle gives 0 to both (Nautilus's own start).

**The scale and the limits** (T6 of edition 3: every roster coin and minute end pooled; 17 Sep 48 coins on value_audit/packs (job 8421), 20 Jul 50 coins on the finals' own packs (job 8419); the lowest / the median / the highest, 6 significant digits; exact in work_NAU/v3/T6_SCALE_20260917_v3.tsv 814aad77ea55467d and T6_SCALE_20260720_v3.tsv 7be263eb51c594a3; 21 Jul in T6_SCALE_20260721_v3.tsv b886a4f56a0a81e4). A price setting pools coins from 0.0016 to 77,000 USDT: read it per coin. Empty values: 17 Sep none (edition 2: WLFI WARMUP at 00:00 to 00:08 on the 9 settings of 1,440 candles, after 10 empty candles on 16 Sep: the chain from D-2 fills them); 20 Jul C13's THIN_FEED at 16 coin-minutes and 3 NO_MOVE of S41 (edition 2's WARMUP gone); 21 Jul only NO_MOVE (S35 NO_MOVE 2; S41 NO_MOVE 14).

| Setting | Name | 17 Sep | 20 Jul | Empty (17 Sep; 20 Jul) |
|---|---|---|---|---|
| S01 | sma.value | 0.00339346 / 1.50185 / 76,935.3 | 0.0019187 / 0.73669 / 65,641.6 | none; THIN_FEED 16 |
| S02 | ema.value | 0.00339426 / 1.50249 / 76,900.1 | 0.00191892 / 0.736463 / 65,636.6 | none; THIN_FEED 16 |
| S03 | wma.value | 0.00339252 / 1.5017 / 76,949.2 | 0.00191658 / 0.736798 / 65,659.4 | none; THIN_FEED 16 |
| S04 | dema.value | 0.00338955 / 1.49992 / 77,030.4 | 0.00191283 / 0.738141 / 65,711.4 | none; THIN_FEED 16 |
| S05 | hma.value | 0.00338945 / 1.50024 / 76,987 | 0.00190933 / 0.737871 / 65,733.6 | none; THIN_FEED 16 |
| S06 | wilder.value | 0.00339571 / 1.50302 / 76,860.4 | 0.00192105 / 0.736261 / 65,615.8 | none; THIN_FEED 16 |
| S07 | ama.value | 0.00339661 / 1.50271 / 76,887.2 | 0.00191645 / 0.736573 / 65,667.3 | none; THIN_FEED 16 |
| S08 | vidya.value | 0.00339839 / 1.50418 / 76,794.4 | 0.00192728 / 0.735886 / 65,577.8 | none; THIN_FEED 16 |
| S09 | vwap.value | 0.00340296 / 1.51162 / 76,543.5 | 0.00198353 / 0.721994 / 64,904.4 | none; THIN_FEED 16 |
| S10 | linreg.value | 0.0033889 / 1.4999 / 77,022.5 | 0.00191026 / 0.738394 / 65,705.6 | none; THIN_FEED 16 |
| S11 | linreg.intercept | 0.00339017 / 1.50052 / 77,021.7 | 0.00190193 / 0.737759 / 65,769.1 | none; THIN_FEED 16 |
| S12 | bb.upper | 0.00339889 / 1.50402 / 77,108.1 | 0.00193014 / 0.741208 / 65,780 | none; THIN_FEED 16 |
| S13 | bb.middle | 0.00339371 / 1.50188 / 76,936.5 | 0.00191903 / 0.73669 / 65,638.3 | none; THIN_FEED 16 |
| S14 | bb.lower | 0.00338595 / 1.4991 / 76,851.5 | 0.00189904 / 0.735382 / 65,507.8 | none; THIN_FEED 16 |
| S15 | kc.upper | 0.00340162 / 1.50639 / 77,059.6 | 0.00193026 / 0.739699 / 65,744.4 | none; THIN_FEED 16 |
| S16 | kc.middle | 0.00339441 / 1.50254 / 76,902.1 | 0.00191926 / 0.736474 / 65,634.3 | none; THIN_FEED 16 |
| S17 | kc.lower | 0.0033871 / 1.49856 / 76,779.3 | 0.00190671 / 0.735243 / 65,531.8 | none; THIN_FEED 16 |
| S18 | dc.upper | 0.0034019 / 1.505 / 77,149.8 | 0.001932 / 0.7418 / 65,788 | none; THIN_FEED 16 |
| S19 | dc.middle | 0.00339395 / 1.5015 / 76,998.2 | 0.001919 / 0.73725 / 65,661.9 | none; THIN_FEED 16 |
| S20 | dc.lower | 0.003386 / 1.498 / 76,846.7 | 0.001906 / 0.7351 / 65,535.7 | none; THIN_FEED 16 |
| S21 | ichimoku.tenkan_sen | 0.0033907 / 1.5005 / 77,008.4 | 0.001913 / 0.73755 / 65,689.9 | none; THIN_FEED 16 |
| S22 | ichimoku.kijun_sen | 0.0033961 / 1.5015 / 76,984.1 | 0.0019205 / 0.73725 / 65,661.9 | none; THIN_FEED 16 |
| S23 | ichimoku.senkou_span_a | 0.00339042 / 1.502 / 76,953.6 | 0.00191675 / 0.736575 / 65,673.7 | none; THIN_FEED 16 |
| S24 | ichimoku.senkou_span_b | 0.0033771 / 1.497 / 76,910.9 | 0.001924 / 0.73625 / 65,599.2 | none; THIN_FEED 16 |
| S25 | ichimoku.chikou_span | 0.0033868 / 1.5 / 77,072.2 | 0.001908 / 0.7379 / 65,776.8 | none; THIN_FEED 16 |
| S26 | rsi.value | 0.0408697 / 0.505071 / 0.972785 | 0.0194704 / 0.499368 / 0.974802 | none; THIN_FEED 16 |
| S27 | stoch.value_k | 0 / 50 / 100 | 0 / 50 / 100 | none; THIN_FEED 16 |
| S28 | stoch.value_d | 0 / 50 / 100 | 0 / 50.0901 / 100 | none; THIN_FEED 16 |
| S29 | cci.value | -604.323 / 5.22626 / 514.309 | -666.667 / -0.365716 / 496.454 | none; THIN_FEED 16 |
| S30 | cmo.value | -81.1242 / 1.9631 / 86.1365 | -85.4961 / 0.23173 / 82.3971 | none; THIN_FEED 16 |
| S31 | macd.value | -161.776 / 9.05507e-6 / 152.034 | -100.324 / 1.40972e-6 / 170.801 | none; THIN_FEED 16 |
| S32 | roc.value | -0.031658 / 0 / 0.0471457 | -0.0280193 / 0 / 0.0316924 | none; THIN_FEED 16 |
| S33 | bias.value | -0.025352 / 5.35131e-5 / 0.0404086 | -0.0242465 / 0 / 0.0281494 | none; THIN_FEED 16 |
| S34 | psl.value | 0 / 41.6667 / 100 | 0 / 41.6667 / 100 | none; THIN_FEED 16 |
| S35 | vidya.cmo_pct | 0 / 0.239264 / 1 | 0 / 0.230769 / 1 | none; THIN_FEED 16 |
| S36 | aroon.aroon_up | 0 / 52 / 100 | 0 / 52 / 100 | none; THIN_FEED 16 |
| S37 | aroon.aroon_down | 0 / 44 / 100 | 0 / 48 / 100 | none; THIN_FEED 16 |
| S38 | aroon.value | -100 / 20 / 100 | -100 / 12 / 100 | none; THIN_FEED 16 |
| S39 | dm.pos | 1.12221e-7 / 0.000433037 / 51.0363 | 3.8333e-8 / 0.000220176 / 63.9603 | none; THIN_FEED 16 |
| S40 | dm.neg | 7.5586e-8 / 0.000397136 / 45.1584 | 3.2246e-8 / 0.000217635 / 51.3766 | none; THIN_FEED 16 |
| S41 | er.value | 0 / 0.267857 / 1 | 0 / 0.263158 / 1 | none; NO_MOVE 3, THIN_FEED 16 |
| S42 | vhf.value | 0.110195 / 0.313253 / 0.921569 | 0.08 / 0.310638 / 0.9375 | none; THIN_FEED 16 |
| S43 | linreg.slope | -35.0143 / 3.38346e-7 / 34.1619 | -23.3814 / 1.2782e-8 / 40.1223 | none; THIN_FEED 16 |
| S44 | linreg.R2 | 0 / 0.448261 / 0.985302 | 0 / 0.421303 / 0.982974 | none; THIN_FEED 16 |
| S45 | linreg.cfo | -3.09001 / 0.00097415 / 1.81266 | -1.76252 / 0.000777137 / 2.17164 | none; THIN_FEED 16 |
| S46 | archer.long_run | 0 / 1 / 1 | 0 / 0 / 1 | none; THIN_FEED 16 |
| S47 | archer.short_run | 0 / 0 / 1 | 0 / 1 / 1 | none; THIN_FEED 16 |
| S48 | atr.value | 1.90714e-6 / 0.002 / 113.871 | 1.64286e-6 / 0.00108571 / 116.364 | none; THIN_FEED 16 |
| S49 | rvi.value | 0.597559 / 49.7773 / 99.1273 | 1.15787 / 50.7991 / 98.9805 | none; THIN_FEED 16 |
| S50 | vr.value | 0.394651 / 1.01754 / 4.9 | 0.419355 / 1.02632 / 4.83333 | none; THIN_FEED 16 |
| S51 | kp.value | -4.01285 / 0.0398977 / 5.08637 | -4.17223 / 0.0031852 / 4.50402 | none; THIN_FEED 16 |
| S52 | obv.value | -3.13924e+9 / 39,339.3 / 7.09812e+9 | -1.70198e+9 / -25,259.1 / 1.09747e+10 | none; THIN_FEED 16 |
| S53 | kvo.value | -1.28833e+7 / -1.83795 / 1.6695e+7 | -2.39202e+7 / -0.335627 / 2.00838e+7 | none; THIN_FEED 16 |
| S54 | pressure.value | -36.304 / 0 / 42.9425 | -39.2871 / 0 / 45.9942 | none; THIN_FEED 16 |
| S55 | pressure.value_cumulative | -145.071 / 30.2858 / 238.135 | -501.816 / 4.79014 / 323.653 | none; THIN_FEED 16 |
| S56 | swings.direction | -1 / 1 / 1 | -1 / -1 / 1 | none; THIN_FEED 16 |
| S57 | swings.changed | 0 / 0 / 1 | 0 / 0 / 1 | none; THIN_FEED 16 |
| S58 | swings.high_price | 0.0033961 / 1.502 / 77,149.8 | 0.001918 / 0.7412 / 65,788 | none; THIN_FEED 16 |
| S59 | swings.low_price | 0.003386 / 1.498 / 76,905.5 | 0.001906 / 0.736 / 65,629.8 | none; THIN_FEED 16 |
| S60 | swings.length | 2.7e-6 / 0.0066 / 982.3 | -0.04 / 0.0035 / 908 | none; THIN_FEED 16 |
| S61 | swings.duration | 1 / 6 / 59 | 1 / 6 / 55 | none; THIN_FEED 16 |
| S62 | swings.since_high | 0 / 2 / 53 | 0 / 2 / 45 | none; THIN_FEED 16 |
| S63 | swings.since_low | 0 / 3 / 59 | 0 / 2 / 55 | none; THIN_FEED 16 |
| S64 | sma.value.w60 | 0.0033916 / 1.50393 / 76,834.8 | 0.00192823 / 0.735912 / 65,542.5 | none; THIN_FEED 16 |
| S65 | sma.value.w240 | 0.0033791 / 1.49785 / 76,670.9 | 0.0019082 / 0.73412 / 65,392.9 | none; THIN_FEED 16 |
| S66 | sma.value.w1440 | 0.00336146 / 1.49457 / 76,487 | 0.00170536 / 0.731235 / 64,757.5 | none; THIN_FEED 16 |
| S67 | bb.upper.w60 | 0.00341332 / 1.50756 / 77,236.9 | 0.00194688 / 0.741638 / 65,828.4 | none; THIN_FEED 16 |
| S68 | bb.middle.w60 | 0.00339134 / 1.50388 / 76,835.4 | 0.00192831 / 0.735899 / 65,542.3 | none; THIN_FEED 16 |
| S69 | bb.lower.w60 | 0.00334569 / 1.48486 / 76,646.6 | 0.00189528 / 0.7344 / 65,374.7 | none; THIN_FEED 16 |
| S70 | bb.upper.w240 | 0.00341336 / 1.51472 / 77,077 | 0.00197185 / 0.740584 / 66,057.9 | none; THIN_FEED 16 |
| S71 | bb.middle.w240 | 0.00337911 / 1.49785 / 76,670.9 | 0.00190773 / 0.734107 / 65,393.4 | none; THIN_FEED 16 |
| S72 | bb.lower.w240 | 0.00333911 / 1.48017 / 76,464.9 | 0.00178629 / 0.730398 / 65,069.3 | none; THIN_FEED 16 |
| S73 | bb.upper.w1440 | 0.00340905 / 1.51365 / 76,987.1 | 0.00190133 / 0.755144 / 65,710.8 | none; THIN_FEED 16 |
| S74 | bb.middle.w1440 | 0.00336147 / 1.49463 / 76,487.2 | 0.00170524 / 0.731244 / 64,757.5 | none; THIN_FEED 16 |
| S75 | bb.lower.w1440 | 0.00328294 / 1.4675 / 76,129.6 | 0.0014684 / 0.705189 / 64,312.2 | none; THIN_FEED 16 |
| S76 | dc.upper.w60 | 0.0034185 / 1.508 / 77,149.8 | 0.00195 / 0.742 / 65,788 | none; THIN_FEED 16 |
| S77 | dc.middle.w60 | 0.00338275 / 1.503 / 76,883.9 | 0.001928 / 0.73595 / 65,552.6 | none; THIN_FEED 16 |
| S78 | dc.lower.w60 | 0.003347 / 1.484 / 76,618 | 0.001906 / 0.734 / 65,333.9 | none; THIN_FEED 16 |
| S79 | dc.upper.w240 | 0.0034185 / 1.523 / 77,149.8 | 0.001974 / 0.742 / 65,788 | none; THIN_FEED 16 |
| S80 | dc.middle.w240 | 0.00338275 / 1.503 / 76,683.9 | 0.0018975 / 0.7345 / 65,399.7 | none; THIN_FEED 16 |
| S81 | dc.lower.w240 | 0.003347 / 1.483 / 76,423.8 | 0.001774 / 0.7304 / 65,030.2 | none; THIN_FEED 16 |
| S82 | dc.upper.w1440 | 0.0034227 / 1.523 / 77,149.8 | 0.002021 / 0.7543 / 65,788 | none; THIN_FEED 16 |
| S83 | dc.middle.w1440 | 0.00335425 / 1.4945 / 76,562.4 | 0.00183 / 0.7319 / 64,762.1 | none; THIN_FEED 16 |
| S84 | dc.lower.w1440 | 0.0032858 / 1.466 / 75,975 | 0.001639 / 0.7095 / 64,259.5 | none; THIN_FEED 16 |

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From, read through | Days read |
|---|---|---|
| the candle of each roster coin at each minute end t: C13's reason (NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT), close, high, low, no trade, known_at and flags | prod_C13_v2.py's Coin and trades_at(t), imported, never copied (its trades part only: no book is read), on the packs of prod_reader_trades_v1.py, with the alive and thin rules of prod_reader_liquidations_v7.py | the minute ends of D-2 (C13's Coin of D-2: trades of D-3 and D-2, thin of D-4 to D-2), of D-1 (Coin of D-1: trades of D-2 and D-1, thin of D-3 to D-1) and of D (Coin of D: trades of D-1 and D, thin of D-2 to D) (edition 3, rule 13) |
| the open and the volume of the same window | the same Coin's trade rows (the reader's pack: the price and the dollars of each row; amount = dollars / price, exact) | as above |
| roster | knowledge/roster/ROSTER_<monday>.csv, through C13 | the week of D, read for D-2's and D-1's minutes too |
| the moment e | given by the caller (a fire second) | |

No producer publishes a minute's open or volume (C13 gives close, high, low; B1 dollars by taker side; B3 counts), so NAUTILUS reads the trade rows through C13's own window code instead of C13's built rows (C10 edition 2 reads C13's built parts: it needs no open or volume). Store: the Expansion disk; the packs as the readers' (17 Sep: value_audit/packs; 13 Jun to 21 Jul: judge_scratch/packs_l0b through VOLAT_PACKS). A real day runs on the runner, one coin per worker.

**Outputs**, per setting and per roster coin: a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names: a decimal rounded once to 12 decimal places, an integer (S46, S47, S56, S57, S61 to S63), or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | NAUTILUS, C13, their readers and the stamper, each with sha16 |
| source | every file C13's Coin read, each with sha16 |
| as_of | e |
| known_at | the latest known_at of the candles stepped up to e (C13's known_at of each: the latest arrival among its window's trades; a no-trade candle, the carried trade's arrival); empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because the candle at e is (C13's TRADES_HOLE or THIN_FEED) |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, every setting from the chain stepped once more with the candle of the 60 s ending at the fire (<setting>.fire_second_off); at() only.
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, WARMUP, NO_RANGE, NO_MOVE, NO_VOLUME, NO_SWING.
- Flags: DUPLICATE_ROW, NO_RATE_BASE.

C13's reasons and flags pass through with C13's meaning. WARMUP, NO_RANGE (C8's word), NO_MOVE, NO_VOLUME and NO_SWING are new: where they stand, Nautilus writes a number (0, 1, the last value, minus infinity) that is not the formula's.

Rows: day(D) gives one row per setting, coin and minute end (84 x 1,440 per coin); at(e, coin) gives one row per setting and one per variant.

## 3. Where the information comes from, and how it is processed

**Source.** The trades (SOURCE_SPEC_trades_V1.md): one row per trade of Binance's trade channel; timestamp = the trade time (exchange, microseconds), local_timestamp = the arrival; price and amount exact as the file writes them. They reach NAUTILUS only through C13's Coin (CARD_C13_V3.md rules 1 to 8, 15, 17) and the readers it uses. The formulas: NautilusTrader 1.231.0 as installed (files and lines per column in NAUTILUS_METRICS_V1.tsv), in the scout's recomputation nautilus_formulas_v1.py (proven equal to Nautilus's run on 87 of 87 columns, ATOM 17 Sep).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The candle at a minute end t: C13's trade window of t, the rows stamped after t - 60 s and up to t (exchange time) and received by t [the owner 13:22Z: our clock; C13 rule 1; A1 rule 1, R1]. Its reason, close, high, low, no trade, known_at and flags are C13's trades_at(t) [C13 rules 1 to 8].
2. The open: the price of the window's first good row in C13's order (the stamp, then D-1's file before D's, then the line) [C13 rule 3, its first row]; the volume: the sum of the amounts of the window's good rows, a repeated row counting each time [A1 rule 10; B1 rule 17]; a row's amount = its dollars / its price, exact. A no-trade candle (C13 no trade 1): open = high = low = close = the carried price, volume 0 [C13 rule 5; Nautilus's bar of a minute with no trade].
3. The chain of a coin: its candles at the minute ends of D-2, D-1 and D, oldest first; it begins at the first minute end of D-2 whose candle has a value (edition 3; edition 2: D-1); a candle with an empty reason is skipped (the chain does not step; every value at that minute end is empty with its reason, stale as C13's); the periods count candles stepped [the JUDGE's prompt: feed D-1 first; HCK2's O6 A: from D-2; C10 rules 1 and 3; OPEN T2].
4. Each indicator starts at the chain's first candle with Nautilus 1.231.0's own start: an EMA at its first input, an SMA averaging the inputs it has, the first candle's change 0 (gains, losses, +DM, -DM, psl's up count), TR = H - L, kvo's previous TP 0 [NAUTILUS_METRICS_V1.md, the warm-up rule; nautilus_formulas_v1.py; OPEN T4].
5. The formulas: the settings table of part 1, each Nautilus's update as nautilus_formulas_v1.py recomputes it (its class per family), changed only by rules 8 to 12 and OPEN O3, O5, O7.
6. Arithmetic: exact, Python Decimal at 40 digits from the readers' integer prices and amounts (TP and every quotient at 40 digits, a square root at 40 digits); the state carried unrounded; each value rounded once to 12 decimal places, half up, a tie away from zero [C8 O1; C10 rule 14; OPEN T1]. S46, S47, S56, S57 are 0, 1, +1 or -1; S61 to S63 counts of candles.
7. S09 vwap: its two sums restart at the candle of 00:00 of D, the first whose minute end is in D [Nautilus volume.pyx 146-204: the bar whose close starts the UTC day].
8. Need: a value is empty WARMUP while the chain has stepped fewer candles than its Need: Nautilus's initialized count (the SMA family averages fewer than n, the EMA family has had fewer than n inputs), and for S23, S24, S25, S28, S46, S47, S49, S53 and S55 the candles their formulas' windows need; S55's 1,459 (edition 3) makes each of its 1,440 S54 values past S54's own Need of 20 [the scout's warm-up rule; HCK2's O6 A].
9. A denominator of 0 makes the value empty with a reason, never Nautilus's placeholder: NO_RANGE when a range or a width is 0 (S27: HH_14 = LL_14; S28: the 3 ranges sum to 0; S29: the mean deviation 0; S44: the 20 closes equal; S50: ATR_10 = 0; S51: ATR_20 = 0; S54: its ATR_20 = 0); NO_MOVE when nothing moved (S26, S30, S35: G + L = 0; S41: the path 0; S42: SMA_28 of the changes 0; S49: both EMAs 0); NO_VOLUME (S09: the volume sum 0; S54: EMA_20(V) = 0, checked after NO_RANGE). Inside a chain an empty value counts as Nautilus counts it: S41 gives S07 its ER as 0, S35 gives S08 k = 0 (no step), an empty S54 adds nothing to S55 [OPEN T3].
10. Swings, period 5: a swing-high candle has H = HH_5 (this candle among the last 5) and L above LL_5; a swing-low candle has L = LL_5 and H below HH_5; a candle that is both or neither changes only the counts. The direction is +1 from a swing-high candle, -1 from a swing-low candle; S57 is 1 at the candle that flips it, else 0, from the first candle. S56, S58 to S63 are empty NO_SWING until the chain has had a swing-high candle and a swing-low candle; S60 and S61 are computed from that candle on [Nautilus trend.pyx 832-897; it computes them one candle later, at the chain's start only].
11. S52 and S55: over the last 1,440 candles stepped [OPEN O5 A]. S03: weights 1 to 20 [OPEN O3 A]. S08: V starts at the close of the 14th candle and steps from the 15th [OPEN O7 A].
12. Two settings with the same formula on the same candles give the same value (S13 and S68 differ only by the window; S38 is S36 - S37 of the same candle; S60 is S58 - S59).
13. The day call: every setting at each of the 1,440 minute ends of D, each coin's chain from 00:00 of D-2 (edition 3; from 00:00 of D-1, edition 2 left S55's window at the first 18 minute ends of D with S54 values still in their warm-up) [HCK2's O6 A; the owner's go 14:0xZ].
14. At a fire e: every setting gives the last full minute (the chain through the last minute end at or before e); beside, switched off, the chain through the last minute end strictly before e, stepped once more with the candle of the 60 s ending at e (C13's window at e, its open and volume): at a fire exactly at a minute end the two are the same [C10 rule 17; A1 rule 12].
15. A value's flags are those of the candle at e (DUPLICATE_ROW:<coin>, NO_RATE_BASE:<coin>); an empty value carries none [C10 rule 15; A1 O8].
16. known_at: the latest known_at of the candles stepped up to e; an empty value: e [C10 rule 15; A1 S4].
17. The coins: the roster of D's week, read for D-2's and D-1's minutes too, by their Binance symbols; without a roster every value is empty NO_ROSTER; a changed file stops the run and nothing is written [C13 rules 15, 17; C10 rule 18].
18. The empty order at e: the candle's reason (NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT); then WARMUP; then NO_SWING; then NO_RANGE, NO_MOVE, NO_VOLUME [C10 rule 15].

**OPEN choices, technical** (the recommended one first, applied; the JUDGE rules):
- T1 Arithmetic. A (applied): exact Decimal, rounded once to 12 decimal places (the house rule, C8 and C10): T3 can then be 0 differences. B: float64 as Nautilus: the last digits differ between two correct codes.
- T2 An empty candle. A (applied): skipped (C10 rule 1): an empty C13 window is a feed hole or a thin feed, never a price (the trades spec: 81 s is the longest quiet silence on 5 days). B: Nautilus's flat bar at the last close with volume 0: a price invented across a hole.
- T3 A denominator of 0. A (applied): empty with its reason (empty is never 0). B: Nautilus's number (0, 1, the value before, minus infinity), which reads as a real value.
- T4 The chain's first candle. A (applied): Nautilus's own start (rule 4), so the cross-check against the scout's run holds from its first minute. B: no change at the first candle. Both give the same values in D except through S07 and S08 (limits, part 6).

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_Q1_v2.py (ed3fdffe3f368d16, read only: its docstring), read through C13's Coin (D-2, D-1 and D: edition 3) and then NAUTILUS; EDGES_NAUTILUS_V2.tsv (6dc7a051710644e4) holds the same rows as data (an answer "empty X" there is EMPTY:X). Roster BTC and ETH, m = 12:00 of 21 Aug 2026 (D), the answer for BTC, unless said otherwise. The background (plant_Q1_v2): one trade every whole second of D-2, D-1 and D at 100, amount 1, received 50 ms after its stamp. So a minute's candle holds the 59 trades stamped 1 to 59 s into it (the trade stamped exactly at the minute end arrives after it: in no window, rule 1): open = high = low = close = 100, volume 59, and the chain at m has 3,600 candles by rule 3 (00:01 of D-2 to m: the candle of 00:00 of D-2 reads the trades of D-3, which no plant has; edition 2: 2,161, from 00:00 of D-1). "The candle k minutes before m at p" plants px over its 59 stamps; a band candle (band and px over its stamps) opens at the band's top, has its high and low at the band's edges and closes at the px level. A value is written with its trailing zeros dropped. Every answer was derived from parts 1 and 3 in exact arithmetic (Decimal at 60 digits), in a scratch computation that is not kept; the reading of step 3 (oracle_NAUTILUS_v1.py) recomputes every answer apart from it and from the producer.

The shared cases (N): N1 one case per input reason (N1a to N1e); ALL_COINS_EMPTY and the market do not apply (NAUTILUS has no market setting; N7 shows another coin's empty input leaves BTC unchanged); N2 the input 0 (a minute with no trade, volume 0); N3 no floor in dollars: the cut of rule 9 (a range exactly 0, and the smallest above it); N4 a window across 00:00; N5 the read at a fire; N6 too little history; N8 an input received after e. The own cases (E): the formulas (E1 to E10), every window edge of the checklist (E11 to E24: the oldest point inside, the next one outside), the skip, the vwap restart, the fires, a changed file, the day call, the swings' start, and every Need floor at Need - 1 and Need (E50 to E85).

| Case | Edge | Planted | Answer |
|---|---|---|---|
| N1a | input empty: NO_FILE (BTC trades file of D missing) | roster:BTC,ETH; trades:BTC:none:D | S01 to S84 empty NO_FILE; stamps S01:stale=false |
| N1b | input empty: TRADES_HOLE (BTC trades stop at -61 s) | roster:BTC,ETH; trades:BTC:stop:-61 | S01 to S84 empty TRADES_HOLE; stamps S01:known_at=0,stale=true |
| N1c | input empty: THIN_FEED (BTC thin) | roster:BTC,ETH; trades:BTC:thin | S01 to S84 empty THIN_FEED; stamps S01:stale=true |
| N1d | input empty: BAD_INPUT (a BTC trade of unknown side at -30 s) | roster:BTC,ETH; trade:x1:BTC:-30:unknown:100:1 | S01 to S84 empty BAD_INPUT |
| N1e | input empty: NO_ROSTER | roster:none | S01 to S84 empty NO_ROSTER |
| N2 | the input 0: no trade in the minute of m (volume 0, price carried 100) after a band minute (open 101, high 101, low 99, close 100.5) | roster:BTC,ETH; px:BTC:-119:-61:100.5; band:BTC:-119:-61:99:101; trades:BTC:gap:-60:1 | S01 100.025; S09 100.000231481481; S48 0.178571428571; S52 -59; S53 0.318651603499; S54 0; S55 5.25 |
| N3a | a range exactly 0: every candle at 100 | roster:BTC,ETH | S27 empty NO_RANGE; S29 empty NO_RANGE; S50 to S51 empty NO_RANGE |
| N3b | the smallest range above 0: one trade at 100.1 at -30 s | roster:BTC,ETH; trade:x1:BTC:-30:buy:100.1:1 | S27 0; S29 666.666666666667; S50 0.333333333333; S51 -0.31746031746; S44 empty NO_RANGE |
| N4 | a window across 00:00 (m 00:05): the candles of 23:46 of D-1 to 00:00 of D at 90 | m:00:05; roster:BTC,ETH; px:BTC:-1199:-301:90 | S01 92.5; S09 98.333333333333; S13 92.5; S18 100; S19 95; S20 90 |
| N5a | the read at a fire 30 s after m: trades at 110 from +1 s to +30 s (read at fire+30) | roster:BTC,ETH; px:BTC:1:30:110 | S01 to S25 100; S26 empty NO_MOVE; S27 to S29 empty NO_RANGE; S30 empty NO_MOVE; S31 to S34 0; S35 empty NO_MOVE; S36 to S37 100; S38 to S40 0; S41 to S42 empty NO_MOVE; S43 0; S44 empty NO_RANGE; S45 to S48 0; S49 empty NO_MOVE; S50 to S51 empty NO_RANGE; S52 to S53 0; S54 empty NO_RANGE; S55 0; S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; S64 to S84 100; beside (fire_second_off): S01 100.5; S02 to S03 100.952380952381; S04 101.814058956916; S05 101.073593073593; S06 100.714285714286; S07 104.444444444444; S08 101.333333333333; S09 100.009233610342; S10 101.857142857143; S11 99; S12 103.23926596236; S13 100.333333333333; S14 97.427400704306; S15 101.634920634921; S16 100.634920634921; S17 99.634920634921; S18 110; S19 105; S20 100; S21 to S22 105; S23 to S25 100; S26 1; S27 to S28 100; S29 666.666666666667; S30 100; S31 0.797720797721; S32 0.1; S33 0.094527363184; S34 8.333333333333; S35 1; S36 to S37 100; S38 0; S39 1.333333333333; S40 0; S41 to S42 1; S43 to S44 0.142857142857; S45 -7.402597402597; S46 1; S47 0; S48 0.714285714286; S49 100; S50 0.333333333333; S51 9.365079365079; S52 59; S53 0.180612244898; S54 to S55 10.5; S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; S64 100.166666666667; S65 100.041666666667; S66 100.006944444444; S67 101.818032388415; S68 100.111111111111; S69 98.404189833807; S70 100.886645824097; S71 100.027777777778; S72 99.168909731459; S73 100.355871791452; S74 100.00462962963; S75 99.653387467808; S76 110; S77 105; S78 100; S79 110; S80 105; S81 100; S82 110; S83 105; S84 100 |
| N5b | a fire exactly at m: the two reads are the same (read at fire+0) | roster:BTC,ETH; px:BTC:-59:-1:110 | S01 100.5; S26 1; S41 1; beside (fire_second_off): S01 100.5; S26 1; S41 1 |
| N6 | too little history: BTC trades files of D-2 and D-1 missing (the chain from 00:01 of D, no thin base) | roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S01 100; S52 empty WARMUP; S55 empty WARMUP; S65 100; S66 empty WARMUP; S73 to S75 empty WARMUP; S82 to S84 empty WARMUP; flags NO_RATE_BASE:BTC on each valued answer |
| N7 | another coin empty (ETH trades stop at -61 s): BTC unchanged | roster:BTC,ETH; trades:ETH:stop:-61 | S01 100; S18 100 |
| N8 | a trade received after m: at -10 s, price 120, received at +5 s; read at a fire 30 s after m (read at fire+30) | roster:BTC,ETH; trade:x1:BTC:-10:buy:120:1:5 | S01 100; S09 100; S18 100; S52 0; beside (fire_second_off): S01 100; S09 100.009389891781; S18 120; S52 0 |
| E1 | flat: every candle at 100 | roster:BTC,ETH | S01 to S25 100; S26 empty NO_MOVE; S27 to S29 empty NO_RANGE; S30 empty NO_MOVE; S31 to S34 0; S35 empty NO_MOVE; S36 to S37 100; S38 to S40 0; S41 to S42 empty NO_MOVE; S43 0; S44 empty NO_RANGE; S45 to S48 0; S49 empty NO_MOVE; S50 to S51 empty NO_RANGE; S52 to S53 0; S54 empty NO_RANGE; S55 0; S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; S64 to S84 100; stamps S01:known_at=-0.95,stale=false |
| E2 | a step up: the candle of m at 110 | roster:BTC,ETH; px:BTC:-59:-1:110 | S01 100.5; S02 to S03 100.952380952381; S04 101.814058956916; S05 101.073593073593; S06 100.714285714286; S07 104.444444444444; S08 101.333333333333; S09 100.01386962552; S10 101.857142857143; S11 99; S12 104.858898943541; S13 100.5; S14 96.141101056459; S15 101.952380952381; S16 100.952380952381; S17 99.952380952381; S18 110; S19 105; S20 100; S21 to S22 105; S23 to S25 100; S26 1; S27 to S28 100; S29 666.666666666667; S30 100; S31 0.797720797721; S32 0.1; S33 0.094527363184; S34 8.333333333333; S35 1; S36 100; S37 96; S38 4; S39 1.333333333333; S40 0; S41 to S42 1; S43 to S44 0.142857142857; S45 -7.402597402597; S46 1; S47 0; S48 0.714285714286; S49 100; S50 0.333333333333; S51 9.047619047619; S52 0; S53 0.180612244898; S54 to S55 0; S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; S64 100.166666666667; S65 100.041666666667; S66 100.006944444444; S67 102.727048582623; S68 100.166666666667; S69 97.60628475071; S70 101.329968736145; S71 100.041666666667; S72 98.753364597188; S73 100.533807687178; S74 100.006944444444; S75 99.480081201711; S76 110; S77 105; S78 100; S79 110; S80 105; S81 100; S82 110; S83 105; S84 100 |
| E3 | a step down: the candle of m at 90 | roster:BTC,ETH; px:BTC:-59:-1:90 | S01 99.5; S02 to S03 99.047619047619; S04 98.185941043084; S05 98.926406926407; S06 99.285714285714; S07 95.555555555556; S08 98.666666666667; S09 99.98613037448; S10 98.142857142857; S11 101; S12 103.858898943541; S13 99.5; S14 95.141101056459; S15 100.047619047619; S16 99.047619047619; S17 98.047619047619; S18 100; S19 95; S20 90; S21 to S22 95; S23 to S25 100; S26 to S28 0; S29 -666.666666666667; S30 -100; S31 -0.797720797721; S32 -0.1; S33 -0.095477386935; S34 0; S35 1; S36 96; S37 100; S38 -4; S39 0; S40 1.333333333333; S41 to S42 1; S43 -0.142857142857; S44 0.142857142857; S45 9.047619047619; S46 0; S47 1; S48 0.714285714286; S49 0; S50 0.333333333333; S51 -9.047619047619; S52 0; S53 -0.180612244898; S54 to S55 0; S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; S64 99.833333333333; S65 99.958333333333; S66 99.993055555556; S67 102.39371524929; S68 99.833333333333; S69 97.272951417377; S70 101.246635402812; S71 99.958333333333; S72 98.670031263855; S73 100.519918798289; S74 99.993055555556; S75 99.466192312822; S76 100; S77 95; S78 90; S79 100; S80 95; S81 90; S82 100; S83 95; S84 90 |
| E4 | a ramp: the 30 candles up to m at 101 to 130 | roster:BTC,ETH; px:BTC:-1799:-1741:101; px:BTC:-1739:-1681:102; px:BTC:-1679:-1621:103; px:BTC:-1619:-1561:104; px:BTC:-1559:-1501:105; px:BTC:-1499:-1441:106; px:BTC:-1439:-1381:107; px:BTC:-1379:-1321:108; px:BTC:-1319:-1261:109; px:BTC:-1259:-1201:110; px:BTC:-1199:-1141:111; px:BTC:-1139:-1081:112; px:BTC:-1079:-1021:113; px:BTC:-1019:-961:114; px:BTC:-959:-901:115; px:BTC:-899:-841:116; px:BTC:-839:-781:117; px:BTC:-779:-721:118; px:BTC:-719:-661:119; px:BTC:-659:-601:120; px:BTC:-599:-541:121; px:BTC:-539:-481:122; px:BTC:-479:-421:123; px:BTC:-419:-361:124; px:BTC:-359:-301:125; px:BTC:-299:-241:126; px:BTC:-239:-181:127; px:BTC:-179:-121:128; px:BTC:-119:-61:129; px:BTC:-59:-1:130 | S01 120.5; S02 120.971794411046; S03 123.666666666667; S04 128.652015968441; S05 129.333333333333; S06 118.407352377626; S07 128.281040777594; S08 123.588812921044; S09 100.644937586685; S10 130; S11 110; S12 132.032562594671; S13 120.5; S14 108.967437405329; S15 122.971794411046; S16 120.971794411046; S17 118.971794411046; S18 130; S19 120.5; S20 111; S21 126; S22 117.5; S23 to S24 102; S25 104; S26 1; S27 to S28 100; S29 126.666666666667; S30 100; S31 5.794413828644; S32 0.074380165289; S33 0.078838174274; S34 100; S35 1; S36 100; S37 0; S38 100; S39 0.986336473686; S40 0; S41 0.9; S42 0.964285714286; S43 to S44 1; S45 0; S46 1; S47 0; S48 1; S49 100; S50 1; S51 4.514102794477; S52 0; S53 9.775476025769; S54 to S55 0; S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; S64 107.75; S65 101.9375; S66 100.322916666667; S67 127.500527419118; S68 107.75; S69 87.999472580882; S70 113.87767203952; S71 101.9375; S72 89.99732796048; S73 105.406890328523; S74 100.322916666667; S75 95.238943004811; S76 130; S77 115; S78 100; S79 130; S80 115; S81 100; S82 130; S83 115; S84 100 |
| E5 | open above close, and volume: the candle of m at 104 to -30 s then 101, a sell of 50 at 102 at -20 s | roster:BTC,ETH; px:BTC:-59:-30:104; px:BTC:-29:-1:101; trade:x1:BTC:-20:sell:102:50 | S09 100.00511869262; S12 100.971779788708; S13 100.1; S14 99.228220211292; S29 666.666666666667; S48 0.285714285714; S52 -109; S53 0.333673469388; S54 to S55 -13.462191934279 |
| E6 | swings: a swing-high candle at m - 11 (high 103, low 101), a band candle at m - 5 (high 99, low 97) | roster:BTC,ETH; px:BTC:-719:-661:102; band:BTC:-719:-661:101:103; px:BTC:-359:-301:98; band:BTC:-359:-301:97:99 | S56 1; S57 0; S58 100; S59 97; S60 3; S61 5; S62 1; S63 5 |
| E7 | an old extreme: a band candle at m - 10 (open 105, high 105, low 95, close 100) | roster:BTC,ETH; px:BTC:-659:-601:100; band:BTC:-659:-601:95:105 | S21 to S22 100; S27 to S28 50; S36 to S37 60; S38 0; S48 0.714285714286 |
| E8 | stoch: a range 14 candles back, flat since: K has no range, D has | roster:BTC,ETH; px:BTC:-899:-841:100; band:BTC:-899:-841:99:101 | S27 empty NO_RANGE; S28 50 |
| E9 | a repeated row: the same trade (one id) twice at -30 s at 101 | roster:BTC,ETH; trade:d1:BTC:-30:buy:101:1; trade:d1:BTC:-30:buy:101:1 | S01 100; S09 100.000477970272; S18 101; flags DUPLICATE_ROW:BTC on each valued answer |
| E10 | no volume at 00:00: no trade in the minute of 00:00 (the price carried) | m:00:00; roster:BTC,ETH; trades:BTC:gap:-60:1 | S01 100; S09 empty NO_VOLUME |
| E11 | window 20: a candle at 110 at m - 19 (the oldest inside), one at 120 at m - 20 (just outside) | roster:BTC,ETH; px:BTC:-1199:-1141:110; px:BTC:-1259:-1201:120 | S01 100.5; S03 100.047619047619; S10 99.142857142857; S11 102; S12 104.858898943541; S13 100.5; S14 96.141101056459; S18 110; S19 105; S20 100; S29 -35.087719298246; S33 -0.004975124378; S43 -0.142857142857; S44 0.142857142857; S45 -0.857142857143 |
| E12 | window 9: 110 at m - 8, 120 at m - 9 | roster:BTC,ETH; px:BTC:-539:-481:110; px:BTC:-599:-541:120 | S21 105 |
| E13 | window 26: 110 at m - 25, 120 at m - 26 | roster:BTC,ETH; px:BTC:-1559:-1501:110; px:BTC:-1619:-1561:120 | S22 105; S36 0; S37 100; S38 -100 |
| E14 | senkou B, window 52 ending 26 back: 110 at m - 77, 120 at m - 78 | roster:BTC,ETH; px:BTC:-4679:-4621:110; px:BTC:-4739:-4681:120 | S24 105 |
| E15 | senkou A, kijun ending 26 back: 110 at m - 51, 120 at m - 52 | roster:BTC,ETH; px:BTC:-3119:-3061:110; px:BTC:-3179:-3121:120 | S23 102.5 |
| E16 | chikou: 120 at m - 25, 110 at m - 26, 130 at m - 27 | roster:BTC,ETH; px:BTC:-1559:-1501:120; px:BTC:-1619:-1561:110; px:BTC:-1679:-1621:130 | S25 110 |
| E17 | window 10: 110 at m - 9, 120 at m - 10 | roster:BTC,ETH; px:BTC:-599:-541:110; px:BTC:-659:-601:120 | S07 106.536560769828; S32 -0.090909090909; S41 0.5 |
| E18 | window 12: 110 at m - 11, 120 at m - 12 | roster:BTC,ETH; px:BTC:-719:-661:110; px:BTC:-779:-721:120 | S34 0 |
| E19 | window 14: 110 at m - 13, 120 at m - 14 | roster:BTC,ETH; px:BTC:-839:-781:110; px:BTC:-899:-841:120 | S27 to S28 0; S48 1.428571428571 |
| E20 | window 28: 110 at m - 27, 120 at m - 28 | roster:BTC,ETH; px:BTC:-1679:-1621:110; px:BTC:-1739:-1681:120 | S42 0.5 |
| E21 | window 30: 110 at m - 29, 120 at m - 30 | roster:BTC,ETH; px:BTC:-1799:-1741:110; px:BTC:-1859:-1801:120 | S50 empty NO_RANGE |
| E22 | window 60: 110 at m - 59, 120 at m - 60 | roster:BTC,ETH; px:BTC:-3599:-3541:110; px:BTC:-3659:-3601:120 | S64 100.166666666667; S67 102.727048582623; S68 100.166666666667; S69 97.60628475071; S76 110; S77 105; S78 100 |
| E23 | window 240: 110 at m - 239, 120 at m - 240 | roster:BTC,ETH; px:BTC:-14399:-14341:110; px:BTC:-14459:-14401:120 | S65 100.041666666667; S70 101.329968736145; S71 100.041666666667; S72 98.753364597188; S79 110; S80 105; S81 100 |
| E24 | window 1,440: at m - 1,439 open 110 close 112, at m - 1,440 open 120 close 118 | roster:BTC,ETH; px:BTC:-86399:-86370:110; px:BTC:-86369:-86341:112; px:BTC:-86459:-86430:120; px:BTC:-86429:-86401:118 | S52 59; S55 0.804744525547; S66 100.008333333333; S73 100.604982045468; S74 100.00787037037; S75 99.410758695273; S82 112; S83 106; S84 100 |
| E25 | a skipped minute: the candle of m - 5 empty BAD_INPUT, a candle at 120 at m - 20 is then the oldest of 20 | roster:BTC,ETH; trade:x1:BTC:-330:unknown:100:1; px:BTC:-1259:-1201:120 | S01 101; S12 109.717797887081; S13 101; S18 120 |
| E26 | vwap at 00:00: D-1 at 90, the candle of 00:00 at 100 | m:00:00; roster:BTC,ETH; px:BTC:-86460:-60:90 | S01 90.5; S09 100 |
| E27 | a fire 30 s after m with trades at 90 from +1 s to +30 s (read at fire+30) | roster:BTC,ETH; px:BTC:1:30:90 | S01 to S25 100; S26 empty NO_MOVE; S27 to S29 empty NO_RANGE; S30 empty NO_MOVE; S31 to S34 0; S35 empty NO_MOVE; S36 to S37 100; S38 to S40 0; S41 to S42 empty NO_MOVE; S43 0; S44 empty NO_RANGE; S45 to S48 0; S49 empty NO_MOVE; S50 to S51 empty NO_RANGE; S52 to S53 0; S54 empty NO_RANGE; S55 0; S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; S64 to S84 100; beside (fire_second_off): S01 99.5; S02 to S03 99.047619047619; S04 98.185941043084; S05 98.926406926407; S06 99.285714285714; S07 95.555555555556; S08 98.666666666667; S09 99.990766389658; S10 98.142857142857; S11 101; S12 102.572599295694; S13 99.666666666667; S14 96.76073403764; S15 100.365079365079; S16 99.365079365079; S17 98.365079365079; S18 100; S19 95; S20 90; S21 to S22 95; S23 to S25 100; S26 to S28 0; S29 -666.666666666667; S30 -100; S31 -0.797720797721; S32 -0.1; S33 -0.095477386935; S34 0; S35 1; S36 to S37 100; S38 to S39 0; S40 1.333333333333; S41 to S42 1; S43 -0.142857142857; S44 0.142857142857; S45 9.047619047619; S46 0; S47 1; S48 0.714285714286; S49 0; S50 0.333333333333; S51 -9.365079365079; S52 -59; S53 -0.180612244898; S54 to S55 -10.5; S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; S64 99.833333333333; S65 99.958333333333; S66 99.993055555556; S67 101.595810166193; S68 99.888888888889; S69 98.181967611585; S70 100.831090268541; S71 99.972222222222; S72 99.113354175903; S73 100.346612532192; S74 99.99537037037; S75 99.644128208548; S76 100; S77 95; S78 90; S79 100; S80 95; S81 90; S82 100; S83 95; S84 90 |
| E28 | swings at a fire: the swings of E6, the fire 30 s after m with every trade from -29 s to +29 s at 101 (read at fire+30) | roster:BTC,ETH; px:BTC:-719:-661:102; band:BTC:-719:-661:101:103; px:BTC:-359:-301:98; band:BTC:-359:-301:97:99; px:BTC:-29:29:101 | S56 1; S57 0; S58 100; S59 97; S60 3; S61 5; S62 1; S63 5; beside (fire_second_off): S56 1; S57 0; S58 101; S59 97; S60 4; S61 6; S62 0; S63 6 |
| E29 | a fire 30 s after m, a band candle at m - 25 (high 105, low 95) (read at fire+30) | roster:BTC,ETH; px:BTC:-1559:-1501:100; band:BTC:-1559:-1501:95:105 | S23 to S25 100; S36 to S38 0; S22 100; beside (fire_second_off): S23 to S25 100; S36 to S37 100; S38 0; S22 100 |
| E30 | a changed file: BTC trades file of D changed after the expected list | roster:BTC,ETH; file:BTC:TR:D:changed | S01 REFUSED; S52 REFUSED |
| E31 | the day call: 1,440 rows of each setting per coin | roster:BTC,ETH; day:full | S01 rows=1440; S84 rows=1440 |
| E32 | a swing high at m with no swing low before it (D-2 and D-1 missing, m 00:30) | m:00:30; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none; px:BTC:-59:-1:102; band:BTC:-59:-1:101:103 | S56 empty NO_SWING; S57 0; S58 to S63 empty NO_SWING; flags NO_RATE_BASE:BTC on each valued answer |
| E33 | the first swing low: the swing high at m - 1, then the flat candle of m (D-2 and D-1 missing, m 00:30) | m:00:30; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none; px:BTC:-119:-61:102; band:BTC:-119:-61:101:103 | S56 -1; S57 1; S58 103; S59 100; S60 3; S61 to S62 1; S63 0; flags NO_RATE_BASE:BTC on each valued answer |
| E50 | count floor 9: 8 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:08; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S21 empty WARMUP |
| E51 | count floor 9: 9 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:09; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S21 100; flags NO_RATE_BASE:BTC on each valued answer |
| E52 | count floor 10: 9 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:09; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S07 empty WARMUP; S32 empty WARMUP; S41 empty WARMUP |
| E53 | count floor 10: 10 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:10; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S07 100; S32 0; S41 empty NO_MOVE; flags NO_RATE_BASE:BTC on each valued answer |
| E54 | count floor 12: 11 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:11; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S34 empty WARMUP |
| E55 | count floor 12: 12 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:12; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S34 0; flags NO_RATE_BASE:BTC on each valued answer |
| E56 | count floor 14: 13 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:13; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S06 empty WARMUP; S08 empty WARMUP; S26 to S27 empty WARMUP; S30 empty WARMUP; S35 empty WARMUP; S39 to S40 empty WARMUP; S48 empty WARMUP |
| E57 | count floor 14: 14 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:14; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S06 100; S08 100; S26 empty NO_MOVE; S27 empty NO_RANGE; S30 empty NO_MOVE; S35 empty NO_MOVE; S39 to S40 0; S48 0; flags NO_RATE_BASE:BTC on each valued answer |
| E58 | count floor 15: 14 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:14; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S46 to S47 empty WARMUP |
| E59 | count floor 15: 15 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:15; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S46 to S47 0; flags NO_RATE_BASE:BTC on each valued answer |
| E60 | count floor 16: 15 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:15; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S28 empty WARMUP |
| E61 | count floor 16: 16 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:16; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S28 empty NO_RANGE |
| E62 | count floor 19: 18 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:18; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S49 empty WARMUP |
| E63 | count floor 19: 19 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:19; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S49 empty NO_MOVE |
| E64 | count floor 20: 19 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:19; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S01 to S05 empty WARMUP; S10 to S20 empty WARMUP; S29 empty WARMUP; S33 empty WARMUP; S43 to S45 empty WARMUP; S51 empty WARMUP; S54 empty WARMUP |
| E65 | count floor 20: 20 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:20; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S01 to S05 100; S10 to S20 100; S29 empty NO_RANGE; S33 0; S43 0; S44 empty NO_RANGE; S45 0; S51 empty NO_RANGE; S54 empty NO_RANGE; flags NO_RATE_BASE:BTC on each valued answer |
| E66 | count floor 26: 25 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:25; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S22 empty WARMUP; S36 to S38 empty WARMUP; S31 empty WARMUP |
| E67 | count floor 26: 26 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:26; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S22 100; S36 to S37 100; S38 0; S31 0; flags NO_RATE_BASE:BTC on each valued answer |
| E68 | count floor 27: 26 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:26; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S25 empty WARMUP |
| E69 | count floor 27: 27 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:27; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S25 100; flags NO_RATE_BASE:BTC on each valued answer |
| E70 | count floor 28: 27 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:27; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S42 empty WARMUP |
| E71 | count floor 28: 28 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:28; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S42 empty NO_MOVE |
| E72 | count floor 30: 29 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:29; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S50 empty WARMUP |
| E73 | count floor 30: 30 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:30; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S50 empty NO_RANGE |
| E74 | count floor 52: 51 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:51; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S23 empty WARMUP |
| E75 | count floor 52: 52 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:52; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S23 100; flags NO_RATE_BASE:BTC on each valued answer |
| E76 | count floor 60: 59 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:00:59; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S64 empty WARMUP; S67 to S69 empty WARMUP; S76 to S78 empty WARMUP |
| E77 | count floor 60: 60 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:01:00; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S64 100; S67 to S69 100; S76 to S78 100; flags NO_RATE_BASE:BTC on each valued answer |
| E78 | count floor 67: 66 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:01:06; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S53 empty WARMUP |
| E79 | count floor 67: 67 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:01:07; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S53 -4.820875997189; flags NO_RATE_BASE:BTC on each valued answer |
| E80 | count floor 78: 77 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:01:17; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S24 empty WARMUP |
| E81 | count floor 78: 78 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:01:18; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S24 100; flags NO_RATE_BASE:BTC on each valued answer |
| E82 | count floor 240: 239 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:03:59; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S65 empty WARMUP; S70 to S72 empty WARMUP; S79 to S81 empty WARMUP |
| E83 | count floor 240: 240 candles (D-2 and D-1 missing, the chain from 00:01 of D) | m:04:00; roster:BTC,ETH; trades:BTC:none:D-1; file:BTC:TR:D-2:none | S65 100; S70 to S72 100; S79 to S81 100; flags NO_RATE_BASE:BTC on each valued answer |
| E84 | count floor 1,440: 1,439 candles (D-2 missing, a bad row in the minute of 00:01 of D-1, m 00:00) | m:00:00; roster:BTC,ETH; trades:BTC:none:D-2; trade:x1:BTC:-86370:unknown:100:1 | S52 empty WARMUP; S55 empty WARMUP; S66 empty WARMUP; S73 to S75 empty WARMUP; S82 to S84 empty WARMUP |
| E85 | count floor 1,440: 1,440 candles (the same, m 00:01) | m:00:01; roster:BTC,ETH; trades:BTC:none:D-2; trade:x1:BTC:-86430:unknown:100:1 | S52 0; S55 empty WARMUP (its Need 1,459: E86, E87); S66 100; S73 to S75 100; S82 to S84 100 |
| E86 | count floor 1,459 (S55): 1,458 candles (D-2 missing, a bad row in the minute of 00:01 of D-1, m 00:19) | m:00:19; roster:BTC,ETH; trades:BTC:none:D-2; trade:x1:BTC:-87510:unknown:100:1 | S55 empty WARMUP; S52 0 |
| E87 | count floor 1,459 (S55): 1,459 candles (the same, m 00:20) | m:00:20; roster:BTC,ETH; trades:BTC:none:D-2; trade:x1:BTC:-87570:unknown:100:1 | S55 0; S52 0 |
| E88 | the chain from 00:00 of D-2: a band candle at 00:10 of D-1 (open 103, high 103, low 99, close 102) inside S55's window at m 00:05 | m:00:05; roster:BTC,ETH; px:BTC:-86159:-86101:102; band:BTC:-86159:-86101:99:103 | S55 5.25: that candle's S54 = ((102 - 99) - (103 - 102)) / (2/21 x 4) x 59 / 59; the window's other S54 0 or NO_RANGE (edition 2: 0, that S54 was WARMUP, the 11th candle of its chain); S52 -59 |

## 5. Test cases

| Test | For NAUTILUS |
|---|---|
| T1 Edge cases | each of the 86 cases of part 4 planted as real files (plant_Q1_v2.py, a new folder per run on the SSD: judge_scratch/work_NAU/v3/plants_v3_r<n>), read through code/prove_NAUTILUS_v4.py (prove_A1_v2's form): day() for a case read at m, at() for a case read at a fire; every target gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run (REFUSED). Breaks: one rule changed at a time in every worker (rule 1 received by, rule 3 a skipped candle stepped, rule 7 the vwap restart, rule 8 a Need off by one, rule 6 the rounding, rule 9 a placeholder 0, and edition 3's two changes: rule 13 the chain from 00:00 of D-1, rule 8 S55's Need 1,440): each must fail the cases it touches |
| T2 The independent reading | code/oracle_NAUTILUS_v2.py, written from this card only (the candle from the plant by rules 1 and 2 with C13's own reading oracle_C13_v4.py for the reason, then the 84 formulas, the chain from 00:00 of D-2): python3 edges_check_v14.py --producer NAUTILUS --tag NAUTILUS --card ../registers/CARD_NAUTILUS_V3.md --selftest gives SELFTEST: ALL EXPECTATIONS HOLD and EDGES NAUTILUS: ... PASS |
| T3 The real days | 17 Sep (the T3 day), 20 Jul and 21 Jul, every roster coin and minute end, every setting: against the reading oracle_NAUTILUS_v2.coin_day (C13's reading of the packs by oracle_C13_v4 and rule 2 apart from the producer; the candles of D-2, D-1 and D), the reading's candles of D (close, high, low, reason) checked equal to C13's built part of the day; 0 differences, every difference explained to the row. The packs are read only through a links folder of the job's own (work_NAU/v3/links_<D>): a pack a reader rebuilds lands there, never in a shared folder |
| The measure and the midnight | edition 2 against edition 3 on the same packs, every setting, coin and minute end of 20 Jul, 21 Jul and 17 Sep (prove_NAUTILUS_v4.py --compare); the midnight of 20 to 21 Jul on every coin by HCK2's rule (code/day_complete_v17.py a3477c2b73d96237: classify_mid and its size rule), both editions; edition 2's rows at the 31 midnight minute ends against the finals' parts (the control) |
| T4 Stamps and empties | every value stamped through prod_stamper_v2.py (stamp_rows); 0 faults; a value beside a reason and a known_at after as_of refused |
| T5 Same bytes | day() run twice on each real day: the same hash, written here |
| T6 The scale and the limits | part 1 filled from 17 Sep and 20 Jul (21 Jul in its file): per setting the lowest, the median and the highest over the coins and minutes, and the count of each empty reason |

**Results** (step 3 of edition 3, 6 Oct 2026, every job's log in judge_scratch/work_NAU; the producer is code/prod_NAUTILUS_v3.py 2d7fb2f22f1d1b64; edition 2's results are in registers/CARD_NAUTILUS_V2.md part 5):

| Test | Result |
|---|---|
| T2 | job 8433, run on this card after it was written (edges_check_v14.py e19171305bb52189 --card ../registers/CARD_NAUTILUS_V3.md --selftest, with code/oracle_NAUTILUS_v2.py 232bffde64d9601b): its result in judge_scratch/hb/NAU.txt, the line 'NAU V3 T2', and work_NAU/JOB8433.log |
| T1 | jobs 8416, 8417 and 8418 (prove_NAUTILUS_v4.py 59587879360ac6d6, 2 workers each): the 86 cases planted by plant_Q1_v2.py in three new roots (work_NAU/v3/plants_v3_r1 to r3) and read through prod_NAUTILUS_v3: PASS three times (planted 42 s, run 150 s, each) |
| Breaks | 18 of 18 caught, each applied in every worker (--reuse): chain_from_d_minus_1 1 difference in 1 case; s55_need_1440 2 in 2; o5_1439 2 in 1; vwap_after_00 11 in 11; need_minus_1_windows 46 in 4; received_by 19 in 12 (job 8416); open_last 6 in 6; empty_reads_chain 339 in 4; round_down 111 in 16; zero_signed 3 in 3; placeholder_0 62 in 14 (job 8417); fire_minute_early 7 in 5; flags_on_empty 104 in 27; swing_strict 36 in 3; wma_reversed 11 in 6; vidya_at_0 9 in 7; skip_as_flat 4 in 1 (job 8418); need_minus_1 stops the producer (a crash, not counted case by case: a value read before its state exists; job 8417) |
| T3 20 Jul | job 8419 on work_NAU/v3/links_20260720 (reader_v7 of packs_l0b, trades_v1 of packs_l0b_fill (the finals' own), 15 to 20 Jul): day() 27.3 s on 2 workers; 6,048,000 values (84 names, 50 coins), 0 differences; the reading's candles 72,000 of 72,000 equal to 20260720_r4's C13 part; 16 packs rebuilt by the readers from today's raw files into the links folder only (trades_v1 and reader_v7 of AERO, CRV, DASH and ETC, 16 and 17 Jul) |
| T3 21 Jul | job 8420 on work_NAU/v3/links_20260721 (16 to 21 Jul): day() 24.0 s; 6,048,000 values (50 coins), 0 differences; candles 72,000 of 72,000 equal to 20260721_r6's C13 part; 8 packs rebuilt into the links folder only (the same 4 coins, 17 Jul) |
| T3 17 Sep | job 8421 on work_NAU/v3/links_20260917 (value_audit/packs, 12 to 17 Sep): day() 28.1 s; 5,806,080 values (48 coins), 0 differences; candles 69,120 of 69,120 equal to 20260917's C13 part; no pack rebuilt |
| The measure | job 8422 (work_NAU/v3/WARMUP_jul_COMPARE.tsv ddf2abbf6192aa02, WARMUP_sep_COMPARE.tsv 1c28ef2ccd7b2075), the rows that differ between edition 2 and edition 3: 20 Jul 14,418 in 9 settings (S55 14,386 on 50 coins, 00:00 to 06:20, largest 52.694104415202; S52, S66, S73 to S75, S82 to S84 4 each, CRV 00:00 to 00:03, edition 2 WARMUP); 21 Jul 14,308 in 10 (S55 14,187 on 50 coins, 00:00 to 05:38, largest 39.0074136941; the 8 others 15 each, XMR 00:00 to 00:14, edition 2 WARMUP; S53 1, PUMP 00:04, 0.000000000001); 17 Sep 13,471 in 9 (S55 13,399 on 48 coins, 00:00 to 05:35, largest 28.579207693892; the 8 others 9 each, WLFI 00:00 to 00:08, edition 2 WARMUP); every other setting 0 |
| Midnight | job 8422 (work_NAU/v3/WARMUP_jul_MIDNIGHT.tsv 38b3f767f816542e), 20 to 21 Jul, 50 coins x 84 settings: edition 3: only S09 jumps or restarts on more than half of the coins (JUMP 48 of 50, rule 7, by design); S55 carries on 50 of 50. Edition 2: S09 48 of 50 and S55 28 of 50, HCK2's two faults exactly; its rows at the 31 midnight minute ends equal to the finals' parts (20260720_r4 130,200 of 130,200; 20260721_r6 130,200 of 130,200). Jumps on fewer coins (1 to 7 per setting, such as S01 on ETC and PUMP, S36 and S49 on 7) are the same in both editions: moves of the market at midnight |
| Cross-check | not run again: edition 3 changes the chain's start and S55's Need, not run_chain; edition 2's (job 7795, registers/CARD_NAUTILUS_V2.md part 5): 57 of 63 settings equal to Nautilus 1.231.0's own run within 1e-8 of the column; S03, S52, S55 differ by O3 and O5; S39, S40, S53 by Nautilus's float rounding at exact ties |
| T4 | jobs 8419, 8420 and 8421: 6,048,000, 6,048,000 and 5,806,080 rows stamped through prod_stamper_v2.py, 0 faults; the stamper refused 2 of 2 planted faults each time |
| T5 | day() twice: 20 Jul 954e79c530b89826 both; 21 Jul 6e1e19a6f20a3ec2 both; 17 Sep 1eea9925070aa45a both (each on its job's links folder above) |
| T6 | part 1, the scale and the limits (21 Jul: work_NAU/v3/T6_SCALE_20260721_v3.tsv b886a4f56a0a81e4) |

## 6. For the owner: the measure and the choices

RULED: every choice below at the recommendation, T1 to T4 as applied (the JUDGE's line 08:16:59Z).

**The measure you asked for (13:22Z): trades in another minute by arrival.** Job 7235 (work_NAU/arrival_v1/SUMMARY.txt df3f41b7c0cb71fc; per coin: ARRIVAL_20260917.tsv e864baabd01f7b63, ARRIVAL_20260720.tsv 80b5d50637fe0d18), every roster coin, every trade:
- 17 Sep: 2,191 of 51,762,130 trades (0.004 percent). All arrived after their minute ended, none before. Our clock leaves them out of every candle; Nautilus's clock puts them in the next bar. Delay: median 3 ms, longest 1.2 s.
- 17 Sep candles: 463 of 69,120 differ: volume 463, open 236, high 15, low 19, close 0.
- 20 Jul: 1,135 of 31,595,437 trades; 270 of 72,000 candles differ (volume 270, open 148, high 7, low 14, close 0).
- Finding (for the JUDGE, not changed here): 592 of the 2,191 (17 Sep; 281 on 20 Jul) are stamped exactly on a minute end. Our window (t - 60 s, t], received by t (A1 rule 1, R1) puts them in no candle; Binance's own candle puts them in the next minute, often as its open.

**Your choices** (each: the options, my recommendation first, applied in this edition):

| # | Choice | Options | Recommend |
|---|---|---|---|
| O1 | Periods | A: Nautilus's defaults read as minutes (20, 14, 9/26/52, 12/26, 10, 12, 25, 28, 5, 3, 34/55/13, 10/30): the numbers the scout proved. B: a longer base for every name (x5: 100, 70, 45/130/260 ...) | A |
| O2 | Key-level windows | A: SMA, Bollinger (3) and Donchian (3) also at 60, 240 and 1,440 minutes: 21 names (S64 to S84). B: none (C9 gives 60, 120, 240-minute range positions; C11 the day's levels). C: A plus Ichimoku x15 (135, 390, 780) | A |
| O3 | wma.value | A: weights 1 to 20 (today it is a copy of sma.value). B: leave it out | A |
| O4 | spread.current | A: leave it out (ask - bid of the last quote: a book number, not a candle number; D2 S04 has the market's spread). B: compute it from book_ticker (a book read: C13's day peaks at 22 to 25 GB) | A |
| O5 | obv.value, pressure.value_cumulative ("since the start") | A: over the last 1,440 candles (same span every minute: fair fifths). B: since 00:00 of D (small at 01:00, large at 23:00). C: since 00:00 of D-1 (Nautilus as fed: 1 to 2 days) | A |
| O6 | Fifths | A: YES for 32 (S26 to S45, S48 to S55, S60 to S63: oscillators, trend, volatility, volume, swing sizes and ages); NO for 52 (prices S01 to S25, S58, S59, S64 to S84; signs and flags S46, S47, S56, S57). B: also YES for the prices | A |
| O7 | vidya.value's start | A: at the close, like every EMA. B: at 0 (Nautilus: hours to recover) | A |

Why O2 A: a finite window (SMA, Bollinger, Donchian) gives the same value whatever the start, so feeding D-1 is enough; edition 3 feeds D-2 as well, so a window of 1,440 candles fills even when D-1 has empty candles (measured: CRV 20 Jul, XMR 21 Jul, WLFI 17 Sep; part 5). An EMA-type level keeps its start: an EMA of 1,440 minutes still holds 13.5 percent of the chain's first close after one day, an EMA of 240 minutes 6 millionths (both visible at 12 decimals).

**Clock**: every minute end (STEP 60 s) for all 84: each value steps once per 1-minute candle; at a fire, the 60 s ending at the fire beside, switched off. Rows: 84 x 1,440 x 48 to 50 coins = 5.8 to 6.0 million a day. The 84 proposed rows of the list of record (METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718): work_NAU/CLOCK_FIFTHS_ROWS_NAUTILUS_V1.tsv.

**Limits known now**: S07 ama and S08 vidya keep a trace of the chain's start (00:00 of D-2 since edition 3): at its slowest AMA moves 1/240 of the gap a minute, so after a flat-efficiency day 0.25 percent of the gap between the first close and the price can remain (after the two days of edition 3's chain, 0.0006 percent); the value is still the same every run (the start is fixed by rules 3 and 13). Measured (job 8422): moving the start from 00:00 of D-1 to 00:00 of D-2 changed no value of S07 or S08 at 12 decimals on 20 Jul, 21 Jul or 17 Sep, every coin and minute end; it changed S53 once by 0.000000000001 (PUMP, 21 Jul 00:04). A setting of 1,440 candles (S52, S66, S73 to S75, S82 to S84; S55 at 1,459) is empty WARMUP at a minute end of D only when the chain from 00:00 of D-2 has stepped fewer candles than its Need: more than about half of the candles of D-2 and D-1 empty.

## Edition 4: its tests (CLK, 7 Oct 2026; the import fast path)

| test | how | result |
|---|---|---|
| T1, T2 | carried: the same rules, cases and reading as edition 3 (only the import line differs: prod_NAUTILUS_v3.py line 29 'import prod_C13_v2 as C13' against prod_NAUTILUS_v4.py's two loader lines) | edition 3: NAU's jobs 8433 and 8436 (above) |
| day() byte-equal and T5 | jobs 9023 and 9037 (t5_speed_v4.py d021143497bbd15c and t5_speed_v5.py c7b91b10c75d5159: day(D, workers=2) as the driver calls it, the build's packs: trades_v1 from packs_l0b_fill, reader_v7 from packs_l0b; written by l0b_write_v2, the banner line apart) | 20 Jul d9542e8801b74b3a = volat_l0b/20260720_r7/NAUTILUS.tsv.gz (4,475,521 lines; both jobs), cpu 34.6 s, day() 16.3 s, peak 4,370 MB; 21 Jul 5a83f26cf9713ebd = volat_l0b/20260721_r7/NAUTILUS.tsv.gz, cpu 35.1 s, day() 17.1 s, peak 6,943 MB: the parts prod_NAUTILUS_v3 built, byte for byte. (19 Jul r6 holds no NAUTILUS part: job 9023 ended rc 3 there.) |

INSTALL PASS NAUTILUS prod_NAUTILUS_v4.py 2ad9df92f9f4f82f IMPORT FAST PATH PASS jobs 9037
