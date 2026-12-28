# scoring_kit (SCORING_KIT_V0_3)

A score for a forecast that was fixed before the model was built. It answers two questions about any program that makes forecasts minute by minute:

- **The anchor card.** "Should I skip this minute?" How many of the good minutes were thrown away, how honest were the chances, and was a miss one that anybody could have seen in time?
- **The onset card.** How early did the first warning come, and how many false ones did it cost? It stands beside two simple rules with the same number of false alarms.

The kit measures and does not decide. Nothing in it trades, and nothing in it says how the lab decides.

why: book chapters 35 (what a good call is) and 38 (a forecast must not know the future).

## Try it

Python 3.11 and the packages in `kit/requirements.txt`. The cases in `kit/fixtures/` are made up: 1,000 minutes of one coin that is called F.

    cd released/Lab/scoring_kit/kit
    python3.11 -m venv ~/scoring_env && ~/scoring_env/bin/pip install -r requirements.txt
    export PATH=~/scoring_env/bin:$PATH
    python3.11 -I -B scoring_kit_v0_3.py --settings SETTINGS_EXAMPLE.env check
    python3.11 -I -B scoring_kit_v0_3.py --settings SETTINGS_EXAMPLE.env selftest --out ~/scoring_out/plants
    python3.11 -I -B scoring_kit_v0_3.py --settings SETTINGS_EXAMPLE.env run --card anchor --cases fixtures/cases.parquet --pred fixtures/p.parquet --out ~/scoring_out/anchor

`selftest` takes under a minute and ends with "67 planted checks passed". They are the interesting part: a perfect forecast, one that says nothing, one that guesses, one that warns too late,
one that leaves out the hard minutes, one that knows the future. Each has a score that can be worked out by hand, and the kit must find exactly that one, or refuse the file. Then read
`REPORT.md` in the last folder.

## Where to look

| | |
|---|---|
| `kit/design-the-scoring-first/SKILL.md` | the seven steps an agent goes through before anybody builds a model. It works for other fields: it was tried on parcels that come late |
| `kit/OFFER_SCORING_STANDARD.md`, `kit/ONSET_SCORING_STANDARD.md` | both cards: each question, and the answer that was fixed beforehand |
| `kit/planted_tests.py` | the 67 checks |
| `kit/INPUT_CONTRACT.md`, `kit/DATA_DICTIONARY.tsv` | what goes in, and every column that comes out |

## What was changed for this copy

The programs are byte for byte the ones the lab uses. Taken out: the results of the lab's own models, the plan of the seat that asked for the kit, and the settings of the lab's computer. Because two
pages became shorter, the list of marks in `kit/RELEASE.json` was made again; the kit refuses to run when a file does not have the mark in it. The command `replay` compares with nine old result tables that are
not here, so it says REPLAY_SOURCE.
