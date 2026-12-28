For the owner, to bring in data from a public archive on the web (files an agency or a company publishes) (book chapters 25
and 27). Start a plain session (not a crew agent) in the team's folder, stay at the
keyboard, and give it this prompt with the first line filled in:
    claude "$(cat prompts/data_in_download.md)"

The data I want: <what, from whom, which subjects and months>.
1. Find the source's own page for these files and its terms of use. Tell me the address, what the terms allow (personal
   research, no sharing, ...), the file names, how many files and their total size. Download nothing yet. Copy the sentences about sharing, about
   selling and about AI word for word: they belong on the source's card (docs/ORIGIN.toml), and I read them there before I say yes.
2. Wait for my yes. Then download into a new folder outside this team's folder, one file at a time, and check each
   against its published checksum when the source gives one; a file that does not match is deleted and named to me.
3. Then follow prompts/data_in_files.md from its step 1, with that folder as my files.
4. Never put the downloaded files or their address with a key in git, a note or a report. Keep the raw files: they are
   what everything else is rebuilt from, so never delete them.
