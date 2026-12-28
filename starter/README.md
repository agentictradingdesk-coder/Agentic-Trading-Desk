# The starter kit

The parts of this lab that have nothing to do with trading: what makes a small crew of AI agents work together, stay
inside their limits, know what your numbers mean and what was tried before, pick up where they stopped, check each other, and keep going while you
sleep. Take all of it for a new project, or one piece for a project you have.

It is made of files you can read: programs in plain Python (nothing to install), one settings page, a page for each agent,
and empty forms. It runs on Claude Code, on macOS or Linux (on Windows inside WSL).

## Three ways to use it

**1. Let your agent do it.** In Claude Code:

    /plugin marketplace add agentictradingdesk-coder/Agentic-Trading-Desk
    /plugin install lab-starter@agentic-trading-desk

Then say what you want: "start a project for my flower stall", or "take the mail and the keeper into this project". It asks
you the questions only you can answer, and shows you the plan before it builds.

**2. A whole project, by hand.** One command, and the project checks itself:

    python3 starter/kit/tools/new_team.py ~/corner_bakery --name "Corner Bakery" \
        --goal "Bread until noon, little thrown away" --subjects CENTRE,NORTH --subject-field shops

**3. One piece, by hand.** The first line lists the pieces, the second shows what would happen, the third does it. A file you
have already is never changed.

    python3 starter/import_piece.py list
    python3 starter/import_piece.py mail keeper --into ~/my_project
    python3 starter/import_piece.py mail keeper --into ~/my_project --write

## What is in it

| | |
|---|---|
| `kit/` | an empty project, ready to work. Every program is the one this lab runs itself (a link to it), so there is one version |
| `kit/team.toml` | the one settings page. The sections marked FIT are the ones you change |
| `kit/crew/WHO.toml` | who is in the crew, and why: eleven lines for each agent, and what keeps each of them |
| `kit/docs/DOORS.toml` | which doors have to stay shut, and for whom: a program knocks at all of them, once for each agent, and says who said no |
| `kit/docs/BUTTON.toml` | what has to stand still when somebody presses the big button, what goes on, and why |
| `kit/docs/ORIGIN.toml` | where everything from outside comes from: who has written it down, what is missing in it, and what you may do with it |
| `kit/docs/SHEET.toml` | the whole project on one sheet: what each room hands on to the next, and what must never happen. A program says what really stands |
| `kit/docs/PROGRAMS.md` | every program, one line each |
| `pieces.toml`, `import_piece.py` | the pieces that can be taken one by one, and the program that takes them |
| `GUIDE.md` | for your agent: how to fit the kit to any project, step by step |
| `examples/flower_stall/` | a finished brief and team design: a stall that sells flowers, no trading in it |
| `examples/two_books/` | a small brewery: the same idea on Monday, a line that was wrong, and the five days that are missing |
| `examples/egg_farm/` | the work of every night on an egg farm: a file that is half written, a day that waits, a mistake found later, and 40 power cuts |
| `examples/umbrella_stall/` | a hundred evenings at an umbrella stall: three helpers say beforehand whether it will rain, and a program looks up who is better than a mug |
| `examples/what_sells/` | six ideas about what sells umbrellas: which are confirmed, which only looked true, and what an agent reads before the next try; then the same in 50 made-up towns |
| `examples/whose_numbers/` | a bakery, and what came in from outside: a file that nobody can explain, a day mixed from two sources, and a sack of flour that used to be a kilo |
| `examples/the_pile/` | eight sources that an agent has brought along: a program opens each one and looks for the quoted sentence, and two of them hold |
| `examples/big_button/` | six programs run at the stall, and somebody presses the big button: what stands still, what comes back, and what nobody had thought of |
| `examples/empty_glass/` | a night in a bakery in which the AI is used up, played twice: once all jobs are given up and lie on your desk, and once nobody loses one |
| `examples/three_weeks/` | the same stall runs three weeks without its owner, played in a few seconds: what leaves, what stays in, and the page for the first hour back |
| `skills/`, `.claude-plugin/` | the same guide as a Claude Code plugin |
| `tests/test_kit.py` | tries all of it on your computer in about a minute, with no AI and no cost |

## What it needs

Python 3.11 or newer (the one that comes with a Mac is older: `brew install python`), git, zsh and
[Claude Code](https://code.claude.com/docs/en/overview). On Linux also `bubblewrap` and `socat`: they are the fence around the
agents' commands, and without them no agent starts.

## What to expect

- **Tested**: a project starts and passes its own setup checks, the mail wakes the right agent, a failed run comes back, the
  keeper repairs a planted fault or sends one case, a job that goes nowhere stops and asks, a result that no longer comes out the
  same is noticed before anybody builds on it, a try that was made before comes back before it is made again, an idea that only looked true is thrown out in 50 made-up towns of 50, a power cut at any moment leaves no half-made file on the shelf, nothing leaves on a day on which one proof is missing, four days without the AI lose no message, each piece works in a project of its own.
- **Not tested here**: how well an agent follows its pages. Watch the first runs, and start with one agent and one small job.
- **Cost**: the programs cost nothing. An agent that is woken uses your Claude plan or API credit; one unattended run stops at the
  limit in `team.toml` (5 dollars, in list prices).
- The limits are strict on purpose: an agent cannot reach the internet, install anything or push. You open what a job needs.

Why each part exists is told in the book this lab comes from: [from the book to the programs](../docs/BOOK_MAP.md).
