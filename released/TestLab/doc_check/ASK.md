Build the document check for the test lab. A tool is not finished while its documents are missing or wrong, and today no
program checks them. Input: the folder of one tool (any tool of the test lab, or any tool folder with the same layout).
The check reads SCOPE.md, ARCHITECTURE.md (all 20 sections of ~/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md, by
their headings, each with text under it), the README or the tool card when there is one, and the tool's row in
testlab/TOOLS_INDEX.parquet. It checks that every fingerprint written in the text (a sha256 or a short hash next to a file
name) equals the file's real fingerprint today, that every file path named in the documents exists, and that every
command named in a fenced block runs its --help (or the tool's own usage) without error.
Output, in parquet: one row per finding (tool, document, section or line, kind: missing / empty / wrong fingerprint /
missing path / command fails, what was expected, what was found), and one receipt in the lab's receipt shape
(testlab/tools/receipt) with the counts. Generic: any tool folder; it reads the template's headings from the template
file, never from a copy in the code. Fast: one tool in under a second. Keep it small.
