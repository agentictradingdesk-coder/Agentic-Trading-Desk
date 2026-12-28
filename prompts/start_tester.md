The tool: <task>

1. Read your role file, your notebook, docs/TESTING_LESSONS.md and testlab/keeper/RULES.md.
2. testlab/k take <task>, alone. Then testlab/k status, alone: it says whose step is open and what to do.
3. If the open step is yours, do it exactly as "What to do" says, then testlab/k check. If the check fails, read what it
   says, fix only that, and check again. If the step is not yours, stop: the keeper wakes the right member.
4. Each command on its own, exactly as written, never joined to another; full paths, no cd.
Hand back: "Result: <tool> <step> passed" or "Result: <tool> <step> blocked: <why>", then one line per thing that cost
you time.
