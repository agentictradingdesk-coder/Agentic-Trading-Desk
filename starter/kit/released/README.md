# Released tools

why: book chapter 8

A tool that more than one study uses lives here, one folder per version: released/<tool>/<version>/. A released version
never changes: agents cannot write here (deny rules, sandbox, guard), the files are read-only, and
python3 tools/check_released.py compares every file with the SHA-256 recorded when it was released. A fix is a new version.

- Release (the owner only): python3 tools/release.py <tool> <version> <committed source folder>. It refuses a version that
  exists or is not above the last one, an uncommitted source, a card without its six sections, a missing or failing test.
- Use: a study runs an exact version, python3 released/<tool>/<version>/<program> ..., and the command saved with its
  results names that version. Never "latest": a study's numbers must still come out the same in a year.
- Versions: X.Y.Z. Z (patch) for a fix that changes no correct result; Y (minor) for something new that changes no old
  result; X (major) when an old result could change. Every study keeps naming the version it used.
- Each version has CARD.md (what it does, inputs, outputs, limits, tests, owner), its tests, and MANIFEST.json.
- RELEASES.md: one line per release, never edited.
