# 23. The screens

## 23.1 Why

The owner and the agents need to see the market and the crew at a glance: what the market did today, what the live
readings say now, what each member is doing. The screens only print what the tools already wrote; they never compute a
number of their own.

## 23.2 What is there

The screens live in `released/UI/UI2/`. A small local server serves pages built from the released readings and the crew's own
files: the daily report of the closed day, the live pages, the opportunity and venue views, and the Crew tab with the
board's tasks and messages. Every chart follows one chart canon (`released/UI/UI2/docs/CHART_CANON_V1.md`).

## 23.3 How a screen change ships

```mermaid
flowchart LR
  C["A change asked for"] --> P["Pixel builds it in the dev home"]
  P --> G["Release job: every guard (G1-G16), units, smoke, document gate"]
  G -- fail --> P
  G -- pass --> I["Installed as a new numbered edition, read-only"]
  I --> L["Live job: current moves, server restarts, live smoke"]
  L --> H["Scribe's hourly live check"]
```

One guard (G16) fails a release if a file names a person, quotes one or holds a chat message id; another fails it if a
file holds a machine path outside the settings file.
