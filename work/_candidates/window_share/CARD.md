# window_share

## What it does
For events (a delivery, a drop, any moment with a subject and a time), counts in each subject and month how many were
followed by a follow-up of the same subject within a window, and gives the share in percent. The window, the month of an
event and the edges of the data follow docs/CONVENTIONS.md items 2, 4 and 5.

## Inputs
- events: CSV with columns subject,time (ISO 8601, UTC, to the second)
- follow-ups: CSV with columns subject,time
- the window and its unit (seconds, minutes, hours, days); the first and last moment of the data

## Outputs
CSV: subject,month,n_events,n_followed,share_pct,n_left_out_at_edge. An empty share_pct means unknown (no counted event).

## Limits (do not use it for)
- Deciding what an event or a follow-up is: that is the study's own program, and its meaning is the question's.
- Windows that start before the event ("in the hour before"): it only looks forward.
- Times in other time zones or without seconds: convert to UTC first.

## Tests
test_window_share.py: the window's edges (a follow-up at the event itself does not count; at the window's end it does;
one second later it does not), another subject, events left out at the data's edges, the month of an event at 23:59:59,
a known answer (4 of 10), and an unknown month written empty, never 0.

## Owner
The owner. Agents run released versions and propose changes in their reports; only the owner releases a new version.
