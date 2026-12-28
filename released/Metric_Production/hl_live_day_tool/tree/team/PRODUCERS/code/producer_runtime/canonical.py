"""Opt-in canonical writer successor; same lab_days format and API."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'team/LAB3/code'))
from lab3 import write_v2 as writer
write_part=writer.write_part
