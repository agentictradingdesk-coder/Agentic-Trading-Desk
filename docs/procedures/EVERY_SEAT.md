# Two procedures every seat has (V1, 8 Dec 2026)

Every seat keeps its folders tidy, cleans up what it built and no longer needs, and files a request when it needs a new tool.

## G1 Clean up after itself

- Every run removes what it made for itself and does not need again: scratch copies, test roots of a finished try, temp
  files. Lab rule R16 says the same for tools.
- Every week the seat lists what it built and nothing reads any more, each with its size and last reader.
- What the seat may not delete itself goes to Tidy as an ask (the seat's own folders excepted).
- Raw data, the lab days and another seat's files are never deleted by anyone but their own procedure.

## G2 Ask for a new tool

When a seat needs a tool that does not exist:
1. It looks first in `~/volat_release/INDEX.md` and `testlab/k tools`.
2. It writes `ops/<seat>/requests/<tool>/REQUEST.md` from `testlab/templates/REQUEST_TEMPLATE.md`: the job, the data it
   reads, three worked examples on real files, and how it will accept the tool.
3. The flow guard sees the new request within a minute and hands it to the lab owner, who writes the design and puts
   it through `testlab/k ask`.

The seat never builds the tool itself.
