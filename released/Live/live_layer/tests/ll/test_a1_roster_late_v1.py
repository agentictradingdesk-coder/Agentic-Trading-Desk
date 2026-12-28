"""test_a1_roster_late_v1.py (LIVE4 V72, 2 Nov 2026): the weekly file landing after midnight. On 2 Nov it landed at 01:12Z, the cached 'no roster' rode in the checkpoint, and A1, A01, A02 stayed off all day."""
import calendar, os, pickle, sys

HOME = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(HOME, 'code'))
import livelayer_v1_a1_v3 as A

D = calendar.timegm((2026, 11, 2, 0, 0, 0)) * 1_000_000


def put(tmp, coins):
    with open(os.path.join(tmp, 'ROSTER_20261102.csv'), 'w') as f:
        f.write('# head\ncoin,binance_symbol\n' + ''.join('%s,%sUSDT\n' % (c, c) for c in coins))


def test_late_file_is_taken(tmp_path):
    r = A.Roster(folder=str(tmp_path))
    assert r.coins(D) is None
    put(str(tmp_path), ['BTC', 'ETH'])
    assert r.coins(D) == frozenset(['BTC', 'ETH'])


def test_none_in_a_checkpoint_does_not_stick(tmp_path):
    r = A.Roster(folder=str(tmp_path))
    assert r.coins(D) is None
    r2 = pickle.loads(pickle.dumps(r))
    put(str(tmp_path), ['BTC'])
    assert r2.coins(D) == frozenset(['BTC'])


def test_a_read_day_stays_read(tmp_path):
    put(str(tmp_path), ['BTC'])
    r = A.Roster(folder=str(tmp_path))
    assert r.coins(D) == frozenset(['BTC'])
    put(str(tmp_path), ['ETH'])
    assert r.coins(D) == frozenset(['BTC'])         # a written week never changes: no day mixes two lists


def put_week(tmp, name, coins):
    with open(os.path.join(tmp, 'ROSTER_%s.csv' % name), 'w') as f:
        f.write('coin,binance_symbol\n' + ''.join('%s,%sUSDT\n' % (c, c) for c in coins))


def test_last_weeks_coins_until_the_file_lands(tmp_path):
    put_week(str(tmp_path), '20261026', ['BTC', 'OLD'])
    r = A.Roster(folder=str(tmp_path))
    assert r.coins(D) == frozenset(['BTC', 'OLD'])     # never zero coins
    put_week(str(tmp_path), '20261102', ['BTC', 'NEW'])
    assert r.coins(D) == frozenset(['BTC', 'NEW'])     # the week's own list, as soon as it lands


def test_none_at_all_stays_none(tmp_path):
    assert A.Roster(folder=str(tmp_path)).coins(D) is None
