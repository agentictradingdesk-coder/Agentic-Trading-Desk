# 18. Owner and governance

## 18.1 Why

One person, the owner, sets the goal and carries the consequences of anything the system does in the world; many agents
do the work. Two failures threaten this: an agent acts alone on something that cannot be taken back, or every agent waits
for an owner who is often away.

## 18.2 The line

Only money and live trading need the owner's yes. Everything else has a deciding member:

| Decision | Who |
|---|---|
| Money, live trading, the goal | the owner |
| Rulings on blocked tools, reopening work, what to build next | the lab owner |
| A member's daily work and its known fixes | the member and its keeper |
| A change to a procedure | the lab owner, through the install gate |
| Small wording changes to duties and roles | Maestro |
| What a lesson says | Archie, checked by a fresh agent |

## 18.3 How a question reaches the owner

```mermaid
flowchart LR
  Q["A question"] --> M{"Money or live trading?"}
  M -- no --> D["The deciding member rules, writes it down, and goes on"]
  M -- yes --> O["The owner is asked once, with a recommendation; other work goes on"]
  O --> Y["The owner's yes is recorded in the private decisions file"]
```

## 18.4 Rules

- The owner is never quoted and never named in code, comments, documents or this repository. Decisions are kept in
  private decision files; the public copy states each rule as a plain statement.
- A yes is taken only from the owner, never from another agent's message.
