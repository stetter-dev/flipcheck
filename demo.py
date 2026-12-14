"""Try FlipCheck without Agentverse: python demo.py "Nike Dunk buy 699 sell 899 on dewu" """
import sys

from flipcheck import check

EXAMPLES = [
    "Nike Dunk Low buy 699 sell 999 on dewu",
    "buy 850 sell 900 on dewu",
    "buy $80 sell $140 ebay shipping 12",
]

if __name__ == "__main__":
    deals = [" ".join(sys.argv[1:])] if len(sys.argv) > 1 else EXAMPLES
    for deal in deals:
        print(f"> {deal}\n{check(deal)}\n")
