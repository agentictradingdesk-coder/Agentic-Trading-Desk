"""A proof: exit 0 when there are at most 300 euros on the card."""
import sys
with open("bank/card.txt", encoding="utf-8") as fh:
    euros = float(fh.read())
print(f"{euros:g} euros on the card")
sys.exit(0 if euros <= 300 else 1)
