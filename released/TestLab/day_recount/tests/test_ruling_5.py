"""Lab owner ruling 5 for day_recount (testlab/rulings/day_recount_5.md, 8 Dec 2026 20:28Z): the quote is a required
argument --quote, no default; a run without it exits 2 and writes nothing (tester5, T2)."""
import test_day_recount as T


def without_quote(args):
    """the World's command with any --quote and its value taken out"""
    args = list(args)
    if '--quote' in args:
        i = args.index('--quote')
        del args[i:i + 2]
    return args


def test_planted_missing_quote_exits_2_nothing_written(tmp_path):
    w = T.dense_world(tmp_path, '20261206', 12, seed=34)
    args = without_quote(w.args(w.write_sample([('BTC', 12)])))
    assert '--quote' not in args
    code, _, _ = T.run_tool(args)
    assert code == 2
    assert list(w.out.iterdir()) == []
