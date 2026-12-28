The study work/<study>/ is closed.
1. Run python3 tools/check_close.py work/<study>. If it fails, stop and hand back the FAIL lines: the close goes back to its author.
2. Run python3 tools/lessons.py add work/<study>, then python3 tools/lessons.py check.
3. Open each lesson's evidence file and read the lesson against it. A lesson the file does not support, or one that rests
   on one result, is listed for the owner; you never change it.
Hand back: the ids filed, the lessons to look at (and why), and the check's last line.
