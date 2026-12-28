"""HL compatibility imports; generic implementation lives in producer_runtime."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[5]/'PRODUCERS/code'))
from producer_runtime import PreparedInputs,column,dictionary
from .plan import required_families,required_streams
