# The store

Everything the lab reads lies in here, and nothing of it is in git. This copy comes without data: the lab's own prices were bought or
recorded, and what may be done with them is not ours to give away ([docs/SOURCES.toml](../docs/SOURCES.toml)).

| Folder | What lies in it | Who may read it |
|---|---|---|
| `data/tables/` | the working months, one table per kind and month | every agent |
| `data/hidden/` | the months after `working_last` in team.toml, for the final test | nobody but the owner's final test |
| `data/live/` | what the recorder writes now, with a list of its gaps | the screen and the caretakers |

**Before the first table comes in**, make the two folders, and look whether the locks hold:

    mkdir -p data/tables data/hidden/tables
    python3 tools/check_setup.py

A store filled with a made-up market, in a folder beside this one: `python3 tools/try_market.py ../market_lab` ([docs/TRY_IT.md](../docs/TRY_IT.md)).
