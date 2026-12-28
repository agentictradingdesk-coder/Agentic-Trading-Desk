# HALT and resume

**How you know.** You do not trust the desk's inputs or the desk itself and cannot tell which: both exchanges
disagree with each other, a change just went wrong (book chapter 55), or the machine is in doubt (clock, disk).
**What the button does.** `python3 tools/big_button.py press "<why>"` puts down the file ops/HALT, and at the same moment it ends what
docs/BUTTON.toml names: the agents, the mail, the jobs, the long calculations, the paper trading. The recorders go on. Then it says what still moves.
**What the desk already does.** While the file ops/HALT exists, paper.py makes no decision: it writes a halt line
once, the hour's drops as missed (reason: halted), its tick, and keeps settling the trades already open. It reads the
file at every step, so a restart does not lift it. No agent may write or delete it (the guard and the sandbox refuse).
HALT stops decisions; it does not close trades.
**What you do.**
1. Press it, in your own terminal: `python3 tools/big_button.py press "why, your name"`. When that program is broken too:
   `echo "why, your name, the time" > ops/HALT`, and then the lines "by hand" of docs/BUTTON.toml, one after the other.
2. Open the incident (`python3 tools/incident.py open "halted" --ops ops --runbook halt_and_resume`) and note it with
   `incident.py note <id> "HALT set" --ops ops --flag intervened`: trigger T3, a postmortem is owed.
3. Before you lift it, the cause is gone or understood, and `python3 tools/change.py config --ops ops` shows the
   running files as approved.
4. The paper ledger passes `python3 tools/paper.py <study> --check`.
5. Lift it, in your own terminal: `python3 tools/big_button.py out "why"`. It refuses when another program has stopped the desk too (the peak
   guard writes the same file): look at that first, and then `rm ops/HALT`. The next step writes a resume line.
6. What was ended in the middle of something does not go on by itself. A job of the crew leaves its lock in ops/night/conductor/locks, and its next
   start stops there with a page: look whether anything of it still runs, and then take the lock away.
**Do not.** Ask an agent to lift it. (An agent may ask for it to be pressed: `big_button.py ask`.) Decide the halted hours late: they stay missed.
**All clear.** The resume line is in the ledger and the next sharp drop gets a decision line, not a missed one.
