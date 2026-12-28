# bake_plan

## What it does
Makes tomorrow's baking plan for each shop and product: tomorrow's orders, plus the counter's usual sales, plus the
shop's extra, rounded up to full trays. The meanings are the request's (work/baking-plan/QUESTION.md): orders placed
and paid before the cut-off, standing orders with this week's changes (a cafe's change replaces its standing order),
bread boxes that are not paused, and the usual as the average of the last weeks' same weekday.

## Inputs
- orders: CSV order_id,shop,product,quantity,for_date,placed_at,paid,kind,paused (kind: web, cafe_standing,
  cafe_change, box)
- counter sales: CSV shop,product,date,sold
- the date to plan for, the cut-off hour, how many weeks make the usual, each shop's extra in percent, the tray size

## Outputs
CSV shop,product,orders,usual,extra,to_bake,trays,note. When a counter day is missing, the usual is unknown: to_bake
and trays are left empty and the note says which day is missing. A missing day is never read as a day with no sales.

## Limits (do not use it for)
- Sending the plan to the kitchen: the owner approves the plan and sends it.
- Ordering flour or anything from a supplier, or deciding prices.
- Guessing the counter on a day with no history (a new product, a new shop): it says unknown, and the owner decides.
- Orders without a known kind: it stops rather than guess.

## Tests
test_bake_plan.py: the cut-off (one second before counts, at the cut-off belongs to the next day), unpaid orders,
paused bread boxes, a cafe's change replacing its standing order and a change after the cut-off, a known answer that
rounds up to full trays, a missing counter day making the usual unknown, each shop's own extra, an unknown order kind.

## Owner
The owner. Agents run released versions and propose changes in their reports; only the owner releases a new version.
