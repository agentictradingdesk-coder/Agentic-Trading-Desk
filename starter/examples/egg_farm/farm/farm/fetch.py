"""Fetch one file from outside: python3 farm/fetch.py <from> <to>. On a real farm this would ask the counter, the till or the station."""
import os
import shutil
import sys

source, out = sys.argv[1:]
if not os.path.isfile(source):
    print(f"{source} is not there")
    sys.exit(1)
shutil.copyfile(source, out)
