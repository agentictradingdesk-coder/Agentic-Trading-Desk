# What the limits and the checks do not catch

why: book chapters 10 and 22. A list of locks is only honest beside a list of the ways round them. Each line says what still
stands behind the gap. Add a line when you find one; never take one out without saying what closed it.

## The limits
| # | the gap | what stands behind it |
|---|---|---|
| L1 | Shared temporary folders can be read by the agents' commands | the network is closed, so nothing read there can leave. Keep no secret in a temporary folder |
| L2 | Claude Code's own file tools, the hooks and outside services run outside the fence around commands | the file tools have their own block; a service reaches an agent only when team.toml names it. A stronger answer: run all of it in a container |
| L3 | A session you start yourself with plain `claude` has your own settings and answers your own questions | start agents only through tools/start_agent.sh |
| L4 | A deny line matches how a command begins, not what it does | the closed network is the real lock; the deny lines only make the refusal clear |
| L5 | An order written as an ordinary sentence, in a page or a message, is not found by tools/scan_text.py | the rule that outside text is information; the counting by a second agent; the sealed question |
| L6 | An unattended run refuses a command with an argument written name=value | write name:value, or put the values in a file |
| L7 | The mail and the clock's notes are left out of git, so tools/key_check.py does not look in them | agents are told never to write a key anywhere; delete old mail with the disk rules |
| L8 | A repair of the keeper runs as you, outside every fence | only the owner changes tools/; read each [[action]] before you add it |
| L9 | The minute clock needs the computer on, and on macOS you logged in | the watch tells you when the clock is late, but only when the computer is on |
| L10 | The recount (tools/recount.py) and the last test (tools/referee.py) run a command that an agent saved, as you and outside the fence of tools/fence.py | the command was made behind the agent's own fence; read it before you run the last test |
| L11 | Who writes where (team.toml [crew.writes]) is kept by the guard, and the guard sees Claude Code's file tools. With a command in the shell an agent can still write on another one's page | the record of each run keeps every command. An agent that needs no shell should have none. `tools/knock.py` lists these doors every time |
| L12 | A guard that falls over lets everything through, unless "onFailure": "block" stands beside it (Claude Code 2.1.295 or later) | it stands there in this kit, and `tools/knock.py` counts a guard without it as half a lock |
| L13 | The big button sees this computer only, and only what you may end. A session on claude.ai, a program on another computer or one of another user goes on | docs/BUTTON.toml: a command that looks (`stands`), and `by_hand` says where you go yourself |
| L14 | On Linux, while an agent's command runs, the fence puts an empty file in the place of each locked file that does not exist yet, and a run that is cut off can leave it there | the big button and its lock take such a file for what it is. ops/HALT stands on no list of locked files: while it is there, `.claude/hooks/halt.sh` refuses every step, so nobody can take it away |

## The checks
| # | the gap | what stands behind it |
|---|---|---|
| C1 | The checks prove the form, not the truth: an exact meaning can be the wrong one | a second agent reads the question cold and the work after; an outside reviewer; you |
| C2 | Two numbers swapped in an answer pass the recount when both are in the table | the reader who checks the answer against the table |
| C3 | A hope in other words passes the word list | you read every question before you mark it ready |
| C4 | "I checked all 40 files" is a claim no program checks | make the check a saved program: it leaves its own receipt |
| C5 | A quick look at the data that was never saved is a try nobody counts | the run's record shows it; the agent who counts reads the record |
| C6 | A skill can change what an agent does through a detail nobody meant as a rule, an example for one | test a skill again after every change, its examples too |
| C7 | The mail stops a chain of answers at three; two agents can still be politely wrong together | what is open goes to the member in flow_to, and to you on the page |
| C8 | The keeper knows only the steps you wrote down | the list of what must happen every morning is yours, and it is never finished |

The programs of the pieces fair-test and money have longer lists of their own, in their cards (tools/cards/).
