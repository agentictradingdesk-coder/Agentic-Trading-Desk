#!/usr/bin/env python3
"""test_rule_a_v1.py: rule A (a rule of the owner): a coin is free for the next trade at the exit fill. Planted Slot, expected by hand, seconds."""
import os, sys, unittest
from types import SimpleNamespace as N
sys.path.insert(0, os.environ.get('PT_CODE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import pt_l3_rules as R
from pt_l1_settings import ExitSpec

ST = N(strategy_id='S', threshold=10.0, cross='up', exits=(ExitSpec('opposite_cross', ()),))


def obs(t, v):
    return N(known_at_us=t, value=v, stale=False)


class T(unittest.TestCase):
    def slot_exiting(self):
        s = R.Slot(ST, 'A')
        s.on_obs(obs(1, 5.0)); self.assertEqual(s.on_obs(obs(2, 20.0)).action, 'entry')
        s.filled('entry', N(te_us=3))
        self.assertEqual(s.on_obs(obs(4, 5.0)).action, 'exit'); self.assertEqual(s.state(), 'exiting')
        return s

    def test_cross_while_exiting_is_decided_now_and_waits(self):
        s = self.slot_exiting(); d = s.on_obs(obs(5, 20.0))
        self.assertEqual((d.action, d.t_us, d.reason), ('entry', 5, 'cross_up')); self.assertEqual(s.state(), 'exiting')

    def test_it_opens_at_the_exit_fill(self):
        s = self.slot_exiting(); s.on_obs(obs(5, 20.0)); s.filled('exit', N(te_us=6))
        self.assertEqual((s.state(), s.entry.t_us), ('entering', 5)); self.assertEqual(len(s.rules), 1); self.assertIsNone(s.next_entry)

    def test_no_cross_while_exiting_goes_flat(self):
        s = self.slot_exiting(); s.filled('exit', N(te_us=6)); self.assertEqual(s.state(), 'flat')

    def test_only_one_waits(self):
        s = self.slot_exiting(); s.on_obs(obs(5, 20.0)); s.on_obs(obs(6, 5.0))
        self.assertIsNone(s.on_obs(obs(7, 20.0))); self.assertEqual(s.next_entry.t_us, 5)

    def test_the_other_way_does_not_enter(self):
        st = N(strategy_id='S', threshold=10.0, cross='down', exits=(ExitSpec('opposite_cross', ()),))
        s = R.Slot(st, 'A'); s.on_obs(obs(1, 20.0)); s.on_obs(obs(2, 5.0)); s.filled('entry', N(te_us=3))
        self.assertEqual(s.on_obs(obs(4, 20.0)).action, 'exit'); self.assertIsNone(s.next_entry)


if __name__ == '__main__':
    unittest.main()
