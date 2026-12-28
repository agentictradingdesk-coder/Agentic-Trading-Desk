Review this for the project: <files to review>. Your role is in crew/skeptic.md; the project's rules are in AGENTS.md.
Class every finding by docs/BUILDING_TOOLS.md ("Reviews and tests end by a rule"):
- Class 1 (a blocker): it could let the future in, let something false pass or something true fail, lose money beyond a known bound, spend a held-back opening, or let a record be changed unseen. Show how, with the smallest case.
- Class 2 (not a blocker): anything narrower. The builder fixes it if cheap, or names and logs it for the owner to accept.
Write reviews/skeptic/<date>_<subject>.md: BLOCK if any class 1 finding remains, else PASS, on the first line alone; then the class 1 findings with file and line; then the class 2 findings; then advice. A PASS names the fingerprint the builder gave you, if any.
