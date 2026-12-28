# A made-up day of the build

`tools/proc/proc_drill.py` makes a copy of one day of the daily build, breaks one thing in it, and looks whether Baker's keeper sees it.
In the lab it copies a real day. In a download the real build is not there, so this day stands in for it: the same files, in the same
places, with the words that the checks look for. The numbers in it are made up.

- `notes/daily_go_v3/`: the word that the build may begin
- `notes/build_day_v1/<day>/`: what the build wrote while it ran, and where it stands
- `notes/built/`, `notes/holes/`: the day is built, and which seconds are missing
- `notes/daily_chain/`: what the tick saw, every hour. On 8 December it stood still from midnight until four o'clock. On 14 December it struck at 13:12 and at 14:12, and
  each time it stopped at its first look, because a file that it trusts had changed
- `work/news/swap_<job>/`: the last step, in which the new day takes its place
