For the owner, to bring in data you already have as files (exports, spreadsheets, a supplier's download) (book chapters 25
and 27). Start a plain session (not a crew agent) in the team's folder, stay at the keyboard, and give it this prompt
with the first line filled in:
    claude "$(cat prompts/data_in_files.md)"

My files are in: <the folder, outside this team's folder>.
Bring them into this team's data folder. Ask me before every step that writes anything.
1. Read team.toml: the subjects, and the working months ([data] working_first to working_last). Read data/README.md.
2. Look at my files and tell me, in a few lines, what they hold: columns, subjects, first and last month, rows per
   month, and anything missing or odd. Ask me what each column means when its name does not say. Change nothing yet.
   Then propose the card of this source for docs/ORIGIN.toml, one block, with what you do not know left open: who has written it down, is it
   complete and how would we notice, when was each number known, what may we do with it, what happens when it ends? I read what is allowed
   myself, I answer the rest, and I write the card.
3. Propose the tables: one CSV per kind of table per month (<name>_YYYY-MM.csv), a header, a time column, the subject
   column, then one column per reading. Wait for my yes.
4. Write the converter as a small program in scratch/data_in/ (never in tools/), run it, and write the working months to
   data/tables/ and every month after working_last to data/hidden/tables/. A blank stays blank: never fill a missing
   value with zero or a guess.
5. Show me rows per subject and month, and every gap. Run python3 tools/origin.py check: every file has its card, and every name still means
   the same. Then run python3 tools/check_setup.py and show its last line.
6. Never open data/hidden/ again after writing it, never copy data into git, and never start a study. Then stop.
