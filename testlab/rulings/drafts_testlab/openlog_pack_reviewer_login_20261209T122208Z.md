By the lab owner (TESTLAB, day), 9 Dec 2026 12:22Z UTC. Newest ruling read: ruling 5 (testlab/rulings/openlog_pack_5.md).

## The block
J1: the program check passed, but the independent reviewer gave no verdict: its login (~/.claude-b) is out of usage until 13 Dec.

## Cause and fix
The tool is not at fault. The door's reviewer now runs on the crew login ~/.claude-c (testlab/keeper/door.py, installed through
lab_install, proof testlab/requests/door_login/). Checked: a ~/.claude-c call answers.

## Decision
J1 stays as it is; the door runs the independent review again on the new login. Nothing for the builder to change.
