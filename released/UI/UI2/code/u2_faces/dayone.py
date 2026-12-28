#!/usr/bin/env python3
"""u2_faces/dayone.py -- THE DAY TAB's route (UI2 V2.8; refactor R2c, 31 Oct 2026).

/day/ and /replay/ answer the Day tab's payload from lab_days, through the lab's own reader: u2_lab3day.day_page
(ADR_DAYTAB_LAB3_V1). static/dayone.js
draws it. This face computes nothing and reads nothing itself. PAPER F258.

History: the Day tab as it read the old runs (day_one_runs, kept and not routed since V1.50 RIDER 3, 5 Oct 2026) and the u2_read functions
only it reached moved out whole in V2.8 to team/UI/retired/ui2_home_v28/ (never deleted)."""

WHERE = '/day/'


def day_one(params):
    import u2_lab3day as L3
    out = {'title': 'Day', '_face_js': '/static/dayone.js',
           '_sub': ('lab_days through lab3.days (every produced day): the price is C13 (or the PRICE bins), every value with its new '
                    'name (METRICS_V1), its part and sha16, as stored; one band per METRICS unit')}
    out.update(L3.day_page(params))
    return out


# ONE FACE, TWO ROUTES (the owner's order of 21 Aug 2026: one page replaces Day and Replay both).
ROUTES = [('/day/', day_one), ('/replay/', day_one)]
