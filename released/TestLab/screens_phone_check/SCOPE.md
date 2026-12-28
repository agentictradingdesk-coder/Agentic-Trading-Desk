# Scope: screens_phone_check

## Job
For every tab of the screens of a local UI2 server, check whether it shows correctly on a phone and on a computer, and report each fault by tab and element (ask, Job).

## Not its job
- It changes no page and no style. It only reports (ask, Not its job).
- It does not judge colours or taste. It checks only the measurable faults listed under Output: WIDER_THAN_SCREEN, TEXT_TOO_SMALL, TABLE_NO_SLIDE, OVERLAP, JS_ERROR, EMPTY (ask, Not its job and Output).
- It does not test the data behind a page. The smoke and unit tests do that (ask, Not its job; Never recompute: nothing from UI2's data).
- It does not check a public address: a base whose host is not 127.0.0.1 or localhost is refused before Chromium starts, because the public gate caches pages and limits each visitor to 240 requests a minute (ask, Example 3; rulings 2 and 3).

## Who calls it
- Scribe (owner of the screens, UI2) runs it in every UI2 release job before the live switch, on the test copy (http://127.0.0.1:8799). Any fault blocks the switch (ask, Who uses it).
- Scribe's release job reads the fault list (faults.tsv, with grep) to know what to fix, since the smoke tests do not run page code (ask, Who uses it; Speed budget, Writes).
