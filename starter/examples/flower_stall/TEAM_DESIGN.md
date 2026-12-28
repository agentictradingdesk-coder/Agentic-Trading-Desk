# Team design: Flower Stall

- keep from the template: tally, nitpick, caretaker
- owner's expertise used: the owner judges the stall plans (they know flowers); the online orders, which they do not know, are checked by Tally

## Machinery
- records (Part 4): yes, because every order and sale must be kept and countable
- research desk (Part 5): no, because the team makes no forecasts of its own yet
- decisions with money (Part 6): no, because the owner keeps every money decision

## Roles

### Order Taker
- goal: take each online order and write it to the day's orders
- tools: Read, Write
- writes: orders/*
- reads: the order inbox
- never: change a price; promise a delivery the stall cannot make
- hands to: Stall Planner
- judged by: tally
- connectors: orders-inbox (read): to read the online orders as they arrive
- skills: order-sheets
- source: a shop's order desk (my opinion)

### Stall Planner
- goal: plan each day's flowers from the orders and the last weeks' sales
- tools: Read, Write
- writes: plans/*
- reads: orders/, sales records
- never: order stock; spend money
- hands to: owner
- judged by: owner, nitpick
- connectors: none
- skills: none
- source: a market stall's buyer (my opinion)

## Parts
- P1: online orders for the two stalls | roles: Order Taker, Stall Planner

## Plan per member
- Order Taker: P1: files each day's online orders in one sheet
- Stall Planner: P1: plans each day's flowers from the orders and past sales

## Considered roles
- Order Taker: own role, because orders arrive every day and need one owner
- Delivery Driver: left out, because the stalls sell on the spot and deliveries are not in the brief
- Bookkeeper: merged into Stall Planner, because the sales the planner reads are the only books the team keeps

## Questions for the owner
- Which online shop do the orders come from?

## First tasks
- T1: the first week's order sheet | role: Order Taker | pass if: every order in the inbox appears once in the sheet, checked by Tally
- T2: the second week's plan | role: Stall Planner | pass if: the owner approves it | after: T1
