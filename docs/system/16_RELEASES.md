# 16. Releases and versioning

## 16.1 Why

Every number comes from a tool, so everyone must agree on which tool, in which edition, produced it. A tool that passed
every test but was never released, or one called from a work folder, breaks that.

## 16.2 Rules

1. A tool is finished only when it is released: installed in the release area (`released/<Area>/<tool>/current`) and
   copied to this repository.
2. Every tool is called from its release only, never from a work or model folder.
3. A release that fails is an open case, never a line in a log.
4. A fix is a new edition; an installed edition is never edited.
5. A lab program or a procedure changes only through the install gate (chapter 21).

## 16.3 From the last test to this repository

```mermaid
flowchart TD
  K["Keeper: all steps passed"] --> R["Flow guard starts the release, once"]
  R --> E["Edition staged, tests run from a copy, installed read-only, index row, current moved"]
  E -- fails --> H["Held: listed with its reason, a case for the lab owner"]
  H --> R
  E --> W["Release watch: any call from a work folder becomes a case"]
  E --> G["Daily repository refresh by Scribe"]
  G --> X["Export, clean (no names, quotes, message ids, keys, machine paths), scan, tests"]
  X -- pass --> P["One commit, pushed"]
```

## 16.4 This repository

`released/` is the current edition of every released tool, code and documents only (no data). The rest is the crew
folder. Machine paths are tokens; `team.local.example.toml` shows how to set them for a new machine. The repository is
refreshed at most once a day, and never while the scan or the tests fail.
