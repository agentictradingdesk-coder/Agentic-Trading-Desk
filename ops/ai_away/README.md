# When the AI was away

LEDGER.tsv has one line for each run that ended because the AI was used up or did not answer, with the sentence it said and the time that the sentence names. It also
says who has asked again and when, who was started first afterwards, and what the owner has been told. Only `tools/ai_away.py` writes here.

`python3 tools/ai_away.py now` says whether it is there, and `python3 tools/ai_away.py past` lists every time that it was not.
