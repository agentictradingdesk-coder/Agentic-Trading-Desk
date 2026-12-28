# What the drills start from

Each drill builds a small world and lets a keeper loose in it. So that the world is not too kind, it begins with files of real nights: 6 to 8 December 2026.

| Folder | What is in it |
|---|---|
| `baker/` | the night build: a made-up day, and the list of known repairs as it was |
| `crew/`, `maestro/` | the crew's own ledgers and letters |
| `tidy/` | the computer: its programs, its memory, its folders and how they grew |

**The names in `tidy/` are made up, the numbers are real.** A list of folders and a list of running programs tell a stranger what somebody works on, for whom, and
what stands on their computer. The drill needs none of that. It needs the sizes, the times, and who started whom. Of the names it needs only those of our own programs.

```sh
python3 tools/proc/drill_data/made_up.py <folder with the real lists> <new folder>
```

This program gives the same folder the same made-up name in every list. Then it asks for each running program whose it is, before and after. If one of them has changed
hands, it writes nothing.

We found this late: the real lists were public from 9 to 24 December 2026.
