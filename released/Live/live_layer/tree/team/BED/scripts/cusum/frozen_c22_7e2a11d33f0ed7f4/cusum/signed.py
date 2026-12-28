"""THE SIGNED CUSUM ALARM (c21, BED 15 Oct 2026). The owner, 17:42 Berlin (15:42Z), word for word: 'Yes to bar 5 and 0.3% for the cusum
alarm', after gate 3's PASS (one read on the 227 proof days, 15:28:48Z; R14B_PROOF_GATE3 ac515f8b2fe229b9; CUSUM_ALARM_V1 section 9).
ALARM = bar 5 as confirmed on CONFIRM (RD9) with the floor 0.30% (min_move 0.003): the setting F30 of stepR14_proof_v1, exactly.
Run it as driver.run(t_list, px_list, VARIANT, ALARM, t0=.., t1=..). trigger.py, driver.py, random_times.py and reader.py are untouched
(RD9's and gate 3's pins hold them). Fires in the first 2 hours after a restart are WARM-UP (EDGE1 12:50:16Z)."""
from . import trigger as T

VARIANT = 'V9'
BAR5 = dict(T.PROD, k_drift=1.0, h_bar=5.0, y_cap=3.0, vol_k=0.75, vol_h=8.0, vol_window=180, scale='diff', com_s=7200, min_move=0.001)
ALARM = dict(BAR5, min_move=0.003)
SIGNED = 'the owner 2026-10-15 17:42 Berlin (15:42Z): bar 5 with floor 0.30%; gate 3 PASS 15:28:48Z (R14B_PROOF_GATE3 ac515f8b2fe229b9)'
