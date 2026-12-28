# The running system (book chapters 53 to 57)

What the example lab runs every night, as files: when each job starts (`schedule/`), its settings (`settings.toml`), which
released version of each tool it uses (`pointers.toml`), what each job of the crew does (`crew.toml`), and who may write where
while the night runs (`permissions.json`; its fingerprint, approved by the owner, is in `../MORNING.toml`, R9).

Every change goes through `tools/change.py`: planned, its way back rehearsed on a copy, applied (only in the change window
of `../MORNING.toml`, while no job runs), checked after the first hour, at every alarm about a job it touched and after the
first morning, and taken back when a check fails. A file edited here by hand is caught by `python3 tools/change.py config --ops ops`.

This is an example. The files in `schedule/` are job definitions for macOS with `$LAB` for the folder and `{recorder}` for a
version; nothing in this repository installs them. Two of the tools they start (the recorder and the day files) belong to the
lab and are not here. To see a night, let a program play one: `python3 tools/night_world.py make <a copy of ops> --day 2026-12-01`.
