# HOOKS_V2: the live engine <-> alarms hook set (BUILD1 writes, BUILD2 PASS asked) = HOOKS_V1 38008b55 + 3 changes (LAB1 MUST 12:52:09Z)

V2 changes: (a) drain() -> (fires, metrics) called by the engine at the END of every advance(); the metrics rows go to the engine's typed
store (closed hours spilled), so the module never holds a day of rows; fires() stays readable (a few hundred a day); (b) without cfg/env,
the engine loads livelayer_v1_alarms_v1.py beside it ('none' = no alarms); (c) on_a1 may take stale_short (BUILD2's signature: the short
side's feed stale; the engine passes the same flag for both today). V1 text follows.

# HOOKS_V1: the live engine <-> alarms hook set (BUILD1 writes, BUILD2 PASS asked; LAB1 ruling 12:27:37Z: BUILD2's plan s1 table is the set)

Engine: team/LIVELAYER/code/livelayer_v1_engine.py (BUILD1). Alarms: team/LIVELAYER/code/livelayer_v1_alarms_v1.py (BUILD2).
Spec: ARCH_LIVE_LAYER_V3 716edd7f s2, s3.6, s3.7, s3.8. A change = HOOKS_V2 with both PASSes. Times: integer us since the epoch (UTC).

## 1. How the engine finds the module
- cfg['alarms'] (a .py path) or env LIVELAYER_ALARMS; the module exposes AlarmModule(cfg, clock). V2: else livelayer_v1_alarms_v1.py beside
  the engine; 'none' = no fires, no alarm blocks.
- clock() -> int us: 'replay' = the instant of the current advance(); 'wall' = that instant + the time the engine really took so far.

## 2. Calls, in this order inside one advance(now_us)
| call | when | facts handed |
|---|---|---|
| on_price(coin, j, te_us, v, stale) | each PRICE bin closed (te + w <= now), bins in order, coins in roster order, after its value is written | v = (tl_us, px, n) AS USED; n = 0: no close; stale = trade watermark < te |
| sweep_c0(te_last_us, now_us) | once, after the PRICE loop | te_last_us = te of the last closed bin ('tl': sweeps t < te_last; 'visible': t <= now) |
| on_a1(coin, k, tk_us, s01, s02, stale, t_ex_input_us, input_complete_us, n_rows) | each A1 step closed (t_k + w <= now), per coin, after its values are written | s01/s02 as used (the type lab_days stores; None = empty with a reason); stale = liq watermark < t_k; t_ex_input_us = the latest exchange time of the step's rows (t_k when none); input_complete_us = t_k + w |
A LATE correction never calls the module (LAB1 12:27:37Z: never fed back).

## 3. Outputs and life cycle (the module's)
- fires() -> [dict]: V3 s3.6 rows (BUILD2 plan s3): alarm, card, setting, coin, side, forced, as_of_us, k, t_ex_input_us,
  input_complete_us, compute_us, write_us, n_rows, onset_k, episode_id, S, bar_or_kP, mode, warm_up. The engine's fires() returns them sorted
  by (as_of_us, coin, alarm, setting).
- metrics() -> [dict(code, coin, as_of_us, known_at_us, v, stale)] plus TEST2's A01.S / A01.bar rows (code, coin, k, side, v).
- add_coin(coin, at_us); state() -> picklable; load(state); silent_until (attribute: the engine sets it on a record restart; nothing with
  as_of <= it is emitted); state_size() -> {name: entries} (merged into the engine's); blocks() -> C0, A01, A02 rows (TEST2 L-T16 fields).
- fire_fields() -> [(field, unit)]: the NUMERIC fire columns the seal writes; settings() -> {alarm: [setting tags]} (C0: ['ALARM'],
  A01: ['card'], A02: ['card_G3_Q15', 'main_G2_Q30']); metric_codes() -> [(code, scope, unit, meaning)].

## 4. The seal (the engine's, V3 s3.8)
- ALARM_LIVE (ROWS): one code per alarm, setting and numeric field: FIRE.<alarm>.<setting>.<field> (e.g. FIRE.A02.card_G3_Q15.side);
  as_of = the fire's as_of_us, known_at = its write_us; the catalog rows are generated from settings() x fire_fields().
- METRICS_LIVE (ROWS): the engine's LIVE.* codes + the module's metric_codes() rows.
- Checkpoint: the engine pickles its state and the module's state() in one blob (V3 s3.7); restore() calls load().
