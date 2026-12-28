# Review request: <tool name>
Written by the REQUESTER (the seat that wrote the code and needs it reviewed). The same pack as a new tool (testlab/PROCEDURE_TOOL_V1.md), plus "## The code". Hand it in with: testlab/k review <tool> <folder with REQUEST.md and DESIGN.md>. Fill every section; replace every <...>. Plain words; real paths only.
The keeper refuses the request while any section is empty, any <...> is left, a path does not exist, or an example has no expected answer.

## Requester
<seat>, <date UTC>. (<message id>).

## The code
<absolute path of the folder (or the one .py file) that holds the code as it is now; the keeper copies it aside>
What it is: <one line per file: what it does>. Its own checks so far: <the proof scripts or receipts, by path, or "none">.

## Job
<one sentence: what question the tool answers>

## Not its job
- <what someone might expect it to do that it must not do>

## Who uses it and for which decision
<seat or tool that calls it, and what they decide with the answer>

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| <path> | <col, col> | <unit> | <e.g. minute END, unix s> | <e.g. guard_v9g ALLOWED_CD> |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| <name> | <int64 / float64 / text> | <unit or -> | <meaning> | <value> |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| <column> | <type> | <unit> | <meaning> |

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked (by hand, a chart, a separate recount).

### Example 1: normal
- Input: <absolute path of a real file> ; call: <arguments>
- Expected: <exact values of the output columns>
- Worked by: <how>

### Example 2: edge
- Input: <absolute path> ; call: <arguments>
- Expected: <exact values>
- Worked by: <how>

### Example 3: must refuse
- Input: <absolute path or a disallowed day> ; call: <arguments>
- Expected: refused, with the message saying <why>
- Worked by: <the rule it breaks>

## Accepted when
<the requester's own real case the finished tool must answer, and what the right answer looks like>
