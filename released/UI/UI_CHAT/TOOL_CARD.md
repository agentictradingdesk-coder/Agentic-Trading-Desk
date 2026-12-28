# TOOL_CARD: UI_CHAT V1_3 (UI seat, 4 Nov 2026; TEST, not reviewed)
**Use when** the owner's Chat tab (UI2 V2.45) needs its runner, or you change what the chat may read, run or write, the data window or the model. **Not for** research answers for a seat (no seat reads this; the lab and Strategy tools do that), computing, trading, jobs.
## Commands
| Command | Does | Writes |
|---|---|---|
| `bash uc.sh units` | the 43 tests (guard plants and mutants, policy, events, store, door, the runner end to end with a fake claude) | nothing outside a temp folder |
| `python3 -B code/uc_runner.py --serve settings/uc_settings.json` | the runner on 127.0.0.1:port (UI2's reader starts it; do not start it by hand while one is up: a second one exits at once) | `<work_root>`: chats/, policy/, state.json, chat.asked |
## Refusals and words
- `ANTHROPIC_API_KEY is set: ...` printed, exit 3: unset the variable; the chat runs on the login only.
- A turn that says `Not logged in` (on stdout or stderr): Claude Code on this Mac must be logged in once. The chat shows one line with the exact command: open Terminal, run the bundled claude, type `/login`. Any other crash shows `The answer stopped (exit N).` plus the last line Claude wrote on stderr (`chats/<id>/stderr.log`).
- A tool call the hook refuses comes back to Claude as a refusal with the reason (outside the roots, day outside the window, command not allowed); the chat shows it as a step.
## Protocol (for the page)
GET /state (no token): claude found, model, window. With the X-UC-Token header: GET /chats, GET /chat/<id>, GET /events/<id>?since=n (a stream of `data: {event}`), POST /send {chat,text}, POST /stop/<id>. Events: user, start, text, tool, tool_done, done, error (uc_events.py).
## Settings (settings/uc_settings.json, unknown keys refused)
claude_glob, release_root, data_roots, desk_roots, plugin_dirs, work_root, port, ui_origin, model, day_from, day_to, turn_max_s, idle_s, recent_chats.

## How to change what the chat may do
| I want to | Change this | Test that must fail first |
|---|---|---|
| let the chat read another folder or another day | `settings/uc_settings.json` (`data_roots`, `day_from`, `day_to`), only with the owner's yes | `tests/test_uc_hook.py` (add the planted case) |
| let the chat write in another folder, or load another plugin | `settings/uc_settings.json` (`desk_roots`, `plugin_dirs`), only with the owner's yes; the hook never allows `.git` or `.claude/settings*` | `tests/test_uc_hook.py` (add the planted case) |
| let the chat run another command | the allow list in `code/uc_hook.py` (`decide`), a planted case in `tests/test_uc_hook.py` first | `bash uc.sh units` |
| change the model, the idle time or the turn limit | `settings/uc_settings.json` (`model`, `idle_s`, `turn_max_s`) | `tests/test_uc_units.py` |
| change how the page looks | not here: UI2 (`static/chat.js`, kit `chatThread` and `chatComposer`), the owner's yes with a picture | UI2 `verify/chat_kit_v1` |
Never: an API key, a write outside `work_root` and `desk_roots`, `.git`, `.claude/settings*`, running code of the desk folder (not approved), a job, a delete, git.
