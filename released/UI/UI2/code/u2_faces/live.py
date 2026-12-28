#!/usr/bin/env python3
"""u2_faces/live.py -- THE LIVE TAB's route (UI2 V2.9; refactor R2d, 31 Oct 2026).

/live/ is the Day chart on the open UTC day of the live layer: u2_livechart.page answers the Day tab's own payload from the files
u2_livesnap.py keeps of the live layer (the Live cache), and static/dayone.js draws it, asking again each minute (LIVE4 7 Oct 2026; UI 22 Oct 2026: the new live layer). This face computes
nothing and reads nothing itself. PAPER F258.

History: the routes of the OLD live layer store (/live_l0b/ the chart, /livefeed/ the tables with static/live.js, /liveseries/ one series;
WDBLACK volat_live_l0b), unlinked and never asked in the api logs of 22-31 Oct, moved out in V2.9 with the u2_read functions only
they reached, to team/UI/retired/ui2_home_v29/ (never deleted)."""


def live_new(params):
    import u2_livechart as LC
    return LC.page(params)


ROUTES = [('/live/', live_new)]
