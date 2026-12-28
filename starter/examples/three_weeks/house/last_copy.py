"""When was the last good copy made? A time, and then what it was (for docs/BRINGS.toml, last = ...)."""
import datetime
import os

names = sorted(os.listdir("second_place"))
if names:
    p = os.path.join("second_place", names[-1])
    print(datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), names[-1])
