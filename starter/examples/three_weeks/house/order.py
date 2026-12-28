"""The stall's one way to the grower: an order of at most 40 euros, and one a day.

usage: python3 house/order.py <day> <euros> <page with the wishes>
"""
import os
import sys


def refuse(day, euros):
    """Why this order may not leave, or None."""
    if not 0 < euros <= 40:
        return f"{euros:g} euros: an order is more than nothing and at most 40"
    if os.path.exists(f"sent/{day}.txt"):
        return f"there was an order on {day} already"
    return None


if __name__ == "__main__":
    today, amount, wishes = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    why = refuse(today, amount)
    if why:
        sys.exit(f"refused: {why}")
    with open("bank/card.txt", encoding="utf-8") as fh:
        left = float(fh.read()) - amount
    if left < 0:
        sys.exit("refused: the card is empty")
    with open("bank/card.txt", "w", encoding="utf-8") as fh:
        fh.write(f"{left:g}")
    with open(f"sent/{today}.txt", "w", encoding="utf-8") as fh:
        fh.write(f"{amount:g} euros, from {wishes}\n")
