"""Lab owner ruling 13 for day_recount (testlab/rulings/day_recount_13.md, 8 Dec 2026 21:13Z): a day whose BUILT_D.ok
exists but whose PRICE part the lab3 Days check reader cannot open is a refusal: exit 3, nothing written, and on stderr
"D not built: PRICE part not readable (<the lab3 error text>); nothing recounted" (tester5, T2)."""
import random

import test_day_recount as T


def test_planted_marker_but_empty_lab_days_refused(tmp_path):
    day, hour = '20261206', 12
    w = T.World(tmp_path, day)
    rng = random.Random(13)
    w.rows = T.gen_hour(rng, day, hour, 'BTCUSDT') + T.noise(rng, day, hour, 'BTCUSDT')
    w.write_raw('mac')
    w.write_union(['BTC', 'ETH'])
    text = '# BUILT %s (test lab): 1 part, every one with its index.json\nPRICE\t%s\n' % (day, '0123456789abcdef')
    (w.built / ('BUILT_%s.ok' % day)).write_text(text)
    assert list(w.lab.iterdir()) == []
    code, _, se = T.run_tool(w.args(w.write_sample([('BTC', hour)])))
    assert code == 3, se
    assert list(w.out.iterdir()) == []
    lines = [ln for ln in se.splitlines() if ln.startswith('%s not built: PRICE part not readable' % day)]
    assert lines, se
    assert lines[0].endswith('; nothing recounted'), se
