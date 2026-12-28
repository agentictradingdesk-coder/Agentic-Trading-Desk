"""Tests for bake_plan: the request's edges and a known answer (run: python3 -m unittest discover -s <folder>)."""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bake_plan import plan, tomorrows_orders  # noqa: E402

D = date(2026, 5, 14)                       # a Thursday; orders are placed on Wednesday 13 May


def order(q, placed="2026-05-13T10:00:00", paid="yes", kind="web", paused="no", oid="o1", product="croissant", shop="NORTH"):
    return {"order_id": oid, "shop": shop, "product": product, "quantity": str(q), "for_date": D.isoformat(),
            "placed_at": placed, "paid": paid, "kind": kind, "paused": paused}


def counter(sold, weeks=4, shop="NORTH", product="croissant", skip=()):
    rows = []
    for k in range(1, weeks + 1):
        d = date.fromordinal(D.toordinal() - 7 * k).isoformat()
        if d not in skip:
            rows.append({"shop": shop, "product": product, "date": d, "sold": str(sold)})
    return rows


def orders_for(rows):
    return tomorrows_orders(rows, D, 18).get(("NORTH", "croissant"), 0)


class CutOff(unittest.TestCase):
    def test_order_one_second_before_the_cutoff_counts(self):
        self.assertEqual(orders_for([order(6, placed="2026-05-13T17:59:59")]), 6)

    def test_order_at_the_cutoff_belongs_to_the_next_day(self):
        self.assertEqual(orders_for([order(6, placed="2026-05-13T18:00:00")]), 0)

    def test_unpaid_order_does_not_count(self):
        self.assertEqual(orders_for([order(6, paid="no")]), 0)


class Standing(unittest.TestCase):
    def test_paused_bread_box_does_not_count(self):
        self.assertEqual(orders_for([order(2, kind="box", paused="yes"), order(2, kind="box", oid="b2")]), 2)

    def test_cafe_change_replaces_the_standing_order_never_adds(self):
        rows = [order(40, kind="cafe_standing", oid="cafe1"), order(60, kind="cafe_change", oid="cafe1")]
        self.assertEqual(orders_for(rows), 60)

    def test_cafe_change_after_the_cutoff_leaves_the_standing_order(self):
        rows = [order(40, kind="cafe_standing", oid="cafe1"), order(60, kind="cafe_change", oid="cafe1", placed="2026-05-13T19:00:00")]
        self.assertEqual(orders_for(rows), 40)


class Plan(unittest.TestCase):
    def test_known_answer_rounds_up_to_full_trays(self):
        # orders 30, usual 300, extra 10% = 30: 360 exactly, 30 trays of 12
        rows = plan([order(30)], counter(300), D, 18, 4, {"NORTH": 10}, 12)
        self.assertEqual(rows, [("NORTH", "croissant", 30, "300.0", "30.0", 360, 30, "")])
        # one more croissant ordered: 361 needs a 31st tray
        rows = plan([order(31)], counter(300), D, 18, 4, {"NORTH": 10}, 12)
        self.assertEqual(rows[0][5:7], (372, 31))

    def test_a_missing_counter_day_makes_the_usual_unknown_never_zero(self):
        skip = {date.fromordinal(D.toordinal() - 14).isoformat()}
        rows = plan([order(30)], counter(300, skip=skip), D, 18, 4, {"NORTH": 10}, 12)
        self.assertEqual(rows[0][3:7], ("", "", "", ""))
        self.assertIn("no counter record on 2026-04-30", rows[0][7])

    def test_each_shop_gets_its_own_extra(self):
        rows = plan([], counter(100) + counter(100, shop="CENTRE"), D, 18, 4, {"NORTH": 10, "CENTRE": 6}, 1)
        self.assertEqual({r[0]: r[4] for r in rows}, {"CENTRE": "6.0", "NORTH": "10.0"})

    def test_an_unknown_order_kind_stops_the_plan(self):
        with self.assertRaises(ValueError):
            orders_for([order(5, kind="phone")])


if __name__ == "__main__":
    unittest.main()
